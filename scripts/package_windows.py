"""Build an offline portable Windows x64 ZIP; run from the repository root."""
import hashlib
import importlib.metadata as metadata
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
OUTPUT = ROOT / 'portable'
NAME = 'Desk Controller'
ARCHIVE = OUTPUT / 'Desk_Controller_Windows_x64.zip'


def copy_notices(folder):
    notices = folder / 'Third-party licenses'
    notices.mkdir()
    # Retain license and notice files provided with the redistributed wheels.
    for package in ('PySide6-Essentials', 'shiboken6', 'pyserial', 'PyInstaller'):
        dist = metadata.distribution(package)
        destination = notices / package
        for entry in dist.files or ():
            if any(part.lower().startswith(('license', 'copying', 'notice', 'third_party'))
                   for part in entry.parts):
                path = Path(dist.locate_file(entry))
                if path.is_file():
                    target = destination.joinpath(*entry.parts)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(path, target)
    python_license = Path(sys.base_prefix) / 'LICENSE.txt'
    if python_license.is_file():
        shutil.copyfile(python_license, notices / 'Python-LICENSE.txt')
    (notices / 'Sources.txt').write_text(
        'Qt for Python / Shiboken: https://code.qt.io/cgit/pyside/pyside-setup.git/\n'
        'Qt source: https://download.qt.io/official_releases/qt/6.8/6.8.3/\n'
        'Python: https://www.python.org/downloads/source/\n'
        'pySerial: https://github.com/pyserial/pyserial\n'
        'PyInstaller: https://github.com/pyinstaller/pyinstaller\n'
        'The Qt and Python libraries are separate files in _internal, not statically linked.\n',
        encoding='utf-8')


def main():
    if os.name != 'nt' or platform.machine().lower() not in ('amd64', 'x86_64'):
        raise SystemExit('Run this build with 64-bit CPython on Windows.')
    os.chdir(ROOT)
    from PIL import Image
    work = ROOT / 'build'
    work.mkdir(exist_ok=True)
    icon = work / 'desk-controller.ico'
    with Image.open(ROOT / 'assets/desk-controller.png') as png:
        png.save(icon, sizes=[(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)])
    subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
                    '--onedir', '--windowed', '--noupx', '--name', NAME,
                    '--icon', str(icon), '--exclude-module', 'PyQt5',
                    '--add-data', 'assets/desk-controller.png:assets',
                    'desk_gui.py'], check=True)
    folder = DIST / NAME
    if not (folder / (NAME + '.exe')).is_file():
        raise RuntimeError('missing Windows executable')
    shutil.copyfile(ROOT / 'portable/README.md', folder / 'README.txt')
    copy_notices(folder)
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    versions = subprocess.check_output([sys.executable, '-m', 'pip', 'freeze'], text=True)
    build_info = f'Source commit: {source}\nPython: {sys.version}\nArchitecture: {platform.machine()}\n\n{versions}'
    (folder / 'BUILD_INFO.txt').write_text(build_info, encoding='utf-8')
    OUTPUT.mkdir(exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path in sorted(folder.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(DIST))
    if ARCHIVE.stat().st_size >= 95 * 1024 * 1024:
        raise RuntimeError('archive exceeds safe GitHub single-file size')
    with ARCHIVE.open('rb') as file:
        digest = hashlib.file_digest(file, 'sha256').hexdigest()
    (OUTPUT / (ARCHIVE.name+'.sha256')).write_text(f'{digest}  {ARCHIVE.name}\n', encoding='ascii')
    print(f'{ARCHIVE.name}: {ARCHIVE.stat().st_size} bytes, SHA-256 {digest}')


if __name__ == '__main__':
    main()
