"""User launcher install/quoting tests; never imports Qt or opens USB."""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('install_desktop', Path(__file__).resolve().parents[1] / 'scripts/install_desktop.py')
launcher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(launcher)


@unittest.skipUnless(os.name != 'nt', 'Linux desktop integration')
class DesktopTests(unittest.TestCase):
    def test_user_install_and_relocation(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            data = base / 'user-data'
            for name in ('first checkout', 'moved checkout'):
                root = base / name
                (root / 'assets').mkdir(parents=True)
                (root / 'desk_gui.py').write_text('raise SystemExit(0)\n')
                (root / 'assets/desk-controller.png').write_bytes(b'icon')
                destination = launcher.install(root, sys.executable, data)
                self.assertEqual(destination, data / 'applications/desk-controller.desktop')
                text = destination.read_text()
                self.assertIn(f'Icon={root}/assets/desk-controller.png', text)
                self.assertIn('StartupWMClass=Desk Controller\n', text)
                self.assertNotIn('--demo', text)
                self.assertIn(launcher.exec_argument(root / 'desk_gui.py'), text)
                if shutil.which('desktop-file-validate'):
                    subprocess.run(['desktop-file-validate', str(destination)], check=True)
            self.assertEqual(len(list(data.rglob('*.desktop'))), 1)

    @unittest.skipUnless(shutil.which('gio'), 'GIO launcher unavailable')
    def test_real_desktop_exec_parser_with_special_path(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / 'desk % " $ ` \\ space'
            (root / 'assets').mkdir(parents=True)
            output = base / 'argv.json'
            (root / 'desk_gui.py').write_text(
                'import json,sys\nfrom pathlib import Path\n'
                f'Path({str(output)!r}).write_text(json.dumps(sys.argv))\n')
            (root / 'assets/desk-controller.png').write_bytes(b'icon')
            destination = launcher.install(root, sys.executable, base / 'user-data')
            subprocess.run(['gio', 'launch', str(destination)], check=True,
                           env={**os.environ, 'GIO_USE_VFS': 'local'}, capture_output=True)
            # GIO launches asynchronously. Wait at most a second for the dummy
            # no-USB child to record argv; this is not a motor command retry.
            import time
            deadline = time.monotonic() + 1
            while not output.exists() and time.monotonic() < deadline:
                time.sleep(.01)
            self.assertEqual(json.loads(output.read_text()), [str(root / 'desk_gui.py')])

    def test_invalid_inputs_do_not_create_launcher(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / 'data'
            with self.assertRaises(FileNotFoundError):
                launcher.install(directory, sys.executable, data)
            self.assertFalse(data.exists())
            with self.assertRaises(ValueError):
                launcher.install(directory, sys.executable, Path('relative-data'))


if __name__ == '__main__':
    unittest.main()
