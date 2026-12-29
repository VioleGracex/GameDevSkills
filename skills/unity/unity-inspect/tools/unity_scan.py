"""Read-only Unity inventory. Python 3.11+, standard library; never starts Unity."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys


BUNDLED_PLUGINS = frozenset({'.androidlib', '.bundle', '.framework', '.plugin'})


def asset_boundary(project: Path, path: Path):
    """Unity imports the outer plug-in directory, not its individual descendants."""
    cursor = project
    for part in path.relative_to(project).parts:
        cursor /= part
        if cursor.suffix.lower() in BUNDLED_PLUGINS and cursor.is_dir():
            return cursor
    return path


def files_under(root: Path, include_directories=False):
    """Do not traverse symlinks/junctions into another project or private directory."""
    if root.suffix.lower() in BUNDLED_PLUGINS:
        return
    for current, dirs, names in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith('.') and not
                         (Path(current) / d).is_symlink() and not
                         getattr(Path(current) / d, 'is_junction', lambda: False)())
        if include_directories:
            for name in dirs:
                yield Path(current) / name
        dirs[:] = [name for name in dirs if Path(name).suffix.lower() not in BUNDLED_PLUGINS]
        for name in sorted(names):
            path = Path(current) / name
            if not path.is_symlink():
                yield path


def read_json(path: Path):
    with path.open(encoding='utf-8-sig') as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ValueError(f'Expected a JSON object: {path}')
    return value


def within(project: Path, value: str, suffix: str | None = None):
    path = (project / value).resolve()
    if not path.is_relative_to(project) or not path.is_file() and not path.is_dir():
        raise ValueError(f'Path must exist inside --project: {value}')
    if suffix and path.suffix.lower() != suffix:
        raise ValueError(f'Expected {suffix} file: {value}')
    parts = path.relative_to(project).parts
    if not parts or parts[0] not in ('Assets', 'Packages'):
        raise ValueError('Asset/scene scope must be under Assets or embedded Packages')
    return path


def build_scenes(text: str):
    scenes = []
    item = None
    for line in text.splitlines():
        match = re.match(r'^\s*- enabled:\s*(\d+)\s*$', line)
        if match:
            item = {'enabled': match[1] == '1'}
            scenes.append(item)
        elif item is not None:
            match = re.match(r'^\s+(path|guid):\s*(.*?)\s*$', line)
            if match:
                item[match[1]] = match[2].strip('"\'')
    return scenes


def scan_project(project: Path, scenes=(), asset_roots=()):
    project = project.resolve()
    findings = []

    def finding(level, code, message, recommendation):
        findings.append(dict(level=level, code=code, message=message,
                             recommendation=recommendation))

    for relative in ('Assets', 'Packages/manifest.json', 'ProjectSettings/ProjectVersion.txt'):
        if not (project / relative).exists():
            raise ValueError(f'Not a Unity project: missing {relative}')
    version_text = (project / 'ProjectSettings/ProjectVersion.txt').read_text(encoding='utf-8-sig')
    version = re.search(r'^m_EditorVersion:\s*(\S+)', version_text, re.M)
    if not version:
        finding('error', 'editor_version_missing', 'Editor version could not be parsed.',
                'Inspect ProjectVersion.txt; do not select a different Editor implicitly.')
    manifest_path = project / 'Packages/manifest.json'
    manifest = read_json(manifest_path)
    dependencies = manifest.get('dependencies')
    if not isinstance(dependencies, dict) or any(not isinstance(v, str) for v in dependencies.values()):
        raise ValueError('manifest dependencies must be an object of string versions')
    lock_path = project / 'Packages/packages-lock.json'
    lock = read_json(lock_path).get('dependencies', {}) if lock_path.exists() else {}
    if not isinstance(lock, dict):
        raise ValueError('packages-lock dependencies must be an object')
    if not lock_path.exists():
        finding('warning', 'lock_missing', 'packages-lock.json is absent.',
                'Resolve packages through the selected Editor in an authorized session.')
    packages = []
    for name, requested in sorted(dependencies.items()):
        resolved = lock.get(name, {})
        if not isinstance(resolved, dict):
            raise ValueError(f'Invalid lock entry: {name}')
        package = dict(name=name, requested=requested, resolved=resolved.get('version'),
                       source=resolved.get('source'), revision=resolved.get('hash'))
        if lock_path.exists() and name not in lock:
            finding('warning', 'direct_dependency_not_locked', name,
                    'Inspect package resolution; presence in manifest is not installation evidence.')
        if re.fullmatch(r'\d+\.\d+\.\d+(?:[-+][\w.-]+)?', requested) and resolved.get('version') not in (None, requested):
            finding('warning', 'lock_version_mismatch', f'{name}: {requested} versus {resolved.get("version")}',
                    'Inspect manifest/lock provenance before resolving packages.')
        if requested.startswith('file:'):
            target = (manifest_path.parent / requested[5:]).resolve()
            package['local_path'] = str(target)
            if not (target / 'package.json').is_file():
                finding('error', 'local_package_missing', f'{name}: {target}',
                        'Restore the explicitly linked package; do not rewrite the manifest automatically.')
        elif (requested.startswith(('http:', 'https:', 'git:')) and
              not re.search(r'#[0-9a-fA-F]{7,40}$', requested)):
            finding('warning', 'git_dependency_unpinned', name,
                    'Review and pin an approved Git revision for reproducibility.')
        packages.append(package)

    settings_path = project / 'ProjectSettings/ProjectSettings.asset'
    settings = settings_path.read_text(encoding='utf-8-sig') if settings_path.exists() else ''
    active = re.search(r'^\s*activeInputHandler:\s*(\d+)\s*$', settings, re.M)
    input_mode = {'0': 'old', '1': 'input_system', '2': 'both'}.get(active[1], 'unknown') if active else 'unknown'
    if input_mode in ('input_system', 'both') and 'com.unity.inputsystem' not in dependencies:
        finding('warning', 'input_package_not_direct', f'Input mode: {input_mode}.',
                'Check whether Input System is actually resolved as a transitive package.')
    if input_mode == 'old' and 'com.unity.inputsystem' in dependencies:
        finding('info', 'input_package_inactive', 'Input System is declared; active handler is Old.',
                'Preserve the project input contract; do not switch handlers automatically.')
    build_path = project / 'ProjectSettings/EditorBuildSettings.asset'
    builds = build_scenes(build_path.read_text(encoding='utf-8-sig')) if build_path.exists() else []
    enabled = [s for s in builds if s['enabled']]
    for scene in enabled:
        try:
            within(project, scene.get('path', ''), '.unity')
        except ValueError:
            finding('error', 'build_scene_missing', scene.get('path', '(empty path)'),
                    'Choose an existing .unity scene inside the project build configuration.')
    all_files = list(files_under(project / 'Assets'))
    profile_paths = [p for p in all_files if p.suffix == '.asset' and
                     any(s.lower().replace(' ', '') == 'buildprofiles' for s in p.parts)]
    if not enabled:
        finding('warning', 'no_enabled_legacy_build_scenes', 'No enabled scenes in EditorBuildSettings.',
                'Verify the selected Build Profile; its scene override may differ from legacy settings.')
    structure = dict(asset_folders=sorted(p.name for p in (project / 'Assets').iterdir() if p.is_dir()),
                     csharp_files=sum(p.suffix == '.cs' for p in all_files),
                     test_csharp_files=sum(p.suffix == '.cs' and any(x.lower() == 'tests' for x in p.parts) for p in all_files),
                     asmdef_files=sum(p.suffix == '.asmdef' for p in all_files),
                     scenes=[p.relative_to(project).as_posix() for p in all_files if p.suffix == '.unity'],
                     build_profiles=[p.relative_to(project).as_posix() for p in profile_paths])
    roots = [asset_boundary(project, within(project, value)) for value in asset_roots]
    catalog = {}
    missing, orphan, invalid, duplicates = [], [], [], []
    scoped_files = {p for root in roots for p in (files_under(root, True) if root.is_dir() else [root])}
    for root in roots:
        if root not in (project / 'Assets', project / 'Packages'):
            scoped_files.add(root)
            sidecar = Path(str(root) + '.meta')
            if sidecar.is_file() and not sidecar.is_symlink():
                scoped_files.add(sidecar)
    for path in sorted(scoped_files):
        relative = path.relative_to(project).as_posix()
        if path.suffix == '.meta':
            if not Path(str(path)[:-5]).exists():
                orphan.append(relative)
            with path.open(encoding='utf-8-sig', errors='replace') as stream:
                match = re.search(r'^guid:\s*([0-9a-fA-F]{32})\s*$', stream.read(4096), re.M)
            if not match:
                invalid.append(relative)
            else:
                guid = match[1].lower()
                if guid in catalog:
                    duplicates.append([catalog[guid], relative])
                else:
                    catalog[guid] = relative
        elif not path.name.startswith('.') and not Path(str(path) + '.meta').is_file():
            missing.append(relative)
    for items, code, description in ((missing, 'missing_meta', 'Assets without sidecar .meta'),
                                     (orphan, 'orphan_meta', 'Orphan .meta files'),
                                     (invalid, 'invalid_meta_guid', 'Missing/invalid GUID'),
                                     (duplicates, 'duplicate_guid', 'Duplicate GUID in selected scopes')):
        if items:
            finding('error', code, f'{description}: {len(items)}; examples: {items[:10]}',
                    'Inspect version control and restore correct metadata; never regenerate blindly.')
    scene_reports = []
    for value in scenes:
        path = within(project, value, '.unity')
        text = path.read_text(encoding='utf-8-sig', errors='replace')
        if not text.startswith('%YAML'):
            finding('warning', 'scene_not_text_yaml', value,
                    'Inspect this scene through the selected Editor; static text parsing is unavailable.')
            scene_reports.append(dict(path=value, format='unsupported'))
            continue
        refs = {g.lower() for g in re.findall(r'guid:\s*([a-fA-F0-9]{32})', text)
                if not g.startswith('0000000000000000')}
        unresolved = sorted(refs - catalog.keys())
        missing_scripts = len(re.findall(r'm_Script:\s*\{fileID:\s*0\s*\}', text))
        if missing_scripts:
            finding('error', 'scene_null_script', f'{value}: {missing_scripts} null script references',
                    'Inspect missing components in the scene and restore the intended scripts.')
        scene_reports.append(dict(path=path.relative_to(project).as_posix(), format='unity_yaml',
                                  game_objects=len(re.findall(r'^--- !u!1 &', text, re.M)),
                                  null_script_references=missing_scripts, guid_references=len(refs),
                                  references_resolved_in_scope=len(refs & catalog.keys()),
                                  unresolved_in_scope=unresolved))
        if unresolved:
            finding('info', 'scene_guid_scope_incomplete', f'{value}: {len(unresolved)} GUIDs outside selected index',
                    'Index the relevant asset roots or inspect package references in Editor. Unresolved here does not prove a broken reference.')
    return dict(schema_version=1, tool='studio-kit-unity-scan', project=str(project),
                evidence_level='static_only', editor_ready='not_checked',
                readiness='static_attention' if any(f['level'] == 'error' for f in findings) else 'static_inventory_complete_runtime_unverified',
                editor_version=version[1] if version else None, input_mode=input_mode,
                packages=packages, lock_present=lock_path.exists(), build_scenes=builds,
                structure=structure, selected_scenes=scene_reports,
                metadata=dict(scopes=[str(p) for p in roots], indexed_guids=len(catalog),
                              missing_meta=len(missing), orphan_meta=len(orphan),
                              invalid_guids=len(invalid), duplicate_guids=len(duplicates)),
                findings=findings,
                limitations=['No Editor/MCP readiness, compilation, tests, imports or builds executed.',
                             'YAML inspection is structural, not a Unity serialization validator.',
                             'GUID resolution covers only explicitly selected metadata scopes; registry packages are not indexed.'])


def markdown(report):
    lines = ['# Unity static inventory', '', f'Project: {report["project"]}',
             f'Editor: {report["editor_version"]}; input: {report["input_mode"]}',
             f'Readiness: {report["readiness"]}; Editor connection: not checked', '',
             f'Direct packages: {len(report["packages"])}; lock: {report["lock_present"]}',
             f'C#: {report["structure"]["csharp_files"]}; test C#: {report["structure"]["test_csharp_files"]}; asmdef: {report["structure"]["asmdef_files"]}', '',
             '## Findings', '']
    lines += [f'- [{f["level"]}] {f["code"]}: {f["message"]} Recommendation: {f["recommendation"]}' for f in report['findings']]
    lines += ['', '## Structured evidence', '', '```json', json.dumps({k: report[k] for k in ('packages', 'build_scenes', 'structure', 'metadata', 'selected_scenes')}, ensure_ascii=False, indent=2), '```', '', '## Limits', '']
    return '\n'.join(lines + ['- ' + item for item in report['limitations']])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', type=Path, required=True)
    parser.add_argument('--scene', action='append', default=[], help='Selected .unity path inside project; repeatable')
    parser.add_argument('--asset-root', action='append', default=[], help='Metadata index scope, e.g. Assets/_Game; repeatable')
    parser.add_argument('--format', choices=('json', 'markdown'), default='json')
    parser.add_argument('--fail-on', choices=('error', 'warning', 'never'), default='error')
    args = parser.parse_args(argv)
    try:
        report = scan_project(args.project, args.scene, args.asset_root)
    except (OSError, ValueError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2) if args.format == 'json' else markdown(report))
    levels = {'error'} if args.fail_on == 'error' else {'error', 'warning'} if args.fail_on == 'warning' else set()
    return int(any(f['level'] in levels for f in report['findings']))


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
