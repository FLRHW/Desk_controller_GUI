# Session state — 2026-12-04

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


Branch main. GUI runtime30338ff6226874c66da821ec34cbe951e8e8514c is unchanged.
Latest test source120b14fd0a2df3bd6f5a4cfb66898186a60d8f9d; following documentation
commit records the investigation. Firmware driver implementation to flash:
d3d917986be46eecf4d256418b36599ea2bb9fa7. See git log -1 for delivery tip.

User hardware evidence: demo launches/buttons appear to work on Kubuntu. Initial
STATUS failure was outdated firmware. Enumeration/permissions/detection now work.
20 STATUS requests0.55–2.91ms, mean2.09ms;600 STATUS at95ms all passed through the
actual backend. Live height, presets, state/current follow physical-touchscreen
operation. Occasional idle STATUS timeouts recover. GUI Raise/Lower timed out
on JOG after apparently successful ACQUIRE (example sequence327); no movement.
Remote jog/preset/focus safety is not yet hardware-validated.

Firmware investigation reproduced the same timeout/no-drive symptom with LCD wire
time and10ms follow-up requests: full Home ownership repaint starves foreground
USB >131ms after ACQUIRE ACK. Fix keeps Home and uses small patches/polling;
completed reply retirement now precedes mailbox processing. CDC data/ZLP sequence
is correct and covered by actual ST class tests. Real persistence callback retains
pre-drive dirty marker. Injected programming/erase scenarios give14/54ms JOG ACK;
these are host simulations, not board latency measurements or guarantees. Slow
flash can still exceed75ms; cancellation/expiry tests prevent late starts.

Firmware61/61 suites and ARM14 build pass, FLASH62464/63488B, RAM25000/32768B.
GUI4/4 tests pass: PTY actual serial backend/deadline/no retries, sequencing, and
actual extracted focus/hide handlers. Qt rendering/event-loop and USB hardware
were not executed by the agent. No GUI runtime/timing/protection changes were
needed.75ms timeout,95ms cycle,10ms guard and firmware300ms watchdog retained.

Next: pull firmware driver in SW_repo, Clean/Build/flash; pull GUI main here.
Repeat sustained STATUS and controlled jog/release/focus-loss, presets while
minimised, STOP/local-touch/unplug/watchdog and fault/reset. Repeat starts across
height-journal rollover, verify stopped-height persistence. Record exact commits,
request/sequence and latency if a timeout remains. No motion retries. Settings/
calibration GUI is outside current scope; Home only, Raise/Lower remain right.
