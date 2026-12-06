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
retried automatically. Preset-arrival sound (once) and prohibited-action sound\nat minimum height are hardware-confirmed.

After USB loss, the GUI clears stale controls and keeps trying to reconnect. It
rediscovers the controller (or retries the explicit `--port`) and verifies STATUS
before restoring the display. An interrupted move never resumes automatically;
press a movement button again after reconnection. Keep the GUI open while
unplugging/reconnecting; restarting it should no longer be necessary. This new
reconnect behavior is hardware-confirmed: status and controls recover without\nrestarting the GUI, and motion stays stopped until a fresh command.

The application uses the selected white-on-black desk icon. Editable SVG and PNG
assets are included under `assets/`; restarting after an update loads the icon.

## Application menu and taskbar

Close the GUI. From this checkout, install the user launcher:

```sh
/usr/bin/python3 scripts/install_desktop.py
```

Open **Desk Controller** from KDE's Applications menu. Remove any old generic
pinned shortcut, then right-click the new running desk icon and choose
**Pin to Task Manager**. The launcher and Qt desktop identity match so KDE can
associate the application with its icon. No sudo or new dependency is required.
If the menu entry has not appeared, run `kbuildsycoca6 --noincremental`.

The default launcher is `~/.local/share/applications/desk-controller.desktop`
(or under your `XDG_DATA_HOME`). It points to this checkout and the Python used
to run the installer. Run it again after moving the checkout; use
`--python /path/to/python` to select another existing Qt-enabled interpreter.

Timed-mode estimates are marked **under development** for the first release.
With watchdog-enabled firmware, a watchdog restart requires acknowledgement on
the board before GUI movement becomes available. See the firmware release
validation guide for the pending hardware checks.
