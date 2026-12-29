"""Build one self-contained UI Iteration Hub page from a config.

Usage:  python make_hub.py <config.json | config.py>
        python make_hub.py --live <config> "<screen name>" <screenshot> [version]
            a real picture of the running game: it goes to the "In the game now" section on top, with the game's
            version and the date, then the page is rebuilt. The version is read from the project when left out.
The config sits in the project (e.g. <Project>/Concept/_tools/hub_config.json). Image paths in the
page are relative to the output file, so the page works straight from disk.

Config keys:
  project      the game's name. It is always in the file name and in the page title: the script adds it when
               out or title leave it out. Default: the name of the project folder.
  out          output html, relative to the config file      (e.g. "../MyGame_UI_Iteration_Hub.html")
  root         folder the version globs are relative to       (default: the output file's folder)
  title, subtitle, storageKey (localStorage key, unique per project)
  theme        a theme name from themes/ (dark-crimson, diary-park) or a path to a .css file
  links        [{"label": "GDD", "href": "../GDD/index.html"}]
  sections     optional: section names in the order you want. Without it the order is worked out: the game now, screens
               in play, menus, map and inventory, story, results, characters, enemies, places, props, style, rejected.
  archive      [src, ...] pictures that start in the page's Archive (hidden, files untouched)
  items        [{id, title, cat, status (approved|iterate|pending), note, section (optional, else worked out from cat and title),
                 info (optional small line under the title), archived (true: whole card starts in the Archive),
                 versions: [{label, src} | {label, glob, latest?: true}]}]
               A glob version becomes one version per file, labelled "<label> v<N>", sorted by number;
               "latest": true keeps only the newest file. Items with no files are skipped.
A config.py may define CONFIG (dict) instead, to build items with code.
"""
import concurrent.futures, datetime, glob, hashlib, json, os, re, shutil, subprocess, sys, runpy

HERE = os.path.dirname(os.path.abspath(__file__))


def _num_key(path):
    return [int(n) for n in re.findall(r'\d+', os.path.basename(path))]


def expand(v, root, out_dir):
    if 'src' in v:
        return [v]
    files = sorted(glob.glob(os.path.join(root, v['glob'])), key=_num_key)
    if v.get('latest'):
        files = files[-1:]
    res = []
    for f in files:
        m = re.search(r'_v(\d+)\.\w+$', f)
        lab = v.get('label', '')
        res.append({'label': f"{lab} v{m.group(1)}" if (m and lab) else (lab or os.path.basename(f)),
                    'src': os.path.relpath(f, out_dir).replace('\\', '/')})
    return res


def _squash(s):
    return re.sub(r'[\W_]+', '', s).lower()


def project_name(cfg, out_dir):
    """The config's project, or the folder that holds Concept/ (or the page itself)."""
    if str(cfg.get('project') or '').strip():
        return cfg['project'].strip()
    d = os.path.dirname(out_dir) if os.path.basename(out_dir).lower() == 'concept' else out_dir
    return os.path.basename(d)


def with_project(out, project):
    """Put the project name in front of the file name when it is missing. A page built under the old name is renamed."""
    folder, name = os.path.split(out)
    slug = re.sub(r'[^\w-]+', '', project)
    if not slug or _squash(project) in _squash(os.path.splitext(name)[0]):
        return out
    new = os.path.join(folder, f'{slug}_{name}')
    if os.path.exists(out) and not os.path.exists(new):
        os.replace(out, new)
        print(f'renamed {name} to {os.path.basename(new)}: update links that point to the old name')
    return new


NOW = 'In the game now'
# A category that only says "it is a picture of UI" is split by what the screen is for.
GENERIC = re.compile(r'^(ui|screens?|concepts?|hud( in play)?|menus?|combat|exploration|story|in game|key frames?|frames?|misc|other|kits?)$', re.I)
SCREENS = [('References', r'^ref\b|\bref$|line ?up'),
           ('Title and menus', r'title|main ?menu|settings|options|pause|lobby|loading|join|splash|chapter|credits|accessib|rules|\bmenu'),
           ('Results and end screens', r'result|victory|defeat|fail|\bwin\b|\blose\b|game over|standings|award|ending'),
           ('Map, inventory and character', r'map|inventor|status|workshop|shop|skill|journal|memor|belonging|equip|craft|ledger'),
           ('Story and dialogue', r'dialog|cutscene|intro|note|letter|story'),
           ('Kits and style', r'\bkit|style|logo|font|icon|prompts? and buttons|button'),
           ('In play', r'.')]
ORDER = [r'^in play|hud|gameplay|key frame|battle|combat|three directions', r'^title|menu', r'map, inv', r'story|dialog', r'result|end screen',
         r'screen', r'character|cast|people', r'enem|creature|monster|boss', r'place|map|level|world|mine|forge|location', r'prop|weapon|item',
         r'mood|effect|art', r'kit|style|overview', r'^(?!ref)', r'']


