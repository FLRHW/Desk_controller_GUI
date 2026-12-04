# Desk Controller GUI handover

## Screensaver follow-up — 2026-12-04

USB identity checked on request: firmware already advertises manufacturer
FLRHW / product Desk Controller (USB_Device/App/usbd_desc.c). No VID/PID or serial
change is made. Reconnect after flashing to refresh host descriptors; a generic
STM32 database label is not proof that the USB product string is wrong.

User reports GUI Raise, Lower and M presets work after firmware's foreground
repaint fix. This confirms those basic remote controls, not every focus/unplug/
fault/timed-mode safety check. A new issue disabled all movement controls after
the physical screensaver activated: STATUS Home-available was false and the saver
only accepted physical touch to wake. The GUI was correctly following availability.

Firmware driver source `e9057a15849e2a8d623f946015695bceb4751ff4` makes an open CDC/DTR connection
wake and keep the display awake; closing GUI/DTR restarts the ordinary saver
countdown. Settings/calibration and other modal pages still block remote motion.
DTR does not grant ownership or renew the300ms motion watchdog. Cooperative Home/
saver redraws poll USB between8-row bands, avoiding a long wake-up STATUS timeout.
GUI runtime remains30338ff; no protocol/deadline/spacing change or new dependency.

GUI test source73d96598a1af9051f9eefbceec943786f9ccaf48:5/5 offline tests pass.
Added actual extracted render-method test: unavailable Home disables controls;
restored Home enables them. Firmware62 suites pass after adapting a legacy Reset
redraw observer to banded clears; ARM14 FLASH62532/63488B, RAM25000/32768B. Wake
STATUS max8ms is synthetic, not a board measurement. This new fix needs hardware
validation; Qt event delivery/rendering was not executed by the agent.

Next: pull firmware driver in SW_repo, Clean/Build/flash. Open GUI while saver is
active; verify automatic wake and restored buttons, connected-idle keep-awake,
then saver after closing GUI. Verify physical wake and modal rejection remain.
Pull GUI main for tests/docs; running GUI code is unchanged. Older entries below
are dated history; use this section as current implementation/test status.


Firmware: FLRHW/Desk_controller_source, driver. GUI: FLRHW/Desk_controller_GUI,
main. Hardware: FLRHW/Desk_controller, read-only. Both software projects are now
developed in the same conversation, with repository documents as durable records.
User checkout: /mnt/Data/01_Engineering/01_Projects/16_Desk_controller/GUI.
Firmware checkout is the sibling SW_repo directory.

## Scope and ownership

Home functionality only: live height/mode/uncertainty, presets, state, current,
limits, faults, held Reset, STOP and Raise/Lower on the right-hand side. Settings
and calibration stay on the board; no GUI parity for those is currently required.
Board owns every motion calculation, profile, current/switch/encoder protection,
reference, fault and NVM commit. DT v1 semantic commands, never PC-side control.
Codec is vendored unchanged from firmware blob cdba76eb897daa4b56426f3f6e32ea5c94cd175e.

Linux standard-library serial Transport, one outstanding request,75ms deadline,
95ms worker cycle and10ms post-reply guard. Qt uses PyQt5 or PySide6. No startup
movement. ACQUIRE then one JOG/PRESET; ordered keepalives renew the firmware300ms
lease. On release/focus loss/minimise, stop held jog/reset. Presets deliberately
continue on focus loss/minimise, with keepalives. STOP, shutdown, physical touch,
communication loss or firmware protection can stop them. No automatic movement
retry/resume. Idle STATUS alone may recover by closing/reopening/verification;
errors during acquisition or motion disconnect and attempt STOP, then close DTR.

## USB timing finding

Prior firmware acknowledged ACQUIRE, then blocked foreground processing with a
full Home redraw (>131ms background pixel transfer). A JOG10ms later can reach the
IRQ mailbox but miss75ms without moving. Reproduced in a host HMI timing test;
firmware source d3d917986be46eecf4d256418b36599ea2bb9fa7 replaces the ownership
redraw with small patches/polling and retires completed replies at poll entry.
Actual ST CDC class tests confirm the existing two-stage data/ZLP completion is
correct. Never clear TX busy at the first completion. See firmware
[USB_TIMING_INVESTIGATION.md](https://github.com/FLRHW/Desk_controller_source/blob/driver/docs/USB_TIMING_INVESTIGATION.md).

GUI timings/runtime are unchanged by this investigation; adding delay or retries
would mask the scheduling defect. Flash dirty-height preparation still precedes
drive and can exceed75ms on exceptional paths. Idle recovery remains useful;
there is no blanket acknowledgement-time guarantee. Firmware protections and
300ms watchdog are unchanged. New timing fix needs hardware confirmation.

## Offline tests

python3 -m unittest discover -s tests -v

Four tests pass at test source120b14fd0a2df3bd6f5a4cfb66898186a60d8f9d: actual
Linux Transport over PTY (DTR ioctls only substituted), noisy/fragmented replies,
10ms guard,75ms timeout/no resend; Controller session/start/renew/STOP; actual
extracted Qt action/focus/hide methods for queued and active jog/reset/presets.
They do not exercise USB hardware, Qt rendering or Qt event delivery. Qt is not
installed in the agent environment. Keep that distinction in future handovers.
