# Session state — 2026-12-04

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
