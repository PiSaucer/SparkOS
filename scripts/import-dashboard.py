#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Capture the tested dashboard port; keep recovered OS resources out of Git."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
CAPTURED = ROOT / 'desktop/dashboard/port/captured'
RUNTIME = Path(os.environ['SUNQUESTOS_RUNTIME_DIR']).resolve() if os.environ.get('SUNQUESTOS_RUNTIME_DIR') else ROOT / '.local/dashboard-runtime'
DEFAULT = ROOT / '.local' / 'dashboard-import'
REQUIRED = ('kano-dashboard', 'kano-qt-sdk', 'kano-app-launcher', 'kano-widgets', 'kano-app-catalog')
ASSETS = ('share', 'licenses', 'fonts', 'icons', 'assets', 'media')
TEXT = {'.qml', '.js', '.json', '.app', '.conf', '.ini', '.css', '.html', '.xml'}
BACKUP = re.compile(r'(^\.|~$|\.bak(?:\.|$)|\.backup(?:\.|$)|\.original(?:\.|$)|\.before[-.]|\.pre[-.]|\.log$|\.py[co]$)')


def ignored(name):
    return name in {'__pycache__', 'node_modules', 'user-content', 'profiles', 'saves', 'rootfs'} or bool(BACKUP.search(name))


def ignore(directory, names):
    return [name for name in names if ignored(name)]


def files(directory):
    for parent, dirs, names in os.walk(directory, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not ignored(d) and not (Path(parent) / d).is_symlink())
        for name in sorted(names):
            path = Path(parent) / name
            if not ignored(name) and path.is_file() and not path.is_symlink():
                yield path


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def relative_path(value):
    path = Path(value)
    if path.is_absolute() or '..' in path.parts or not path.parts:
        raise ValueError(f'Unsafe manifest path: {value}')
    return path


def checked(root, value):
    path = root / relative_path(value)
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Path escapes tree: {value}')
    return path


def git_ignored():
    if not RUNTIME.is_relative_to(ROOT):
        return
    if subprocess.run(['git', 'check-ignore', '-q', str(RUNTIME.relative_to(ROOT)) + '/'], cwd=ROOT).returncode:
        raise RuntimeError('The local dashboard runtime must be ignored by Git.')


def validate_source(source):
    for required in ('preview.py', 'backend/process.py', 'backend/commands.py', 'backend/context.py', 'backend/registry.py', 'share/kano-dashboard/KanoDashboard/dashboard.qml'):
        if not checked(source, required).is_file():
            raise RuntimeError(f'Missing port file: {required}')
    for name in REQUIRED:
        if not (source / 'share' / name).is_dir():
            raise RuntimeError(f'Missing share/{name}')


def copy_resources(source, runtime):
    validate_source(source)
    for name in ASSETS:
        path = source / name
        if path.is_dir():
            shutil.copytree(path, runtime / name, symlinks=True, ignore=ignore)
    # Runtime remains private. Reject symlink escapes outside the source tree;
    # rebase absolute internal links so they stay inside the copied runtime.
    source_resolved = source.resolve()
    runtime_resolved = runtime.resolve()
    for parent, dirs, names in os.walk(runtime, followlinks=False):
        for name in dirs + names:
            path = Path(parent) / name
            if path.is_symlink():
                target = os.readlink(path)
                target_path = Path(target)
                if target_path.is_absolute():
                    if not target_path.is_relative_to(source_resolved):
                        raise ValueError(f'Symlink escapes source tree: {path} -> {target}')
                    path.unlink()
                    path.symlink_to(os.path.relpath(runtime / target_path.relative_to(source_resolved), path.parent))
                else:
                    resolved = (path.parent / target_path).resolve()
                    if not resolved.is_relative_to(runtime_resolved):
                        raise ValueError(f'Relative symlink escapes runtime tree: {path} -> {target}')


def glue_files(source):
    for name in ('preview.py', 'run.sh'):
        if (source / name).is_file() and not (source / name).is_symlink():
            yield source / name
    for path in files(source / 'backend'):
        if path.suffix == '.py':
            yield path
    for path in sorted(source.glob('test-*.py')):
        if path.is_file() and not path.is_symlink():
            yield path
    for path in files(source / 'tests'):
        if path.suffix == '.py':
            yield path


def portable_glue(path, source, destination):
    data = path.read_text(encoding='utf-8')
    if path.suffix == '.py':
        # Replace the two known development checkout expressions with an
        # environment override. Keep the rest of the tested implementation.
        data, count = re.subn(r'Path\.home\(\)\s*/\s*[\"\']Projects[\"\']\s*/\s*[\"\']SunQuestOS[\"\']|Path\.home\(\)\s*/\s*[\"\']Projects/SunQuestOS[\"\']',
            'Path(__import__("os").environ.get("SUNQUESTOS_ROOT", str(Path.home() / "Projects/SunQuestOS")))', data)
        compile(data, str(path.name), 'exec')
    # Keep the exact original shell entry point for review; the repo runner
    # invokes preview.py itself, so a hardcoded developer cwd is not used.
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(data, encoding='utf-8')
    if path.suffix == '.sh':
        subprocess.run(['bash', '-n', str(destination)], check=True)
    return str(source) in data or str(ROOT) in data