def section_of(it):
    if it.get('section'):
        return it['section']
    cat = re.sub(r'^\d+[.)]?\s+', '', it.get('cat') or 'Screens').strip()
    if not GENERIC.match(cat):
        return cat
    return next(n for n, rx in SCREENS if re.search(rx, it['title'], re.I))


def section_order(names, wanted):
    def rank(n):
        if n == NOW:
            return (0, 0)
        if n in wanted:
            return (1, wanted.index(n))
        if re.search('reject', n, re.I):
            return (3, 0)
        return (2, next(i for i, rx in enumerate(ORDER) if re.search(rx, n, re.I)))
    return sorted(dict.fromkeys(names), key=rank)


def game_root(out_dir):
    return os.path.dirname(out_dir) if os.path.basename(out_dir).lower() == 'concept' else out_dir


def game_version(root):
    """The version in the engine's own settings: Unreal, then Unity. Empty when there is no engine project yet."""
    if glob.glob(os.path.join(root, '*.uproject')):
        f, rx = os.path.join(root, 'Config', 'DefaultGame.ini'), r'^ProjectVersion=(\S+)'
    else:
        f, rx = os.path.join(root, 'ProjectSettings', 'ProjectSettings.asset'), r'^\s*bundleVersion:\s*(\S+)'
    if not os.path.exists(f):
        return ''
    m = re.search(rx, open(f, encoding='utf-8', errors='replace').read(), re.M)
    return m.group(1) if m else ''


def live_items(out_dir, version):
    """One card per real screen of the running game, from ui/live/live.json; each picture says its version and day."""
    f = os.path.join(out_dir, 'ui', 'live', 'live.json')
    res = []
    for s in (json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []):
        vs = [{'label': ' · '.join(x for x in (p.get('version'), p.get('date')) if x), 'src': 'ui/live/' + p['file']}
              for p in s['pictures'] if os.path.exists(os.path.join(out_dir, 'ui', 'live', p['file']))]
        if vs:
            last = s['pictures'][-1].get('version', '')
            it = {'id': 'live_' + s['id'], 'title': s['title'], 'cat': 'Real screenshot', 'sec': NOW, 'status': 'pending', 'note': s.get('note', ''), 'versions': vs}
            if version and last != version:
                it['old'] = f'Taken in {last or "an older version"}, the game is now {version}'
            res.append(it)
    return res


def add_live(cfg_path, title, picture, version=''):
    cfg_path = os.path.abspath(cfg_path)
    cfg = runpy.run_path(cfg_path)['CONFIG'] if cfg_path.endswith('.py') else json.load(open(cfg_path, encoding='utf-8'))
    out_dir = os.path.dirname(os.path.normpath(os.path.join(os.path.dirname(cfg_path), cfg['out'])))
    folder = os.path.join(out_dir, 'ui', 'live')
    os.makedirs(folder, exist_ok=True)
    f = os.path.join(folder, 'live.json')
    screens = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else []
    sid = re.sub(r'\W+', '_', title.lower()).strip('_')
    s = next((x for x in screens if x['id'] == sid), None)
    if not s:
        s = {'id': sid, 'title': title, 'pictures': []}
        screens.append(s)
    n = 1 + max([int(m.group(1)) for p in os.listdir(folder) for m in [re.match(re.escape(sid) + r'_v(\d+)\.', p)] if m], default=0)
    try:
        from PIL import Image
        im = Image.open(picture).convert('RGB')
        im.thumbnail((1920, 1920))
        name = f'{sid}_v{n}.jpg'
        im.save(os.path.join(folder, name), quality=88)
    except ImportError:
        name = f'{sid}_v{n}{os.path.splitext(picture)[1].lower()}'
        shutil.copy2(picture, os.path.join(folder, name))
    d = datetime.date.fromtimestamp(os.path.getmtime(picture))
    s['pictures'].append({'file': name, 'version': version or game_version(game_root(out_dir)), 'date': f'{d.day} {d:%b %Y}'})
    json.dump(screens, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'in the game now: {title} -> ui/live/{name} ({s["pictures"][-1]["version"] or "no version"})')


