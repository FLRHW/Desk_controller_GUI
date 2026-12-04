# Desk Controller GUI

Linux Qt Home remote for Desk Controller. Raise/Lower remain on the right; release
or loss of focus stops manual movement. Automatic presets continue while inactive
or minimised. Firmware owns motion, safety, calibration and settings.

Run `/usr/bin/python3 desk_gui.py --demo` for simulation or
`/usr/bin/python3 desk_gui.py --port /dev/ttyACM0` for hardware. Requires PyQt5 or
PySide6; Linux USB serial backend uses only the Python standard library.

Use firmware **driver** from [Desk_controller_source](https://github.com/FLRHW/Desk_controller_source).
The USB foreground timing fix is required for remote-movement retesting.
Enumeration/read-only telemetry and basic GUI Raise/Lower/presets are hardware-
validated; the screensaver wake fix still needs bench validation. See docs/PROJECT_HANDOVER.md and docs/SESSION_STATE.md.

Offline checks: `python3 -m unittest discover -s tests -v` (no Qt/device required).

With the current firmware, opening the GUI wakes the board display and keeps it
awake while connected. Closing the GUI restores its configured screensaver timer.
Settings/calibration on the board still block remote movement. This wake fix is
awaiting hardware confirmation; basic GUI Raise/Lower and presets are confirmed.

The GUI lets the board finish target-reached and prohibited-action sounds before
its automatic session cleanup. STOP still cancels immediately; motion is never
retried automatically. This notification fix awaits hardware confirmation.

The application uses the selected white-on-black desk icon. Editable SVG and PNG
assets are included under `assets/`; restarting after an update loads the icon.
