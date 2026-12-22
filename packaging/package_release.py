"""Create separate, verified source and standalone ZIPs. No executable packing."""
import argparse
import hashlib
import json
import re
import shutil
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THEME = ('mcc-studio.ico', 'mcc-studio-master.png', 'mcc-chainlink.webp',
         'banner-blended.png', 'sidebar.png', 'wordmark-white.webp')
ICON_FILES = ('catalog.json', 'sprites.dat')
SOURCE_NAMES = ('run.py', 'requirements.txt', 'requirements-build.txt', 'README.md',
                'packaging/build-windows.ps1', 'packaging/package_release.py',
                'packaging/scan-release.ps1', 'packaging/README.md',
                '.github/workflows/windows-portable.yml', 'docs/USER-GUIDE.md',
                'docs/DRAW-TOOLBAR-REFINEMENT.md', 'docs/ICON-TEMPLATES.md', 'docs/SECURITY-INVESTIGATION.md', 'docs/original-inventory.json', 'docs/RC-VALIDATION.md',
                'docs/CENTRAL-REPORTING.md')
EXE = 'SC4 Icon Studio.exe'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def runtime_assets():
    files = [ROOT / 'assets/theme' / n for n in THEME]
    files += sorted((ROOT / 'assets/theme').glob('*.svg'))
    files += [ROOT / 'assets/icons' / n for n in ICON_FILES]
    files += sorted((ROOT / 'assets/icons').glob('*.rgba'))
    files += sorted((ROOT / 'assets/easter-egg').glob('*.webp'))
    return files

def source_files():
    files = [ROOT / n for n in SOURCE_NAMES] + runtime_assets()
    for folder, pattern in [('src/sc4studio', '*.py'), ('tests', '*.py')]:
        files += [p for p in (ROOT / folder).rglob(pattern) if '__pycache__' not in p.parts]
    # Reference fixtures are needed by the automated regression suite.
    files += [p for p in (ROOT / 'tests/fixtures').rglob('*') if p.is_file()
              and p.suffix.lower() in ('.png', '.svg', '.md', '.json')]
    return sorted(set(files))

def write_zip(path, pairs):
    # Fixed timestamps and permissions make the source ZIP reproducible.
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for name, data in sorted(pairs):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, data)
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP integrity check failed')
        names = z.namelist()
        if len(names) != len(set(names)) or any(n.startswith(('/', '\\')) or '..' in Path(n).parts for n in names):
            raise ValueError('Invalid ZIP paths')

def inspect_pe(data):
    if len(data) < 64 or data[:2] != b'MZ':
        raise ValueError('Not a PE executable')
    offset = struct.unpack_from('<I', data, 0x3c)[0]
    if offset + 24 > len(data) or data[offset:offset+4] != b'PE\0\0':
        raise ValueError('Invalid PE header')
    machine, sections = struct.unpack_from('<HH', data, offset+4)
    if machine != 0x8664:
        raise ValueError('Executable is not Windows x64')
    optional_size = struct.unpack_from('<H', data, offset+20)[0]
    start = offset + 24 + optional_size
    if start + sections*40 > len(data):
        raise ValueError('Invalid PE sections')
    names = [data[start+i*40:start+i*40+8].rstrip(b'\0').decode('ascii', 'replace') for i in range(sections)]
    if any(n.upper().startswith('UPX') for n in names):
        raise ValueError('UPX-packed executable is not permitted')
    return names

def main():
    ap = argparse.ArgumentParser()
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument('--standalone', type=Path)
    mode.add_argument('--onefile', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    if args.onefile:
        exe = args.onefile.resolve()
        files = [exe]
        pairs = [(EXE, exe.read_bytes())]
    else:
        dist = args.standalone.resolve()
        exe = dist / EXE
        files = [p for p in dist.rglob('*') if p.is_file()]
        pairs = [(p.relative_to(dist).as_posix(), p.read_bytes()) for p in files]
    sections = inspect_pe(exe.read_bytes())
    if args.onefile and exe.name != EXE:
        raise ValueError('Unexpected one-file executable name')
    if not args.onefile:
        validate_standalone(dist, exe, files)
    else:
        # The embedded payload is verified by launching the extracted EXE in CI.
        shutil.copy2(exe, out / EXE)
    source = out / 'SC4-Icon-Studio-v0.4.0-RC-Source.zip'
    binary = out / 'SC4-Icon-Studio-v0.4.0-RC-Win64.zip'
    write_zip(source, [(p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in source_files()])
    pairs.append(('User Guide.md', (ROOT / 'docs/USER-GUIDE.md').read_bytes()))
    write_zip(binary, pairs)
    manifest = {'version': '0.4.0 RC', 'packaging': 'nuitka-onefile' if args.onefile else 'nuitka-standalone',
                'executable': EXE, 'executable_sha256': digest(exe.read_bytes()),
                'pe_sections': sections, 'source_sha256': digest(source.read_bytes()),
                'windows_zip_sha256': digest(binary.read_bytes()),
                'files': [{'path': n, 'sha256': digest(d)} for n, d in sorted(pairs)]}
    (out / 'SHA256-MANIFEST.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in manifest.items() if k != 'files'}, indent=2))

def validate_standalone(dist, exe, files):
    forbidden = {'.py', '.pyc', '.pyo', '.pdb', '.bat', '.cmd', '.ps1', '.msi', '.scr', '.com', '.key', '.pfx'}
    bad = [str(p.relative_to(dist)) for p in files if p.suffix.lower() in forbidden
           or (p.suffix.lower() == '.exe' and p != exe)]
    if bad:
        raise ValueError('Unexpected distribution files: ' + ', '.join(bad))
    names = {p.relative_to(dist).as_posix().lower() for p in files}
    for required in [EXE, 'assets/icons/catalog.json', 'assets/icons/sprites.dat',
                     'assets/theme/mcc-studio.ico', 'assets/theme/banner-blended.png',
                     'assets/theme/wordmark-white.webp', 'qt6core.dll', 'qt6widgets.dll',
                     'python315.dll', 'PySide6/QtCore.pyd', 'PySide6/QtSvg.pyd',
                     'PySide6/qt-plugins/platforms/qwindows.dll',
                     'PySide6/qt-plugins/imageformats/qsvg.dll']:
        if required.lower() not in names:
            raise ValueError('Missing runtime file: ' + required)

if __name__ == '__main__':
    main()
