"""One page that shows every UI iteration hub on this PC.

  python dashboard.py                 look for hubs, rebuild the page
  python dashboard.py --open          the same, then open it (the desktop icon runs this)
  python dashboard.py --add <hub>     add one hub page (make_hub.py does this after every build)
  python dashboard.py --icon          put the "UI Hubs" icon on the desktop

Page and list: ~/UI_Hubs/index.html, hubs.js, hubs.json. An open page picks up new hubs within a few seconds.
A project folder beside a known one is searched each time, so hubs made by an older make_hub.py are found too.
"""
import glob, hashlib, json, os, re, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path.home() / 'UI_Hubs'
LIST = OUT / 'hubs.json'
SKIP = re.compile(r'[\\/](starter|_backups|_work|worktrees|templates?)[\\/]', re.I)


def project_dir(hub):
    return hub.parent.parent if hub.parent.name.lower() == 'concept' else hub.parent


def known():
    try:
        return json.loads(LIST.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []


def search(paths):
    """The hubs already on the list, and any new one in the folders beside them."""
    found = {}
    for p in paths:
        p = Path(p)
        around = project_dir(p).parent
        for q in [str(p)] + glob.glob(str(around / '*' / 'Concept' / '*.html')) + glob.glob(str(around / '_side' / '*' / 'Concept' / '*.html')):
            q = Path(q).resolve()
            if q.is_file() and not SKIP.search(str(q)):
                found[str(q).lower()] = q
    return sorted(found.values())


def data_of(hub):
    t = hub.read_text(encoding='utf-8', errors='replace')
    i = t.find('const HUB =')
    if i < 0:
        return None                                        # a page that only sends you on to the renamed hub
    try:
        return json.JSONDecoder().raw_decode(t[t.index('{', i):])[0]
    except ValueError:
        return None


def cover(hub, items):
    """The newest picture of the title or menu, else the HUD, else the first screen; as a small copy."""
    def rank(it):
        s = (it['id'] + ' ' + it['title']).lower()
        return (bool(re.search('reject', it.get('cat', ''), re.I)), next((n for n, w in enumerate(('title', 'main menu', 'main_menu', 'menu', 'hud')) if w in s), 9))
    for it in sorted(items, key=lambda it: (rank(it)[0], it.get('sec') != 'In the game now', rank(it)[1])):
        for v in reversed(it['versions']):
            p = (hub.parent / v['src']).resolve()
            if not p.is_file():
                continue
            try:
                from PIL import Image
                t = OUT / 'covers' / (hashlib.md5(f'{p}{p.stat().st_mtime}'.encode()).hexdigest()[:12] + '.jpg')
                if not t.exists():
                    t.parent.mkdir(parents=True, exist_ok=True)
                    im = Image.open(p).convert('RGB')
                    im.thumbnail((800, 800))
                    im.save(t, quality=84)
                return 'covers/' + t.name
            except Exception:                              # no Pillow, or a file it cannot read
                return p.as_uri()
    return ''


def entry(hub):
    d = data_of(hub)
    if d is None:
        return None
    root = project_dir(hub)
    engine = 'Unreal' if any(root.glob('*.uproject')) or 'unreal' in str(root).lower() else 'Unity' if (root / 'ProjectSettings').is_dir() or 'unity' in str(root).lower() else ''
    items = d.get('items', [])
    stem_l = hub.stem.lower()
    if 'concept' in stem_l:
        page_label = 'Concept art'
    elif 'iteration_hub' in stem_l or stem_l.endswith('_ui_hub') or stem_l == 'ui_hub':
        page_label = 'UI'
    elif '_' in hub.stem:
        page_label = hub.stem.split('_', 1)[1].replace('_', ' ')
    else:
        page_label = 'Concept art'
    name = re.sub(r'(UI )?iteration hub', '', d.get('title', '').split(': ')[0], flags=re.I).strip()
    name = re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', name)          # ExampleGame reads as ExampleGame
    return {'id': re.sub(r'\W+', '-', f'{root.name}-{engine}'.lower()).strip('-'), 'name': name or root.name,
            'engine': engine, 'folder': str(root), 'cover': cover(hub, items), 'time': int(hub.stat().st_mtime),
            'pages': [{'label': page_label, 'url': hub.as_uri(), 'key': d.get('storageKey', ''),
                       'items': [{'id': i['id'], 's': i.get('status') or i.get('defaultStatus') or 'pending'} for i in items]}],
            'version': d.get('game', {}).get('version', ''),
            'docs': [{'id': i, 'label': n, 'url': p.as_uri()} for i, n, p in (('wiki', 'Wiki', root / 'GDD' / 'index.html'), ('codex', 'Codex', root / 'GDD' / 'codex.html'),
                     ('library', 'Library', root / 'GDD' / 'library.html'), ('tasks', 'Task board', root / 'Docs' / 'coordination' / 'kanban.html')) if p.exists()]}


def one_per_project(entries):
    """Two pages of one project folder (UI hub, concept art) are one card; the UI hub leads when it has pictures."""
    by = {}
    for e in sorted(entries, key=lambda e: (not e['pages'][0]['items'], e['pages'][0]['label'] != 'UI')):
        k = e['folder'].lower()
        if k not in by:
            by[k] = e
            continue
        m = by[k]
        m['pages'] += e['pages']
        m['time'] = max(m['time'], e['time'])
        m['cover'] = m['cover'] or e['cover']
    return list(by.values())


def write(path, text):
    """Whole file at once: several sessions may build at the same time."""
    f, t = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(f, 'w', encoding='utf-8') as h:
        h.write(text)
    for n in range(20):
        try:
            return os.replace(t, path)
        except PermissionError:
            time.sleep(0.1)
    os.unlink(t)


def refresh(add=()):
    OUT.mkdir(parents=True, exist_ok=True)
    listed = known()
    hubs, entries = [], []
    for h in search(listed + [str(Path(a).resolve()) for a in add]):
        try:
            e = entry(h)
        except (OSError, KeyError, TypeError, AttributeError):
            e = None
        if e:
            hubs.append(str(h)); entries.append(e)
    away = [p for p in listed if not Path(p).exists() and not Path(Path(p).anchor).exists()]      # its drive is unplugged: keep it for later
    write(LIST, json.dumps(hubs + away, indent=1, ensure_ascii=False))
    entries = one_per_project(entries)
    entries.sort(key=lambda e: -e['time'])
    write(OUT / 'hubs.js', 'window.gotHubs(' + json.dumps(entries, ensure_ascii=False).replace('</', '<\\/') + ')')
    write(OUT / 'index.html', (HERE / 'dashboard.html').read_text(encoding='utf-8'))
    return entries


def make_icon():
    from PIL import Image, ImageDraw
    S = Image.new('RGBA', (256, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(S)
    d.rounded_rectangle((8, 8, 248, 248), 44, fill='#20242c')
    for x, y, c in ((40, 48, '#f2b84b'), (134, 48, '#e8ebf0'), (40, 138, '#e8ebf0'), (134, 138, '#56c08d')):
        d.rounded_rectangle((x, y, x + 82, y + 70), 12, fill=c)
    OUT.mkdir(parents=True, exist_ok=True)
    S.save(OUT / 'ui_hubs.ico', sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
    ps = ("$d=[Environment]::GetFolderPath('Desktop'); $s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'UI Hubs.lnk'));"
          "$s.TargetPath=(Get-Command pythonw.exe).Source; $s.Arguments='\"" + str(HERE / 'dashboard.py') + "\" --open';"
          "$s.WorkingDirectory='" + str(OUT) + "'; $s.IconLocation='" + str(OUT / 'ui_hubs.ico') + "'; $s.Description='Every UI iteration hub in one place'; $s.Save(); Join-Path $d 'UI Hubs.lnk'")
    print(subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True).stdout.strip())


if __name__ == '__main__':
    a = sys.argv[1:]
    e = refresh(a[1:] if a[:1] == ['--add'] else ())
    if a[:1] == ['--icon']:
        make_icon()
    if a[:1] == ['--open']:
        os.startfile(OUT / 'index.html')
    if sys.stdout:                                         # pythonw has no console
        print(f'{len(e)} projects on {OUT / "index.html"}')
