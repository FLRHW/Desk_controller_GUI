# Desk Controller GUI

Linux Qt Home remote for Desk Controller. Raise/Lower remain on the right; release
or loss of focus stops manual movement. Automatic presets continue while inactive
or minimised. Firmware owns motion, safety, calibration and settings.

Run `/usr/bin/python3 desk_gui.py --demo` for simulation or
`/usr/bin/python3 desk_gui.py --port /dev/ttyACM0` for hardware. Requires PyQt5 or
PySide6; Linux USB serial backend uses only the Python standard library.

Use firmware **driver** from [Desk_controller_source](https://github.com/FLRHW/Desk_controller_source).
The USB foreground timing fix is required for remote-movement retesting.
Enumeration/read-only telemetry are hardware-validated; remote motion and the fix
still need bench validation. See docs/PROJECT_HANDOVER.md and docs/SESSION_STATE.md.

Offline checks: `python3 -m unittest discover -s tests -v` (no Qt/device required).
