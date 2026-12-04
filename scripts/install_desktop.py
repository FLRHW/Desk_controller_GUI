#!/usr/bin/env python3
"""Install a per-user Desk Controller launcher; never opens USB or starts motion."""
import argparse
import os
from pathlib import Path
import sys

DESKTOP_ID = 'desk-controller'


def desktop_value(value):
    return str(value).replace('\\', '\\\\').replace('\n', '\\n').replace('\r', '\\r').replace('\t', '\\t')


def exec_argument(value):
    # Desktop Exec quoting is not shell quoting. Escape once for Exec, then for
    # the desktop file's string-value layer. A literal percent is a doubled one.
    value = str(value).replace('%', '%%')
    quoted = '"' + ''.join('\\' + c if c in '\\"`$' else c for c in value) + '"'
    return desktop_value(quoted)


def install(root, python, data_home):
    root = Path(root).resolve()
    python = Path(python).expanduser().absolute()
    data_home = Path(data_home)
    if not data_home.is_absolute():
        raise ValueError('XDG_DATA_HOME must be an absolute path')
    script = root / 'desk_gui.py'
    icon = root / 'assets' / 'desk-controller.png'
    for path in (python, script, icon):
        if not path.is_file():
            raise FileNotFoundError(path)
    if not os.access(python, os.X_OK):
        raise ValueError('Python interpreter is not executable')
    entry = '\n'.join([
        '[Desktop Entry]', 'Version=1.0', 'Type=Application',
        'Name=Desk Controller', 'Comment=USB remote for a height-adjustable desk',
        f'Exec={exec_argument(python)} {exec_argument(script)}',
        f'TryExec={desktop_value(python)}', f'Icon={desktop_value(icon)}',
        'Terminal=false', 'Categories=Utility;',
        'StartupWMClass=Desk Controller', 'StartupNotify=true', '',
    ])
    destination = data_home / 'applications' / (DESKTOP_ID + '.desktop')
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(entry, encoding='utf-8')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python', type=Path, default=Path(sys.executable),
                        help='GUI Python interpreter (default: the one running this installer)')
    args = parser.parse_args()
    data_home = os.environ.get('XDG_DATA_HOME') or str(Path.home() / '.local/share')
    try:
        destination = install(Path(__file__).resolve().parents[1], args.python, data_home)
    except (OSError, ValueError) as error:
        parser.exit(1, f'Cannot install launcher: {error}\n')
    print(f'Installed {destination}')
    print('Close the old window, launch Desk Controller from Applications, then pin it to the taskbar.')
    print('If this checkout moves, run this installer again. No administrator access required.')


if __name__ == '__main__':
    main()