def text_sources(runtime):
    for file in files(runtime / 'share'):
        if file.suffix.lower() in TEXT or file.name == 'qmldir':
            yield file


def baseline(rootfs, relative, names):
    exact = checked(rootfs, Path('usr') / relative)
    if exact.is_file():
        return exact
    # Catalog entries were copied into a synthetic directory. Resolve each
    # original by its filename only if the package image gives one match.
    if relative.parts[:2] == ('share', 'kano-app-catalog'):
        matches = names.get(relative.name, [])
        if len(matches) == 1:
            return matches[0]
    return None


def catalog_index(rootfs):
    names = {}
    for file in (rootfs / 'usr/share').rglob('*.app'):
        if file.is_file() and file.resolve().is_relative_to(rootfs):
            names.setdefault(file.name, []).append(file)
    return names


def capture(source, rootfs):
    git_ignored()
    source, rootfs = source.resolve(), rootfs.resolve()
    if not (rootfs / 'usr/share').is_dir():
        raise RuntimeError('Recovered rootfs/usr/share not found.')
    if CAPTURED.exists() or RUNTIME.exists():
        raise RuntimeError('Capture or runtime already exists; move it to an ignored backup before recapturing.')
    validate_source(source)
    ROOT.joinpath('.local').mkdir(exist_ok=True)
    CAPTURED.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='dashboard-import-', dir=ROOT / '.local') as temp:
        work = Path(temp)
        runtime, captured = work / 'runtime', work / 'captured'
        runtime.mkdir()
        captured.mkdir()
        copy_resources(source, runtime)
        manifest = {'format': 1, 'baseline': 'Recovered Kano OS Jessie rootfs', 'glue': [], 'patches': [], 'review_local_only': [], 'removed_source_files': [], 'hardcoded_path_review': []}
        for original in glue_files(source):
            rel = original.relative_to(source)
            destination = captured / 'glue' / rel
            if portable_glue(original, source, destination):
                manifest['hardcoded_path_review'].append(rel.as_posix())
            manifest['glue'].append({'path': rel.as_posix(), 'sha256': digest(destination)})
        names = catalog_index(rootfs)
        for modified in text_sources(runtime):
            rel = modified.relative_to(runtime)
            if str(source).encode() in modified.read_bytes() or str(ROOT).encode() in modified.read_bytes():
                manifest['hardcoded_path_review'].append(rel.as_posix())
            original = baseline(rootfs, rel, names)
            if original is None:
                manifest['review_local_only'].append({'path': rel.as_posix(), 'sha256': digest(modified)})
                continue
            old, new = digest(original), digest(modified)
            if old == new:
                continue
            patch = Path('patches') / (rel.as_posix() + '.patch')
            result = subprocess.run(['diff', '-u', '--label', 'a/' + rel.as_posix(), '--label', 'b/' + rel.as_posix(), str(original), str(modified)], capture_output=True)
            if result.returncode != 1 or not result.stdout.startswith(b'--- '):
                raise RuntimeError(f'Cannot create text patch: {rel}')
            (captured / patch).parent.mkdir(parents=True, exist_ok=True)
            (captured / patch).write_bytes(result.stdout)
            manifest['patches'].append({'path': rel.as_posix(), 'baseline': original.relative_to(rootfs).as_posix(), 'patch': patch.as_posix(), 'original_sha256': old, 'ported_sha256': new})
        # Detect removed legacy text files separately, including catalog entries.
        for name in REQUIRED[:-1]:
            original_dir = rootfs / 'usr/share' / name
            for original in files(original_dir):
                if original.suffix.lower() not in TEXT and original.name != 'qmldir':
                    continue
                rel = Path('share') / name / original.relative_to(original_dir)
                if not (runtime / rel).exists():
                    manifest['removed_source_files'].append(rel.as_posix())
        (captured / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        sync(runtime, captured)
        runtime.rename(RUNTIME)
        try:
            captured.rename(CAPTURED)
        except BaseException:
            RUNTIME.rename(runtime)
            raise
    unknown = sorted(p.name for p in source.iterdir() if p.name not in (*ASSETS, 'backend', 'preview.py', 'run.sh', 'tests') and not p.name.startswith('test-') and not ignored(p.name))
    print(f'Captured {len(manifest["glue"])} glue files and {len(manifest["patches"])} source patches.')
    print('Runtime (ignored):', RUNTIME)
    print('Review before staging:', CAPTURED)
    for key in ('review_local_only', 'removed_source_files', 'hardcoded_path_review'):
        print(f'{key}: {len(manifest[key])}')
    print('Other top-level items retained in original port:', ', '.join(unknown) or 'none')
    print('Original port and profile unchanged; no files staged or committed.')


def _atomic_write_bytes(target, data):
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        raise RuntimeError(f'Refusing to overwrite symlink: {target}')
    fd, tmp_name = tempfile.mkstemp(prefix='.tmp-', dir=target.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
        os.replace(tmp, target)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def sync(runtime, captured):
    manifest = json.loads((captured / 'manifest.json').read_text(encoding='utf-8'))
    for entry in manifest['patches']:
        path = checked(runtime, entry['path'])
        if path.is_symlink() or not path.is_file():
            raise RuntimeError(f'Missing regular runtime source: {entry["path"]}')
        current = digest(path)
        if current == entry['ported_sha256']:
            continue
        if current != entry['original_sha256']:
            raise RuntimeError(f'Unexpected runtime source modification: {entry["path"]}')
        patch = checked(captured, entry['patch'])
        with tempfile.TemporaryDirectory(prefix='dashboard-patch-') as temp:
            output = Path(temp) / 'patched'
            subprocess.run(['patch', '--batch', '--forward', '--output', str(output), str(path), str(patch)], check=True)
            patched_bytes = output.read_bytes()
            if hashlib.sha256(patched_bytes).hexdigest() != entry['ported_sha256']:
                raise RuntimeError(f'Patch hash mismatch: {entry["path"]}')
            _atomic_write_bytes(path, patched_bytes)
    for relative in manifest['removed_source_files']:
        if checked(runtime, relative).exists():
            raise RuntimeError(f'Runtime must match the tested port; unexpected legacy source: {relative}')
    for entry in manifest['review_local_only']:
        path = checked(runtime, entry['path'])
        if not path.is_file() or digest(path) != entry['sha256']:
            raise RuntimeError(f'Missing or changed local-only resource: {entry["path"]}')
    # Source of truth is the repository after capture; edited glue is allowed.
    for entry in manifest['glue']:
        original = checked(captured / 'glue', entry['path'])
        target = checked(runtime, entry['path'])
        data = original.read_bytes()
        if original.suffix == '.py':
            compile(data, original.name, 'exec')
        _atomic_write_bytes(target, data)


def prepare(source):
    git_ignored()
    if RUNTIME.exists():
        raise RuntimeError('Runtime already exists. Move it aside before preparing.')
    if not (CAPTURED / 'manifest.json').is_file():
        raise RuntimeError('Capture the tested dashboard port first.')
    ROOT.joinpath('.local').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='dashboard-prepare-', dir=ROOT / '.local') as temp:
        runtime = Path(temp) / 'runtime'
        runtime.mkdir()
        copy_resources(source.resolve(), runtime)
        sync(runtime, CAPTURED)
        runtime.rename(RUNTIME)


def run():
    git_ignored()
    if not RUNTIME.is_dir() or not CAPTURED.is_dir():
        raise RuntimeError('Capture or prepare the dashboard runtime first.')
    sync(RUNTIME, CAPTURED)
    env = os.environ.copy()
    sys.path.insert(0, str(ROOT / 'src'))
    from sunquestos_core.environment import app_environment
    env = app_environment(ROOT, env)
    env['SUNQUESTOS_ROOT'] = str(ROOT)
    if not env.get('WAYLAND_DISPLAY') and not env.get('DISPLAY'):
        directory = Path(env.get('XDG_RUNTIME_DIR', f'/run/user/{os.getuid()}'))
        if (directory / 'wayland-0').is_socket():
            env['XDG_RUNTIME_DIR'] = str(directory)
            env['WAYLAND_DISPLAY'] = 'wayland-0'
    if env.get('WAYLAND_DISPLAY'):
        env.setdefault('QT_QPA_PLATFORM', 'wayland')
        env.setdefault('SDL_VIDEODRIVER', 'wayland')
    env.setdefault('SAL_USE_VCLPLUGIN', 'gtk3')
    return subprocess.run(['/usr/bin/python3', str(RUNTIME / 'preview.py')], cwd=RUNTIME, env=env).returncode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    cap = sub.add_parser('capture')
    cap.add_argument('--source', type=Path, default=DEFAULT / 'dashboard-port')
    cap.add_argument('--rootfs', type=Path, default=DEFAULT / 'rootfs')
    prep = sub.add_parser('prepare')
    prep.add_argument('--source', type=Path, default=DEFAULT / 'dashboard-port')
    sub.add_parser('run')
    args = parser.parse_args()
    try:
        if args.command == 'capture':
            capture(args.source, args.rootfs)
        elif args.command == 'prepare':
            prepare(args.source)
        else:
            return run()
        return 0
    except (OSError, RuntimeError, ValueError, subprocess.CalledProcessError) as error:
        print(f'Error: {error}', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
