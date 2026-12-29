"""Build a game's wiki (home, codex, library) from one config file.

    python make_wiki.py <wiki.json>            build
    python make_wiki.py <wiki.json> --check    only report missing files, double ids and dead links

Pages open straight from disk: no server, no internet, no frameworks. Pillow is optional; with it, pictures get small
web copies in <out>/img, remade only when the original is newer. Without it, the pages use the original files.
All paths in the config are relative to "root" (the project folder). Config reference: SKILL.md.
"""
import glob, html, json, os, re, sys
from urllib.parse import quote
try:
    from PIL import Image
except ImportError:
    Image = None

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = ('index.html', 'codex.html', 'library.html')
e = lambda t: html.escape(str(t if t is not None else ''))
read = lambda p: open(p, encoding='utf-8-sig', errors='replace').read()


class Wiki:
    def __init__(self, cfg_path):
        self.cfg_path = os.path.abspath(cfg_path)
        self.base = os.path.dirname(self.cfg_path)
        self.cfg = json.loads(read(self.cfg_path))
        self.root = os.path.normpath(os.path.join(self.base, self.cfg.get('root', '../..')))
        self.out = os.path.normpath(os.path.join(self.base, self.cfg.get('out', '..')))
        self.warn, self.jobs, self.names = [], [], {}

    # ---------------------------------------------------------------- files
    def find(self, path):
        """A path or a glob relative to root. For a glob the highest number wins, so hero_v*.png follows new versions."""
        if not path:
            return ''
        full = os.path.join(self.root, path)
        if os.path.isfile(full):
            return os.path.normpath(full)
        hits = [h for h in glob.glob(full) if os.path.isfile(h)]
        if hits:
            return os.path.normpath(max(hits, key=lambda p: ([int(n) for n in re.findall(r'\d+', os.path.basename(p))], p)))
        self.warn.append(f'missing file: {path}')
        return ''

    def rel(self, full):
        try:
            return quote(os.path.relpath(full, self.out).replace('\\', '/'))
        except ValueError:      # other drive
            return 'file:///' + quote(full.replace('\\', '/'), safe='/:')

    def pic(self, path, size, quality=86):
        """The picture's address in the page; queues a small copy when Pillow can read the file."""
        full = self.find(path)
        if not full:
            return ''
        ext = os.path.splitext(full)[1].lower()
        if Image is None or ext not in ('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tga'):
            return self.rel(full)
        stem = re.sub(r'[^A-Za-z0-9]+', '_', os.path.splitext(os.path.relpath(full, self.root) if full[:2].lower() == self.root[:2].lower() else os.path.basename(full))[0]).strip('_')
        name = f'{stem}_{size[0]}x{size[1]}.webp'
        self.jobs.append((full, os.path.join(self.out, 'img', name), size, quality))
        return 'img/' + name

    def shrink(self):
        made = 0
        for src, dst, size, q in dict.fromkeys(self.jobs):
            if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
                continue
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with Image.open(src) as im:
                if getattr(im, 'is_animated', False):
                    im.seek(0)
                im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
                im.thumbnail(size, Image.LANCZOS)
                im.save(dst, quality=q)
            made += 1
        return made

    def href(self, h):
        h = h or ''
        if h.startswith('#'):
            return 'index.html' + h
        if re.match(r'https?://', h) or h.split('#')[0] in PAGES:
            return h
        if re.match(r'[a-zA-Z][\w+.-]*:', h):
            self.warn.append(f'link not allowed: {h}')
            return '#'
        path, _, frag = h.partition('#')
        full = os.path.join(self.root, path)
        if not os.path.exists(full):
            self.warn.append(f'dead link: {h}')
        return self.rel(full) + ('#' + quote(frag) if frag else '')

    # ---------------------------------------------------------------- a small markdown reader
    def inline(self, t, folder):
        keep = []
        def stash(s):
            keep.append(s)
            return f'\0{len(keep) - 1}\0'
        def link(m):
            h = m[2]
            if re.match(r'https?://', h) or h.startswith('#') or h.split('#')[0] in PAGES:
                return stash(f'<a href="{e(h)}">') + m[1] + stash('</a>')
            return m[1]
        def image(m):
            p = os.path.normpath(os.path.join(folder, m[2]))
            if not os.path.isfile(p):
                self.warn.append(f'missing picture in text: {m[2]}')
                return m[1]
            w = ''
            if Image is not None:                   # the size keeps the text from jumping when a picture arrives
                try:
                    with Image.open(p) as im:
                        w = f' width="{im.width}" height="{im.height}"'
                except (OSError, ValueError):
                    pass
            return stash(f'<img loading="lazy" decoding="async"{w} src="{self.view(os.path.relpath(p, self.root) if p[:2].lower() == self.root[:2].lower() else p)}" alt="{e(m[1])}">')
        t = re.sub(r'`([^`]+)`', lambda m: stash(f'<code>{e(m[1])}</code>'), t)
        t = re.sub(r'!\[([^\]]*)\]\(([^)\s]+)\)', image, t)
        t = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, t)
        t = html.escape(t, quote=False)
        t = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)
        t = re.sub(r'(?<![\w*])\*([^*\s][^*]*)\*(?!\w)', r'<em>\1</em>', t)
        while '\0' in t:
            t = re.sub(r'\0(\d+)\0', lambda m: keep[int(m[1])], t)
        return t

    def md(self, src, folder):
        out, rows = [], re.sub(r'<!--.*?-->', '', src, flags=re.S).replace('\r', '').split('\n')
        item = re.compile(r'^\s*([-*+]|\d+[.)])\s+(.*)')
        special = re.compile(r'^(#{1,6}\s|```|>|\||\s*([-*+]|\d+[.)])\s|\s*(-{3,}|\*{3,})\s*$)')
        I, i = (lambda t: self.inline(t, folder)), 0
        while i < len(rows):
            l = rows[i]
            if not l.strip():
                i += 1
            elif l.startswith('```'):
                j = i + 1
                while j < len(rows) and not rows[j].startswith('```'):
                    j += 1
                out.append('<pre>' + e('\n'.join(rows[i + 1:j])) + '</pre>'); i = j + 1
            elif re.match(r'^#{1,6}\s', l):
                n, t = re.match(r'^(#+)\s+(.*)', l).groups()
                out.append(f'<h{min(len(n) + 1, 5)}>{I(t)}</h{min(len(n) + 1, 5)}>'); i += 1
            elif re.match(r'^\s*(-{3,}|\*{3,})\s*$', l):
                out.append('<hr>'); i += 1
            elif l.startswith('|'):
                t = []
                while i < len(rows) and rows[i].startswith('|'):
                    if not re.match(r'^\|[\s:|-]+$', rows[i]):
                        t.append([I(c.strip()) for c in rows[i].strip().strip('|').split('|')])
                    i += 1
                if t:
                    out.append('<div class="tw"><table><tr>' + ''.join(f'<th>{c}</th>' for c in t[0]) + '</tr>' +
                               ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in t[1:]) + '</table></div>')
            elif l.startswith('>'):
                q = []
                while i < len(rows) and rows[i].startswith('>'):
                    q.append(rows[i].lstrip('> ')); i += 1
                out.append('<blockquote>' + I(' '.join(q)) + '</blockquote>')
            elif item.match(l):
                tag, li = ('ol' if item.match(l)[1][0].isdigit() else 'ul'), []
                while i < len(rows) and rows[i].strip():
                    m = item.match(rows[i])
                    if m:
                        li.append(m[2])
                    elif rows[i].startswith(' '):
                        li[-1] += ' ' + rows[i].strip()
                    else:
                        break
                    i += 1
                out.append(f'<{tag}>' + ''.join(f'<li>{I(x)}</li>' for x in li) + f'</{tag}>')
            else:
                p = [l.strip()]; i += 1
                while i < len(rows) and rows[i].strip() and not special.match(rows[i]):
                    p.append(rows[i].strip()); i += 1
                out.append('<p>' + I(' '.join(p)) + '</p>')
        return '\n'.join(out)

    def text(self, o):
        """Text of a block: "text" holds markdown, "src" names a markdown file."""
        if o.get('src'):
            f = self.find(o['src'])
            return self.md(read(f), os.path.dirname(f)) if f else ''
        return self.md(o.get('text', ''), self.root) if o.get('text') else ''

    # ---------------------------------------------------------------- codex
    def codex(self):
        tabs, seen = [], set()
        for t in self.cfg.get('codex', []):
            rows = t.get('entries')
            if rows is None:
                f = self.find(t.get('data', ''))
                rows = json.loads(read(f)) if f else []
            entries = []
            for r in rows:
                k = str(r.get('id') or re.sub(r'\W+', '_', r['name'].lower()))
                if k in seen:
                    self.warn.append(f'id used twice: {k}')
                    continue
                seen.add(k)
                views = ([{'label': 'Portrait', 'src': r['image']}] if r.get('image') else []) + r.get('views', [])
                entry = {x: r[x] for x in ('name', 'title', 'group', 'meta', 'quote', 'lore', 'facts', 'skills', 'stamp', 'note', 'spoiler') if r.get(x)}
                entry['id'] = k
                entry['stats'] = [dict(n=n, **(v if isinstance(v, dict) else {'v': v})) for n, v in (r.get('stats') or {}).items()]
                entry['thumb'] = self.pic(r.get('thumb') or r.get('image'), (360, 460))
                entry['views'] = [{'label': v['label'], 'src': s} for v in views for s in [self.view(v['src'])] if s]
                self.names[k] = entry
                entries.append(entry)
            groups = t.get('groups') or list(dict.fromkeys(x['group'] for x in entries if x.get('group')))
            for x in entries:
                if x.get('group') and x['group'] not in groups:
                    self.warn.append(f'{x["id"]}: group "{x["group"]}" is not in the list of groups')
            order = {g: n for n, g in enumerate(groups)}
            if t.get('sort', True):
                entries.sort(key=lambda x: (order.get(x.get('group'), 99), x['name']))
            tabs.append({'id': t['id'], 'label': t['label'], 'groups': groups, 'colors': t.get('colors', {}), 'entries': entries})
        return tabs

    def view(self, src):    # moving pictures must stay as they are
        full = self.find(src) if src.lower().endswith(('.gif', '.webp')) else ''
        if full:
            try:
                with Image.open(full) as im:
                    moves = getattr(im, 'is_animated', False)
            except (AttributeError, OSError, ValueError):
                moves = True
            if moves:
                return self.rel(full)
        return self.pic(src, (1100, 1400), 88)

    # ---------------------------------------------------------------- library
    def library(self):
        side, arts = [], []
        for g in self.cfg.get('library', []):
            links = []
            for d in g['docs']:
                files = sorted((f for f in glob.glob(os.path.join(self.root, d['src'])) if os.path.isfile(f)),
                               key=lambda p: ([int(n) for n in re.findall(r'\d+', os.path.basename(p))], p))
                if not files:
                    self.warn.append(f'missing file: {d["src"]}')
                for f in files:
                    raw = read(f)
                    h = re.search(r'^#\s+(.+)', raw, re.M)
                    title = d['title'] if d.get('title') and len(files) == 1 else re.sub(r'[*`]', '', h[1]).strip() if h else os.path.splitext(os.path.basename(f))[0]
                    k = d['id'] if d.get('id') and len(files) == 1 else re.sub(r'\W+', '-', os.path.splitext(os.path.basename(f))[0].lower()).strip('-')
                    if any(a[0] == k for a in arts):
                        self.warn.append(f'id used twice in the library: {k}')
                        k += f'-{len(arts)}'
                    body = self.md(raw[:h.start()] + raw[h.end():] if h else raw, os.path.dirname(f))
                    if d.get('spoiler'):
                        body = f'<details class="sp"><summary>Spoilers. Open to read.</summary>{body}</details>'
                    arts.append((k, title, body))
                    links.append(f'<a href="#{e(k)}">{e(title)}</a>')
            side.append(f'<h3>{e(g["group"])}</h3>' + ''.join(links))
        return ''.join(side), ''.join(f'<article id="{e(k)}" data-t="{e(t)}" hidden><h2>{e(t)}</h2>{b}</article>' for k, t, b in arts), len(arts)

    # ---------------------------------------------------------------- home page
    def img(self, path, size, alt=''):
        s = self.pic(path, size) if path else ''
        return f'<img loading="lazy" decoding="async" src="{s}" alt="{e(alt)}">' if s else ''

    def section(self, s):
        k, it, lead = s['type'], s.get('items', []), (f'<p class="lead">{e(s["lead"])}</p>' if s.get('lead') else '')
        if k == 'text':
            body = '<div class="prose">' + self.text(s) + '</div>' + self.img(s.get('img'), (1200, 900), s['title'])
            body = f'<div class="{"split" if s.get("img") else ""}">{body}</div>'
        elif k == 'doors':
            body = '<div class="doors">' + ''.join(
                f'<a class="door" href="{e(self.href(d["href"]))}">{self.img(d.get("img"), (700, 420))}<div><h3>{e(d["title"])}</h3><p>{e(d.get("text"))}</p>'
                + (f'<b>{e(d["stat"])}</b>' if d.get('stat') else '') + '</div></a>' for d in it) + '</div>'
        elif k == 'facts':
            body = '<dl class="facts">' + ''.join(f'<div><dt>{e(a["title"])}</dt><dd>{e(a["text"])}</dd></div>' for a in it) + '</dl>'
        elif k == 'steps':
            body = '<ol class="steps">' + ''.join(f'<li><b>{e(a["title"])}</b><div>{self.md(a["text"], self.root)}</div></li>' for a in it) + '</ol>'
        elif k == 'cards':
            body = '<div class="cards">' + ''.join(f'<div class="card">{self.img(a.get("img"), (800, 520), a["title"])}<h3>{e(a["title"])}</h3><p>{e(a.get("text"))}</p></div>' for a in it) + '</div>'
        elif k == 'levels':
            body = '<div class="levels">' + ''.join(
                f'<details{" open" if n == 0 else ""} name="lv-{e(s["id"])}"><summary><i>{e(a.get("n", n + 1))}</i>{e(a["title"])}</summary><div class="lv">{self.img(a.get("img"), (1100, 640), a["title"])}<div>'
                + self.md(a.get('text', ''), self.root) + ''.join(f'<p><b>{e(x)}:</b> {e(y)}</p>' for x, y in a.get('facts', {}).items()) + '</div></div></details>' for n, a in enumerate(it)) + '</div>'
        elif k == 'cast':
            body = '<div class="grid">'
            for i in it:
                c = self.names.get(i)
                if c:
                    body += f'<a class="cd" href="codex.html#{quote(i)}">' + (f'<img loading="lazy" decoding="async" src="{c["thumb"]}" alt="">' if c['thumb'] else f'<span class="noart">{e(c["name"][0])}</span>') + f'<div>{e(c["name"])}<small>{e(c.get("title"))}</small></div></a>'
                else:
                    self.warn.append(f'section {s["id"]}: nobody in the codex has the id "{i}"')
            body += '</div>'
        elif k == 'progress':
            f = self.find(s['tasks'])
            d = json.loads(read(f)) if f else {}
            cards = d.get('cards') or d.get('tasks') or []        # a kanban's tasks.json works as it is
            n = lambda st: sum(c.get('status') == st for c in cards)
            pct = round(100 * n('done') / len(cards)) if cards else 0
            now = [c for c in cards if c.get('status') == 'doing'][:6]
            body = (f'<div class="bar" role="img" aria-label="{pct} percent done"><i style="width:{pct}%"></i></div><p class="lead">{n("done")} of {len(cards)} tasks done, {n("doing")} in work, {n("blocked")} blocked.</p>'
                    + ('<h3>In work now</h3><ul>' + ''.join(f'<li>{e(c.get("title"))}</li>' for c in now) + '</ul>' if now else ''))
        else:
            self.warn.append(f'section {s["id"]}: unknown type "{k}"')
            body = ''
        return f'<section id="{e(s["id"])}"><h2>{e(s["title"])}</h2>{lead}{body}</section>'

    # ---------------------------------------------------------------- pages
    def build(self, check=False):
        c = self.cfg
        tabs = self.codex()
        side, arts, docs = self.library()
        secs = c.get('sections', [])
        for i in {s['id'] for s in secs if sum(x['id'] == s['id'] for x in secs) > 1}:
            self.warn.append(f'section id used twice: {i}')
        body = ''.join(self.section(s) for s in secs)
        hero = c.get('hero', {})
        bg = self.pic(hero['bg'], (1920, 1200)) if hero.get('bg') else ''
        theme = c.get('theme', 'dark-throne')
        css = theme if theme.endswith('.css') else os.path.join(HERE, 'themes', theme + '.css')
        css = css if os.path.isabs(css) else os.path.join(self.base, css)
        def nav(page):
            own = ''.join(f'<a href="{"" if page == "index.html" else "index.html"}#{e(s["id"])}">{e(s.get("nav", s["title"]))}</a>' for s in secs if s.get('nav') is not False)
            extra = [('codex.html', c.get('codexTitle', 'Codex'), tabs), ('library.html', c.get('libraryTitle', 'Library'), docs)]
            return (f'<nav class="top"><a class="home" href="index.html">{e(c.get("short", c["title"]))}</a>' + own
                    + ''.join(f'<a href="{h}"{" class=on aria-current=page" if h == page else ""}>{e(t)}</a>' for h, t, on in extra if on) + '</nav>')
        fill = {
            'index.html': {
                'KICKER': e(hero.get('kicker')), 'TITLE': e(c['title']), 'TAGLINE': e(c.get('tagline')), 'SECTIONS': body,
                'BG': f' style="background-image:url(&quot;{bg}&quot;)"' if bg else '',
                'FIGS': ''.join(f'<img class="fig f{n + 1}" src="{p}" alt="{e(f.get("alt"))}">' for n, f in enumerate(hero.get('figures', [])[:2]) for p in [self.pic(f['src'], (1000, 1400))] if p),
                'BUTTONS': ''.join(f'<a class="btn{" q" if n else ""}" href="{e(self.href(b["href"]))}">{e(b["label"])}</a>' for n, b in enumerate(hero.get('buttons', []))),
                'FOOT': e(c.get('footer'))},
            'codex.html': {'TITLE': e(c.get('codexTitle', 'Codex')), 'LEAD': e(c.get('codexLead')), 'DATA': json.dumps(tabs, ensure_ascii=False).replace('</', '<\\/')},
            'library.html': {'SIDE': side, 'ARTICLES': arts, 'GAME': json.dumps(c.get('short', c['title']), ensure_ascii=False).replace('</', '<\\/')}}
        # links from the home page into the codex and the library must land somewhere
        ids = {'codex.html': set(self.names), 'library.html': set(re.findall(r'<article id="([^"]+)"', arts)), 'index.html': {s['id'] for s in secs}}
        for page, frag in re.findall(r'href="(index|codex|library)\.html#([^"]+)"', body + fill['index.html']['BUTTONS'] + arts):
            if html.unescape(frag) not in ids[page + '.html']:
                self.warn.append(f'dead link: {page}.html#{frag}')
        for w in dict.fromkeys(self.warn):
            print('  !', w)
        if check:
            print(f'check: {len(set(self.warn))} problem(s)')
            return 1 if self.warn else 0
        os.makedirs(self.out, exist_ok=True)
        made = self.shrink()
        open(os.path.join(self.out, 'site.css'), 'w', encoding='utf-8').write(read(css) + '\n' + read(os.path.join(HERE, 'templates', 'site.css')))
        skip = {p for p, on in (('codex.html', tabs), ('library.html', docs)) if not on}
        for page in PAGES:
            if page in skip:
                continue
            values = {'NAV': nav(page), 'LANG': e(c.get('lang', 'en')), 'GAMETITLE': e(c['title']), **fill[page]}
            t = re.sub(r'%%(\w+)%%', lambda m: values[m[1]], read(os.path.join(HERE, 'templates', page)))
            open(os.path.join(self.out, page), 'w', encoding='utf-8').write(t)
        print(f'{self.out}: {len(PAGES) - len(skip)} pages, {len(secs)} sections, {len(self.names)} codex entries, {docs} documents, {made} new pictures, {len(set(self.warn))} problem(s)')
        return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    sys.exit(Wiki(a[0] if a else 'wiki.json').build('--check' in sys.argv))