def small_copies(versions, out_dir):
    """The cards show small copies from _thumbs/ (remade when a picture changes); the originals load only in the full-size view.
    Without Pillow, and for moving pictures, a card shows the original."""
    try:
        from PIL import Image
    except ImportError:
        return print('Pillow is not installed (pip install pillow): cards load the full-size pictures, which is slower')
    folder = os.path.join(out_dir, '_thumbs')

    def one(v):
        src = os.path.join(out_dir, v['src'])
        try:
            if os.path.splitext(src)[1].lower() not in ('.png', '.jpg', '.jpeg', '.webp', '.bmp'):
                return
            name = re.sub(r'\W+', '_', os.path.splitext(os.path.basename(src))[0])[:60] + '_' + hashlib.md5(v['src'].encode()).hexdigest()[:8] + '.webp'
            dst = os.path.join(folder, name)
            if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
                with Image.open(src) as im:
                    if getattr(im, 'is_animated', False):
                        return
                    im = im.convert('RGBA' if im.mode in ('RGBA', 'LA', 'P') else 'RGB')
                    im.thumbnail((800, 800), Image.LANCZOS)
                    os.makedirs(folder, exist_ok=True)
                    part = f'{dst}.{os.getpid()}.part'
                    im.save(part, 'WEBP', quality=82)
                os.replace(part, dst)
            v['thumb'] = '_thumbs/' + name
        except (OSError, ValueError) as err:
            print(f'no small copy of {v["src"]}: {err}')
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        list(pool.map(one, {v['src']: v for v in versions}.values()))
    if os.path.isdir(folder) and not os.path.exists(os.path.join(folder, '.gitignore')):
        open(os.path.join(folder, '.gitignore'), 'w').write('*\n')            # made again on every PC, so git does not need them
    done = {v['src']: v['thumb'] for v in versions if v.get('thumb')}
    for v in versions:
        if v['src'] in done:
            v['thumb'] = done[v['src']]


def tell_dashboard(out):
    """Put this hub on the dashboard of all hubs (~/UI_Hubs). A PC without the skill skips it."""
    d = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'ui-iteration-hub', 'dashboard.py')
    if os.path.exists(d) and not re.search(r'[\\/]starter[\\/]', out):
        r = subprocess.run([sys.executable, d, '--add', out], capture_output=True, text=True, encoding='utf-8', errors='replace')
        print('dashboard: ' + ((r.stdout.strip() if r.returncode == 0 else 'NOT updated: ' + r.stderr.strip()[-200:]) or 'done'))


def build(cfg_path):
    cfg_path = os.path.abspath(cfg_path)
    cfg = runpy.run_path(cfg_path)['CONFIG'] if cfg_path.endswith('.py') else json.load(open(cfg_path, encoding='utf-8'))
    base = os.path.dirname(cfg_path)
    out = os.path.normpath(os.path.join(base, cfg['out']))
    out_dir = os.path.dirname(out)
    project = project_name(cfg, out_dir)
    out = with_project(out, project)
    title = cfg.get('title') or 'UI Iteration Hub'
    if _squash(project) not in _squash(title):
        title = f'{project}: {title}'
    root = os.path.normpath(os.path.join(base, cfg['root'])) if cfg.get('root') else out_dir
    items = []
    for it in cfg['items']:
        vs = [x for v in it['versions'] for x in expand(v, root, out_dir)]
        if vs:
            for x in vs:
                if x['src'] in cfg.get('archive', []):
                    x['archived'] = True
            items.append({**{k: it[k] for k in it if k != 'versions'}, 'sec': section_of(it), 'versions': vs})
    version = game_version(game_root(out_dir))
    live = live_items(out_dir, version)
    items = live + items
    small_copies([v for it in items for v in it['versions']], out_dir)
    game = {'section': NOW, 'version': version, 'screens': len(live),
            'empty': f'No screenshots of version {version} yet. They are added from the running game after each UI change.' if version else 'The game cannot be played yet. Real screenshots appear here from the first playable build.'}
    theme = cfg.get('theme', 'dark-crimson')
    tpath = theme if theme.endswith('.css') else os.path.join(HERE, 'themes', theme + '.css')
    if not os.path.isabs(tpath) and not os.path.exists(tpath):
        tpath = os.path.join(base, tpath)
    data = {'title': title, 'game': game, 'sections': section_order([NOW] + [i['sec'] for i in items], cfg.get('sections', [])), 'subtitle': cfg.get('subtitle', ''), 'links': cfg.get('links', []),
            'storageKey': cfg.get('storageKey', 'ui_hub_' + re.sub(r'\W+', '_', title.lower())), 'items': items}
    html = open(os.path.join(HERE, 'hub_template.html'), encoding='utf-8').read()
    html = (html.replace('%%TITLE%%', title)
                .replace('%%THEME_CSS%%', open(tpath, encoding='utf-8').read())
                .replace('%%DATA%%', json.dumps(data, ensure_ascii=False, indent=1).replace('</', '<\\/')))
    open(out, 'w', encoding='utf-8').write(html)
    print(f"{os.path.basename(out)}: {len(items)} screens, {sum(len(i['versions']) for i in items)} images, theme {os.path.basename(tpath)}")
    tell_dashboard(out)
    return out


if __name__ == '__main__':
    if sys.argv[1:2] == ['--live']:
        if len(sys.argv) < 5:
            sys.exit(__doc__)
        add_live(*sys.argv[2:6])
        build(sys.argv[2])
    else:
        build(sys.argv[1] if len(sys.argv) > 1 else 'hub_config.json')
