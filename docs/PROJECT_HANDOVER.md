# Desk Controller GUI handover

## Windows launch confirmation and README review — 2026-12-17

The user reports the existing portable executable now works on a company-managed
Windows 11 PC after moving the complete extracted application directory from the
Desktop to the user's development directory. The original execution-denied
message was path-dependent; the exact cause was not established. This confirms
launch on the user's PC, not the full physical-controller operation or safety test
matrix. Do not assume a company application-control exception or encourage
bypassing IT policy.

Reorganised the root README on `windows-portable` for maintainer review: separate
Linux release-source/setup/launcher instructions, Windows portable ZIP/setup,
Windows source/development and package rebuild instructions, OS-specific demo/port
selection and testing, with common hardware, operation and safety sections. No
code, firmware, binary, build workflow or main branch changes. README review
pending; physical controller validation on Windows remains pending.



## Portable Windows branch — 2026-12-17

Branch `windows-portable` based on main `5a0f710f55bd06874dbcbaaf6056e553310a26e5`,
GUI v1.0.0, no firmware changes. Windows x64 target; Linux source behavior remains
unchanged. Added a pySerial Windows COM transport with VID/PID 0483:5740 matching
firmware v1.0.0 descriptors, explicit --port COMx option, unique-device selection,
DTR assert/clear, nonblocking read, 75ms end-to-end reply deadline, 10ms guard.
Firmware 300ms lease, 95ms worker cadence, DT v1 codec, all Controller/Worker
motion policy, input gating, no movement replay/resume remain unchanged.
Windows discovery does not reliably expose product name; requires exactly one
matching USB CDC device and a valid DT STATUS, otherwise user selects COM port.
Linux retains standard-library transport and no pySerial requirement.

Portable ZIP (one-folder PyInstaller, PySide6 Essentials, pySerial) targets
normal Intel/AMD Windows 11 PCs, no installation or admin privileges for GUI.
Separate bundled libraries and no runtime downloads. Unsigned binaries, USB
driver availability, company restrictions remain possible blockers.
The `Windows portable GUI` workflow builds on Windows x64, runs tests, extracts
ZIP and verifies the real bundled GUI launches in DEMO mode with icon, live
synthetic height, controls and clean exit; then commits ZIP and SHA-256 to this
branch, using no Actions artifact storage. See portable/README.md. Exact source
SHA/dependency versions are included inside archive. Linux local tests: 22/22
passed (16 existing and six new fake-COM tests). Windows Actions run [50067508823](https://github.com/FLRHW/Desk_controller_GUI/actions/runs/50067508823)
completed successfully: 18 tests passed and four Linux-only tests skipped.
Packaged GUI extracted to a different folder with spaces; actual demo launch,
icon, simulated live status/controls and clean shutdown passed. Source commit
`5c6671361bf38bb798e3f5fc1537e86b8d175873`; package commit
`167acdb3209197bda3dc85bc4d9be42601afe40c`.
Archive: portable/Desk_Controller_Windows_x64.zip (39,290,075 bytes).
SHA-256: 3cf39b3c7b7964c6414ae8a6604a1221150cd0fbfa0ba275dcac1969f87da5fb.
Windows hardware validation pending; verify live
stationary status, held jog/release/focus loss, presets and STOP, unplug/reconnect
without replay, GUI shutdown and screensaver. Main, release, firmware unchanged.

## Public GUI release preparation — 2026-12-08

Maintainer approved the public README and v1.0.0 release notes. Both real hardware
screenshots (stationary and raising) are included under assets/ and referenced in
the README. No executable source changes since the 16/16 regression candidate
174292e88a8904587cb63e75abed57c25587bc98. First-release validation complete;
release publication uses the approved RELEASE_NOTES.md and the final main commit.
Timed positioning remains under development.


## Final v1.0.0 integration hardware validation — 2026-12-08

Following the successful 16/16 GUI regression run (candidate
`174292e88a8904587cb63e75abed57c25587bc98`), user confirms all four requested
hardware checks PASS with released firmware v1.0.0:

- Live telemetry, manual Raise/Lower, preset movement and GUI STOP.
- USB disconnection during preset movement stops travel; reconnect restores
  communication without automatic movement resumption.
- Physical Motor Test inhibits GUI movement; returning to Home restores controls.
- Host suspend during preset movement stops travel; wake restores communication
  without automatic movement resumption.

Earlier user confirmations of KDE launcher/taskbar and normal screensaver
restoration after GUI close remain PASS. These are user-reported functional
observations; exact stop/expiry latency and exact running GUI SHA were not
separately supplied. No full fault matrix or separate watchdog-recovery acquisition
test is claimed. Timed positioning remains under development. No runtime source
changes or new tests required by recording these results. Final recommended
integration checklist is complete; remaining tasks are public README/release
notes review, version tag and publication when authorized.


## First-release regression and desktop hardware confirmations — 2026-12-08

Exact GUI main candidate `174292e88a8904587cb63e75abed57c25587bc98` was tested in GitHub Actions on Ubuntu 26.04.1 LTS / Python 3.14.4. All 16 unittest cases passed in 4.829 s, no skips: 3 desktop, 5 reconnect, 3 focus/render, 5 serial/controller. [Successful run](https://github.com/FLRHW/Desk_controller_GUI/actions/runs/48084617256). Isolated branch release-regression-v1.0.0 contains only the test workflow; first run failed before tests due to shallow checkout, corrected run explicitly checked out the candidate. No executable source change or release tag.

User confirms KDE launcher/taskbar functionality and normal screensaver restoration after GUI close; mark these specific U10/U7 observations passed. This supersedes older pending statements. Exact timings and complete fault-injection matrix not measured. Firmware v1.0.0 is published; the earlier pending firmware release statements below are historical. Remaining recommended release check: short end-to-end smoke with the released firmware (live status, manual/preset/stop, USB loss/no automatic resume, menu/diagnostic gating if not already verified). Suspend and watchdog recovery acquisition remain separate unverified edge cases; timed positioning remains under development. Public README/release notes still require review before GUI v1.0.0 publication. No physical bench testing by the agent.








## Approved Motor Test layout — 2026-12-07

Firmware driver delivery9d9742287e0d910ae8c464567d1d076ce2926d06; implementation
8950254a27c6f4a85474ddfe2400be6d19bd1845. User approved the mockup and requested
HEIGHT LIMITS OFF beside MOTOR TEST in Values colour. It is now at125,2 (17chars,
ends at312). A/B/ENC Text labels occupy the right of Count/Current/Height rows;
bits and IDLE/POS/NEG readings use Values. No X4 or colons. All left values,
including PWM OFF0% and other normal status, start at x110. Long numeric cells
show OVERFLOW before overlapping the right column. The update loop caches each
cell and erases only its tail; title/right labels cannot be cleared by updates.
Actual fault indications remain red. Lower-left/Raise-right and Back are unchanged.

69/69 firmware suites and actual ARM build pass. New real-HMI suite checks exact
coordinates, distinct theme roles in both themes, A/B bit changes, encoder states,
redraw isolation, screen fit and controls; existing slow-LCD/USB/stop/fault suites
pass. FLASH63296/63488B (192free), RAM25016/32768B. The row update refactor saves188
flash bytes versus the prior fix with4bytes free. Source fingerprints and candidate
checksums are updated. Layout and diagnostic software-height fixes remain
hardware-pending; prior jog faults/encoder-bypass hardware passes are retained.

No motor policy, protection, persistence layout, protocol or GUI runtime change.
GUI prior16-test result is carried forward, not rerun for this firmware UI update.
Next user check: pull/clean/build/flash; verify live layout/colours and prior
Motor Test boundary/exit checks, then restore correct wiring/directions/reference.
README review and maintainer-built release HEX remain pending; no main firmware
merge, version tag or published release.


## Motor Test software-height and indicator fix — 2026-12-07

Firmware driver delivery76d1949f11ab04209be6583ee9289ade6f0a5ac4, implementation
d12755cb481c4bef40a0f8351431e42d69300524, fixes Motor Test software-height
interference after reversed encoder feedback crosses Min/Max. It bypasses local
UI soft-bound preflight, diagnostic controller bounds/approach and soft-bound
taper caps. Physical switches/current/clipping/reference-health/leases/emergency
remain active; normal Home/USB motion retains soft limits and encoder guards.
Back stops drive and removes the diagnostic exemption.

User confirms prior diagnostic direction/progress bypass works, but discovered
the height deadlock and a partly erased orange EN at the top. The supplied photo
confirms the top warning overlaps A/B/X4. Indicator is now ENC/HEIGHT OFF in the
free footer beside Back, using configured Highlights; count/current/height remain
Values, labels Text. User's chosen palette is yellow Values, white Text and
red/orange Highlights; do not hardcode those colours.

68 firmware host suites and actual ARM build PASS: FLASH63484/63488B,4free;
RAM25016/32768B. Real HMI reproduces the reported Min-bound Raise/Lower case;
controller tests cover both software bounds and restored normal mode; timer backend
verifies50ms release is not truncated by diagnostic overtravel. New height/label
fixes are NOT hardware-validated. Pull/clean/build/flash and retest both controls
outside configured bounds, label readability, physical switches and exit guards;
restore correct wiring/directions/height afterwards.

GUI code/protocol unchanged; prior16-test result carried forward, not rerun.
No main firmware merge, tag or release. Any intended release HEX must be rebuilt
from current source; another compiler may overflow the4-byte flash margin.

## Jog fault hardware confirmation — 2026-12-07

Following the e6e42174 implementation (delivery bef5fcb), user confirms that both
WRONG DIRECTION and NO PROGRESS now take effect on manual jogs. Record both jog
fault detections as user hardware PASS. This report does not specify separate
Home/USB input cases, both directions, measured trip timing, a complete reset
sequence or Motor Test exemption/exit checks; do not infer that whole matrix.

Next bench action: verify Motor Test permits inspecting wrong-sign/missing-count
feedback, and Back restores the Home jog guards. Restore correct wiring, direction
settings and actual height reference afterwards. Motor Test exemption/exit remains
host-tested and hardware-pending. Prior preset wrong-sign/missing-channel hardware
passes remain valid. No new firmware, build or regression rerun is required for
this documentation update; runtime remains e6e42174 with68 passing host suites and
the recorded ARM build (FLASH63392/63488B,96free; RAM25016/32768B). README review,
maintainer-built HEX and release publication remain separate pending work.
This result supersedes the earlier blanket statement that jog faults were
hardware-pending; older dated sections remain delivery history.

## Firmware jog encoder guards and release-document review — 2026-12-07

Firmware driver delivery ca8c150871573c448beebee054912f7a6b3d0c65, implementation
e6e42174eaf8e4b5351c6f722421ef705b83202c, now applies wrong-direction and1-second
no-progress-after-ramp guards to encoder-mode Home/USB jogs as well as presets.
Motor Test shows ENC CHECK OFF and bypasses only manual direction/progress
inference; Back stops and clears that nonpersistent exemption. Current, clipping,
switch/reference health, leases and emergency protection remain. Same USB fault
status and local fault/reset UI are reused, no protocol/GUI runtime change.

User hardware reports on the preceding firmware: presets stop WRONG DIRECTION
with reversed encoder/motor configuration; disconnecting either ENCA or ENCB
before/during a preset stops with NO PROGRESS. Manual jogs previously did not
fault on missing counts. New jog guards are implemented/68-suite host-tested
and ARM-built, not yet hardware-validated. Do not claim that prior preset passes
validate the new manual implementation. Firmware FLASH63392/63488B (96free),
RAM25016/32768B. New reference epoch/count baselines are per actual start, not
per keepalive renewal. Reset does not restart movement; correct wiring/directions
and actual height must be restored after deliberate faults.

Firmware public docs now read as released-main previews, including a clearer
architecture guide with PWM/current-envelope illustrations. Test/source/release
bookkeeping stays in engineering documents. Maintainer will supply its own HEX
under firmware/ after clean build. Draft firmware PR1 remains unmerged; no tag
or release published. GUI main code/tests are unchanged; prior16-test result is
carried forward, not rerun for this firmware-only update.

## Direction-mismatch hardware tests — 2026-12-07

User deliberately reversed the encoder direction setting: manual Raise physically
raised the desk while the displayed height decreased. Starting a preset then
stopped movement with WRONG DIRECTION and a fault-reset button. User reports
similar behaviour after deliberately choosing the wrong motor direction setting.
Record preset mismatch detection for both configuration errors as user hardware
PASS. Trip latency/distance and subsequent reset/no-restart recovery were not
measured or separately confirmed in this report. Restore correct directions and
the actual height reference before normal operation.

This exposes the existing scope boundary: automatic encoder-based target travel
checks wrong-way displacement; manual jogs do not use that same mismatch guard
and can continue with an inconsistent direction/height indication. User expects
a warning for a manual mismatch, which could indicate configuration or hardware
trouble. Added to the firmware backlog; warn-only versus stop-and-latch policy,
threshold and commissioning/calibration applicability need a separate decision.
No new manual warning/protection or firmware change is implemented here.

Missing-pulse/encoder-disconnection hardware injection remains deferred. Do not
treat wrong-direction passes as validation of encoder-loss detection, every
manual protection path or the entire fault matrix. This documentation-only update
retains runtime88d8eb76, the66-suite/ARM build evidence and unchanged GUI runtime.
No tests/build rerun, merge, tag or release publication for these observations.
This dated result supersedes earlier statements that wrong-direction hardware
testing was deferred; older dated sections remain delivery history.

## Latest bench results — 2026-12-06

User reports the following on the current delivered firmware (implementation
`88d8eb76`) and GUI; no new executable was produced for this documentation update.

| Check | Hardware observation |
| --- | --- |
| Maximum run time | Reducing the configured maximum causes a run-time fault. Fault occurrence is confirmed; this report does not measure the proportional budget or repeat its reset/restart checks. |
| Interrupted power | Reconnecting power does not resume movement; CHECK HEIGHT appears. The warning is expected after an interrupted move because position may be stale. Exact mode-specific reference/consent recovery was not separately reported. |
| Screensaver colour | Screensaver uses the intended Values colour. |
| GUI and screensaver | GUI interrupts/wakes the active screensaver. Closing the GUI and measuring the subsequent saver timeout was not separately reported. |

Previously reported current-envelope and taper checks remain hardware-passed.
Encoder-loss/wrong-direction hardware tests remain explicitly deferred before
the first release; their protections stay enabled. Timed mode remains under
development. These results do not establish a complete fault matrix.
Sound/PSU observations below are specific bench history, not release limitations.

Next work is release preparation: identify exact firmware/GUI revisions, retain
build/test and memory records, document known limitations and provide programming/
installation instructions. No version tag or published release is created here.
Source and protections are unchanged. Existing66-suite firmware/ARM and16-test
GUI results are carried forward; no tests/build were rerun for these notes.

## Sound duty / PSU shutdown bench findings — 2026-12-06

Following ab2ea49 (implementation88d8eb76), user tested50% sound duty with the
Lower-at-minimum Invalid melody. First interruption required a physical Home
fault reset. A retry interrupted the sound and left Raise/Lower apparently
inoperative without a Home fault/reset indication. Diagnostics showed:
"No motor fault", retained "Last: SND INVALID N2", elapsed9ms,
"I/LIM: ADC CLIP /4.00 A". This is a retained snapshot, not proof of a currently
latched motor fault or a numeric current measurement during clipping.

User then identified a PSU shutdown and confirms resetting the PSU restores
functionality. No firmware fault-reset/display defect is established by this
incident: loss of motor supply explains no movement while MCU/UI stay alive.
The cause of the supply protection (inrush, shutdown transient, regeneration,
other) was not measured; do not assign one without evidence. The prior ordinary
overcurrent taper mitigation does not establish all audio/PSU combinations work.

Hardware results:20% previously reported working with reboot persistence;
30% subsequently completed five repetitions;50% caused a PSU shutdown in the
reported trial. The user subsequently reports that40% can also trip the PSU. Record30% as a five-repetition bench PASS for the user's tested
setup/melody, not universal/load/PSU validation or proof that all duties below50
will succeed. Other melodies/conditions were not specified for those repetitions.
These PSU trips are specific to the user's motor/driver/supply combination.
Per user decision, retain them as engineering bench history, not a general
firmware defect, release limitation or release blocker. The configurable1..50%
range and default4% remain unchanged. No additional immediate test requested.

No source/protection/limit/default/NVM/GUI change is made here. Keep ADC clipping
and sound current protection enabled; do not bypass them or add movement retries.
If this compatibility issue is pursued later, capture supply/waveform/current
and termination timing before proposing an audio taper, parameter limit or
supply-fault UI. No such feature is implemented/approved by recording this report.
Firmware runtime88d8eb76,66-suite/ARM build and GUI runtime/test evidence unchanged;
this is a docs-only hardware observation update, with no rebuild/test rerun.

## UI / Sounds submenu and50% duty — 2026-12-06

Firmware implementation `88d8eb763006fa97a0fd675f3b7965b5f457e15f` on driver; a following documentation
commit records delivery. GUI runtime unchanged; no GUI update is needed.

Hardware report following the previous ee9e260 delivery: user confirms sounds
work at20%, duty persists after reboot, and the sound-current maximum is8A.
Record audibility at20%, saved-duty persistence and8-A setting availability as
user hardware PASS. This is not a measured8-A trip-threshold validation or a
confirmation of the screensaver Values colour; do not infer those results.

Implemented now: UI -> SOUNDS opens one four-position tile page:
ON/OFF top-left, MAX CURRENT top-right, DUTY bottom-left; bottom-right unused.
ON/OFF toggles the existing draft mute flag. Max current retains0.1..8.0 A
in0.1-A steps; Duty is now1..50% in1% steps. Both retain existing numeric
editors and global draft Back/Cancel/Save behavior. Current Envelope now has
only Lower/ Raise envelopes, with former sound tile locations non-actionable.
Existing saved duty/current are not reset: a saved20%/8-A configuration remains
20%/8A. Defaults remain4%/3A. Settings version22/layout/record size, calibration,
height, timed profile and USB FIELD IDs remain unchanged. FIELD24 is still duty
in percent, now accepting/readable up to50. No settings writes added over USB.

Bipolar waveform, frequencies/durations,30-ms note gaps, once-only notifications,
ADC acquisition-start classification, current/clip/limit/latched-fault gates,
TIM2 ownership, IWDG and command leases are unchanged. The dead fault melody
remains removed; old wire event1 remains reserved.

Validation:66/66 firmware host suites pass. Extended real-HMI tests exercise
submenu navigation, mute/save/cancel and removed/unused tile hits; parser/NVM
checks cover1..50, rejection of0/51/extra digits, exact old v22 saved20%/8A
preservation and50% save/reload. Scheduler tests play all three motifs at1/4/20/50;
actual PWM2 backend tests include50% cycle completion/restore/safety aborts;
current/clipping shutdown tests also run with maximum duty50. No physical board
or Qt GUI was exercised by the agent. GUI code is unchanged; prior16-test result
is carried forward, not claimed as a new run.

Actual Arm GNU14.3.1 -Os/single-partition LTO: FLASH62932/63488B,556B free;
RAM25008/32768B,7760B free (text62428,data504,bss24504). Delta:+24FLASH/no RAM
versus previous delivery. ARM_BUILD_REPORT.json fingerprints match built sources.
GCC13/CI not run. New menu and duty above20% are hardware-pending.

Next: pull driver, Refresh/Clean/Build/flash. Check UI -> Sounds contains the three
options, old motion-envelope sound tiles are absent, saved duty/current survive,
ON/OFF/Save/Cancel work and edited duty survives reboot. Start at the already
working20% before incrementally trying higher duty if desired. No recalibration
or GUI update is required by this change.

## Screensaver Values / shared sound settings delivery — 2026-12-06

Firmware implementation: `e4347a01e07ed3848a70790cacfcae3ce7258ae8` on driver. The following
documentation commit records this delivery; use git log -1 for the delivery tip.
Implemented/offline-tested/actual ARM-linked; new settings and colour behavior
await user hardware validation. Earlier GUI/IWDG bench passes are retained below.

- All four screensavers now use value_colour_index rather than colour_index
  (Boxes). Black still falls back to white on the black saver background. Dimmed
  tails, themes, timing, wake contact consumption and USB wake policy are unchanged.
- Motion control -> Current envelope is four tiles: Lower envelope, Raise envelope,
  Sound limit, Sound duty. Sound limit is0.1..8.0 A in0.1-A steps, independent of
  motion envelopes. Existing saved limits and the3.0-A default are preserved.
- Sound duty is one shared1..20% setting, in1% steps, default4%, as selected by
  the user. It applies to Invalid, Saved and Target, including their every note.
  UI -> Sounds remains the persistent ON/OFF toggle. Save/Cancel and input limits
  use the existing numeric editor. Duty/current changes do not invalidate timed
  calibration. Upgrade default4% makes Saved/Target quieter than their old10%.
- Fault melody frequencies/durations and the dead request are removed: trip()
  latched the fault before Notify, and every latched fault prohibits excitation.
  Fault handling, current/clip/physical-switch/encoder/ownership gates stay intact.
  USB event IDs stay Invalid0, Saved2, Target3; former Fault1 is reserved/rejected.
  Bipolar PWM2 generation and complete-cycle note termination are unchanged.
- Settings v22 reuses reserved byte43 for sound_duty_pct. v1..21 migrate to4%;
  v21 sound limit and all existing calibration/settings/reference data are kept.
  DeviceSettings104B, records168B, CRC offset152, commit160 and11 slots unchanged.
  Single-page rollover limitation is unchanged. Older firmware cannot read v22
  records reliably; preserve the current checkout when upgrading.
- DT v1 retains every previous FIELD/opcode/reply ID and timing. Appends read-only
  FIELD24 for shared duty (percent), making25 numeric fields; no GUI/protocol write
  command added. Existing Home GUI remains compatible without updating its code.

Validation:66/66 firmware host suites pass;16/16 GUI unit tests pass. New sound
settings suite independently constructs v20/v21 records and verifies whole-record
migration, calibration/height/timed preservation, invalid v22 fallback and ranges.
Extended tests cover real menu save/cancel, all three motifs at1/4/20%,8-A audio
cutoff and clipping, unchanged safety/ownership/ADC tags, reserved event rejection,
USB FIELD24, PWM2 boundaries/duty at1/4/10/20%, and Values/black fallback across
all savers/both themes. These are host tests, not new electrical hardware results.

Actual Arm GNU14.3.1 -Os/single-partition LTO build: FLASH62908/63488B,
580B free; RAM25008/32768B,7760B free. text62404,data504,bss24504.
Delta from prior62848/25008:+60FLASH, no RAM increase. Source fingerprints in
ARM_BUILD_REPORT.json match built C/assembly bytes. GCC13 not rebuilt. No CI or
board programming by the agent. No new dependency or GUI runtime change.

Hardware status updates: user explicitly reports the current envelope tested
and validated and taper timings fine; record those as user hardware PASS without
inventing electrical captures. Encoder-loss/wrong-direction hardware testing is
user-deferred before first release; protections and offline tests remain enabled.
New sound duty choices (especially above the accepted baseline) and screensaver
mapping are not claimed hardware-tested. Prior validated waveform findings remain
historical engineering evidence in SOUND_INTEGRATION.md.

Next user steps: pull firmware driver, Refresh/Clean/Build/flash in CubeIDE;
leave old build/debug stash unapplied. Check calibration/height/settings retained,
Sound limit up to8A, Sound duty default4 and editable/persistent1..20%, existing
Sounds toggle, then play Invalid/Saved/Target and verify saver follows Values.
Start with4%; changing the selectable ceiling does not automatically raise it.
No additional encoder-fault injection requested before first release.

## Reconnect hardware PASS / next firmware UI request — 2026-12-06

User confirms the updated GUI behavior: movement stops on unplug; status and
controls return automatically after reconnect; movement stays stopped until a
fresh command. Record user-reported hardware PASS for that reconnect scenario
following GUI main513b15f (implementation3b19f732). Exact reconnect/stop latency
was not measured. Missing-keepalive-only expiry and suspend remain separate tests.
User additionally confirms GUI close stops movement and reopening does not restart
it: user-reported U3 close/reopen hardware PASS. No stop latency was measured. Existing16 offline GUI tests are unchanged, not rerun.

New request is queued for the next firmware build: screensaver drawing should
use the configured Values colour, rather than the Boxes colour the user believes
it currently uses. Firmware backlog UI-39 is authoritative. Verify current
mapping when implementing; do not change firmware in this docs-only delivery.
Keep screensaver selection, timing, wake behavior and theme handling intact.

User confirms physical touch stops the GUI-launched preset, including a held
physical Raise/Lower contact: motion stays stopped throughout that contact.
Releasing and pressing again permits local movement. Record U5 touch stop,
contact consumption and fresh-press local takeover as user-reported hardware
PASS; no stop latency measured. This does not establish all USB/protection cases.
User confirms the requested board-menu availability test: GUI movement controls
become unavailable in the board menu and return after exiting to Home. Record
U6 menu gating/restoration as user-reported hardware PASS. Exact pages were not
specified; diagnostic motor-test and watchdog-recovery acquisition gates remain
separate pending checks. No calibration change was requested.
User confirms preset movement continues while the GUI is minimised: U3
minimised-preset hardware PASS. The held-mouse manual-jog minimise test cannot
be performed with the user's normal mouse interaction, so it is not exercised,
not failed and not claimed passed. Manual release/focus-loss hardware PASS and
offline hide-event stop coverage remain separate evidence; no further awkward
minimise test is required now.

User confirms a GUI-launched preset arrival plays its melody once: Target
notification/cleanup hardware PASS. User also confirms pressing GUI Lower at
minimum height plays a sound: prohibited-action audibility hardware PASS.
The latter brief report does not separately establish exact repeat count,
sound-OFF behavior, Raise at Max or explicit Stop during the melody.
No current-limit, duty, notification or other runtime changes are made.

User confirms movement stops when a limit switch is reached and movement away
is allowed: user-reported hardware PASS for basic P1 stop/retreat behavior.
Exact switch/direction coverage and stop timing were not specified. This does
not establish the full switch matrix (mapping/polarity, preset/calibration,
contact bounce and held-command latch behavior).

User confirms the held-command switch-release test: motor stays stopped until
the movement button is released and pressed again. Record P1 held-command latch
behavior as user-reported hardware PASS. No switch-release timing/bounce waveform
was measured; do not claim the full polarity/mapping/preset/calibration matrix.

User confirms GUI fault-reset behavior: release before3seconds leaves the
fault latched; full3-second hold clears a healthy fault without movement
restarting. Record GUI reset hold/cancellation/no-restart as user-reported
hardware PASS. Fault type and unhealthy-sensor refusal cases were not supplied;
do not claim the entire reset matrix. Local reset's earlier report remains
separate.

User confirms saved height returns without movement after the requested clean
stopped power cycle: clean stopped-height persistence user-reported hardware
PASS. This does not test dirty interrupted-movement recovery, journal rollover
interruption, or watchdog-specific clean checkpoint acknowledgement (W6).

GUI keepalive-loss test: requested SIGSTOP during a preset while retaining
USB/board power, then SIGCONT after1second. User confirms desk stops while GUI
execution/keepalives pause, stays stopped after SIGCONT, status/controls recover
and a fresh command works. Record user-reported hardware PASS for keepalive-loss
stop, stale-session no-resume, GUI recovery and fresh-command operation.
Exact stop latency and300ms lease/50ms taper timings were not measured; host
suspend remains separate. No automatic movement retry is introduced.

The principal GUI control/recovery checks in this bench sequence now pass for
the reported cases. No additional immediate test is requested. Broader pending
release items retain their individual status in firmware RELEASE_VALIDATION.md;
this is not a blanket full-release or fault-matrix validation. Next firmware
delivery must include queued UI-39 (screensaver uses Values colour). FW-23/24
sound ceiling8A and adjustable duty remain backlog-only.
No firmware or GUI runtime change, build or test-suite rerun is made here.
Docs-only update; no code/build/test rerun for this record.
Firmware runtime remains e029c325; no reflash, code change or new build here.

## USB unplug validation and GUI reconnect fix — 2026-12-06

Hardware report on the preceding GUI: unplugging USB during a GUI-launched
preset stops travel; reconnecting does not resume the old move. The GUI remains
unusable until closed/reopened; user confirms reopening restores status/control.
Record the cable-loss stop/no-resume part of U4 as user PASS. Stop latency and
separate missing-keepalive/suspend cases were not measured/tested by this report.

Root cause: Worker.run exits after a transport exception. Its previous idle
STATUS timeout path made only one reopen attempt; an absent device or a transport
failure during motion ended the worker permanently. Reconnecting the cable could
not restart a finished QThread. Firmware stop/lease behavior needs no change.

GUI implementation: 3b19f732e16f038b3a02916faec858197a263cd8 on main.
After a transport failure, clear live display, pending/held inputs and active
session; attempt STOP on the old transport when an active mode is known, then
close it/DTR. Continue connection attempts every500ms. Rediscover automatic
by-id paths each attempt, refuse ambiguous discovery, or honor explicit --port.
A successful new connection uses a new Controller and STATUS only. Fresh valid
telemetry re-enables appropriate controls; only a fresh user action may ACQUIRE
and start movement. Never replay JOG/PRESET/RESET, old keepalives or pending input.
Close/shutdown also exits while the device is absent. Existing75ms request limit,
95ms polling/10ms spacing, focus/release rules, sounds and firmware300ms lease
are unchanged. Settings/calibration/watchdog-recovery pages still gate controls.

Offline validation:16/16 GUI unittest tests pass. Five new tests execute the
actual extracted Worker methods with real Python threads and substituted signals/
transports: unplug/absent/ambiguous/new-path recovery; lost JOG acknowledgement
with no replay and a fresh press using a new token; startup absence/failed STATUS;
idle STATUS timeout recovery; prompt shutdown while absent. The lost-JOG
reconnect regression fails against the previous Worker and passes with this fix.
Existing PTY tests still exercise the real Linux serial backend/deadlines with
DTR ioctls substituted; these are not physical USB or Qt event-loop validation.
New auto-reconnect behavior is implemented/offline-tested; subsequent user
hardware PASS for automatic status/control recovery and no resumed movement is
recorded in the newer section above. Other reconnect edge cases remain pending. No new dependency. Firmware runtime e029c325 and prior ARM/host build
results are unchanged; no firmware build/regression run is claimed for this GUI
change. No protections, NVM, watchdogs or motion retries changed.

Next: close GUI, pull GUI main and reopen once to load the fix. Leave it open,
repeat a short preset/unplug/replug test. Expect automatic status recovery with
no resumed travel; a fresh command should work. Also check idle unplug/replug
and closing the window while disconnected. No firmware reflash required.

## GUI motion hardware checks — 2026-12-06

User confirms the following on physical hardware with updated IWDG firmware:
- Manual Raise/Lower stops on button release.
- Manual movement stops when the GUI loses window focus.
- M1-M3 preset travel continues when the GUI loses window focus.
- The GUI Stop button works.

Record user-reported hardware PASS for these specific U2/U3 cases. Separate
minimise, GUI-close, arrival/prohibited melody, cable loss, keepalive expiry and
reconnect/no-resume cases are not established by this report. Exact running GUI
commit was not supplied; no GUI code changed during this test sequence. Firmware
runtime remains e029c325 (user updated local checkout to0f5909e and rebuilt).

Next requested bench check: short GUI preset, unplug USB only while retaining
board/motor power, verify stop and no old movement resumption after reconnect.
Keep local touchscreen available for stop. The subsequent U4 cable-loss test
passed for stopping/no resumption; see the newer reconnect section above.

Firmware watchdog evidence, recorded in its RELEASE_VALIDATION.md: user confirmed
halt/reset and recovery notice with freeze0/PR3/RLR1999, Home/menu recovery,
normal menu/screensaver responsiveness without unwanted resets, low PWM/INA/INB/
SEL0 through reset/startup, then normal powered UI/movement. This does not cover
exact expiry timing, separate foreground/IRQ injected stalls or watchdog reset
during powered travel. Earlier purported edc9af4 normal-use evidence was actually
old localcf2c86e; it was superseded by the subsequent updated-firmware tests.
Docs-only update; no code/assets/settings change, new build or test suite run.

## Reported normal-operation check / sound backlog — 2026-12-06

Historical report corrected: the initial normal-use check was actually on local
cf2c86e, without IWDG. The user subsequently updated to0f5909e, rebuilt and
confirmed watchdog halt/reset, recovery, normal responsiveness and low driver
control signals during reset. Firmware runtime remains e029c325; see the latest
hardware-check section above and firmware RELEASE_VALIDATION.md for scope.

Two new requests are backlog-only:
- FW-23: increase the selectable sound-current ceiling maximum from3A to8A,
  matching the motor's configurable maximum. Keep the sound ceiling independent;
  no limit/default/protection changes are made now.
- FW-24: user-adjustable sound loudness through PWM duty cycle. Range/step,
  global versus per-event controls and menu placement remain to be agreed.
  Existing accepted4% Invalid/Fault and10% Saved/Target parameters remain current;
  new duty choices will need hardware validation.

No firmware or GUI code, assets, NVM format, limits or duty cycles changed in
this documentation delivery. No new build/regression run was needed. Next:
deliberate IWDG reset with motor power disconnected, then record W1 separately;
motor-protection and USB/GUI bench checks follow the prepared checklist.

This new hardware observation concerns the board only; no new GUI-specific test
result was reported. The firmware backlog is authoritative for FW-23/FW-24.

## IWDG coordination / timed development — 2026-12-06

GUI implementation `75af42cd6c596bf8727e67c3f05e52f3117e5d7e` marks timed estimates as under development.
Firmware driver source `e029c325fb0689816d43ddec0a6dbe0e231c9b6a` adds a supervised2s nominal independent
watchdog and local WATCHDOG RESET acknowledgement. During that recovery the GUI
may read STATUS but Home is unavailable; it cannot acquire or dismiss the local
notice. No old motion/session resumes; existing stopped-height/dirty/stale-consent
policy remains. USB300ms lease, GUI75ms deadline,95ms cadence/10ms spacing,
manual focus/release stop and preset/minimised behaviour are unchanged.

User accepts re-referencing/recalibration after interrupted movement; firmware
single-page rollover limitation is still documented. First-release timed accuracy
is low priority/under development. Future user-approved automatic endpoint
recalibration is backlog only, with no autonomous traversal at boot/reset.

GUI11/11 tests pass including actual render-method development label. Firmware65
host suites and actual ARM14 build pass: FLASH62848/63488B (640 free), RAM25008/
32768B. No new board/Qt rendering result claimed. Firmware IWDG/reset/pin timings
and GUI presentation need hardware confirmation. Motor-protection and USB/GUI
bench checks are prepared in firmware [RELEASE_VALIDATION.md](https://github.com/FLRHW/Desk_controller_source/blob/driver/docs/RELEASE_VALIDATION.md),
with prior successes separated from pending tests. The user must run/observe the
board checks; the agent has not programmed or exercised this hardware.

Next: flash new driver firmware and verify startup/OFF pins/long user waits first;
pull GUI main for the timed-development label. After a watchdog reset acknowledge
the notice locally before trying GUI controls. Earlier sections are dated history.

## KDE taskbar launcher — 2026-12-04

Implementation5037dd068d3300ba7aafbf70b5363c1bdf973215; following documentation
commit records the delivery. User still saw a generic icon in the taskbar after
setting Qt's window icon. Added matching desktop-file identity desk-controller
and a standard-library user launcher installer: scripts/install_desktop.py.
It writes XDG_DATA_HOME/applications/desk-controller.desktop (default
~/.local/share/applications), with the selected PNG's absolute path, current
checkout's desk_gui.py and chosen Python interpreter. Default interpreter is the
one running the installer; recommend /usr/bin/python3 on the user's Kubuntu setup.
No sudo, USB opening, motion, autostart or global desktop settings are involved.
Re-running updates this launcher; re-run if moving the checkout. Interpreter
symlinks are preserved, e.g. /usr/bin/python3 instead of locking a minor version.

Qt setDesktopFileName('desk-controller') matches the launcher filename, alongside
the existing Desk Controller app name/window icon. StartupWMClass is Desk Controller
for X11 matching. Existing transport, focus, presets, sounds and firmware unchanged.
Desktop entry Exec arguments use desktop-specific quoting (not shell quoting).

Verification:11/11 GUI tests pass. New tests cover user installation/relocation,
missing-input rejection and real GIO parsing/launch of a harmless dummy program
from a path containing spaces, percent, quotes, dollar, backtick and backslash.
Normal generated entries pass desktop-file-validate. Actual PyQt5 offscreen demo
confirms desktopFileName, application/window icon and clean shutdown. User's
KDE/Wayland taskbar grouping/pinning and X11 WM_CLASS matching remain unvalidated;
no desktop session or desk hardware was controlled by these tests. Earlier icon
smoke/transport results remain as recorded; no firmware rebuild is needed.

User steps: close existing GUI, pull main, run
/usr/bin/python3 scripts/install_desktop.py from GUI checkout, launch Desk Controller
from KDE Applications, remove any old generic pinned shortcut, then right-click
the new running taskbar icon and choose Pin to Task Manager. If not immediately
listed, rebuild KDE's menu cache using kbuildsycoca6 --noincremental. This install
command creates only the user's launcher and does not pin anything automatically.

## Approved application icon — 2026-12-04

Implementation ae5ccdae80094e89d0eb663b3b02939db0997ea6; following documentation
commit records the delivery. User selected concept D with inverted colours:
a white adjustable desk and vertical double arrow on a black rounded-square tile.
assets/desk-controller.svg is the clean editable vector version of that design;
assets/desk-controller.png is its512px export with transparent outer corners.
The application loads the PNG using a path relative to desk_gui.py, sets its
application name to Desk Controller, and applies the icon before creating Window.
PNG avoids adding an SVG-plugin dependency to normal execution. PyQt5 and PySide6
import QtGui from their existing bindings. No firmware/USB/motion behavior changed.

Validation: all8 existing GUI tests pass. Actual PyQt5 offscreen --demo smoke
passed: application and inherited window icon are non-null, pixmaps load at16,
24,32,48,64,128,256 and512px, launch from a different current directory works,
and demo worker/window shut down cleanly. PNG and SVG were visually inspected;
QtSvg was used only to export the source asset, not by the running application.
PySide6 and the user's KDE/Wayland desktop/taskbar presentation were not executed.
No desktop launcher installation or global icon-theme changes are included.

Pull GUI main and restart it to load the icon; no firmware flash or new runtime
dependency is needed. Hardware confirmation of the preceding sound-cleanup and
screensaver changes is still pending. Earlier sections retain dated evidence.

## GUI notification cancellation fix — 2026-12-04

GUI implementation `ea719bcd5378b8ee0c2fe829c6abd49e928f3631`; firmware regression source
`640b08c023346b5b0c11a0ad41e6044c15590afa`. Firmware runtime remains e9057a15849e2a8d623f946015695bceb4751ff4.
The following documentation commits record this delivery. **Implemented/offline-
tested; new GUI notification behavior not yet hardware-validated.**

User reports no target melody after GUI M1 arrival, and no Invalid melody when
GUI Lower is pressed at Min. Traced both to automatic GUI STOP: Controller.tick
sent it as soon as motor state became Stopped; Controller.start sent it immediately
after RANGE/NOT_READY rejection. Firmware Motor_UserStop deliberately cancels
queued/active sounds. The250ms audio guard explains why nothing was heard.
Firmware already sets reply flag bit7 for pending OR active sound, before it
acknowledges these events; no new protocol, notification or firmware fix is needed.

GUI now keeps preset ownership/keepalives until motor is Stopped AND sound-busy
clears, then performs normal STOP cleanup. A rejected RANGE/NOT_READY movement
with a stopped, fault-free, same-session sound-busy reply enters a notification-
only wait: only keepalives, never movement retries. After that confirmed rejection,
the worker clears its held-jog marker so release/focus loss doesn't cancel the
Invalid sound. A STOP already queued while delivery was uncertain is preserved.
Explicit STOP, shutdown, transport failure, physical touch and firmware protections
still cancel; accepted manual movement still stops on release/focus loss. A muted/
suppressed sound takes the immediate cleanup path. Presets still continue when
minimised/inactive.95ms cadence/75ms deadline/10ms spacing and300ms lease unchanged.

GUI8/8 tests pass, including failing-before/fixed-after completion and rejection
cases, worker held-state/queued STOP, focus, transport and no-retry behavior.
New test_usb_sound.py executes real firmware USB/motion/audio scheduling: old GUI
STOP reproduces both missing melodies before any note; waiting on actual reply
bit7 completes Target3 notes and Invalid2 notes exactly once. Explicit STOP during
a playing note still cancels; muted rejection is immediate. That suite plus the
existing USB remote, motor sound and sound HMI suites pass. No Qt event-loop or
hardware audio test executed by the agent. Firmware runtime/ARM build inputs are
unchanged, so prior62-suite/ARM14 evidence is carried forward, not claimed as a
fresh full63-suite run or rebuild. Prior ARM FLASH62532/63488B, RAM25000/32768B.

Next: pull GUI main and restart it; **no firmware reflash is needed for this fix**
when running e9057a1/cf2c86e. Verify M1 arrival and Lower at Min/ Raise at Max each
play once (sound ON), and explicit STOP still cancels. Saver wake hardware status
remains unconfirmed. Older dated sections below retain their original evidence.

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
retry/resume. Transport errors discard the old session, attempt STOP when active, close DTR
and reconnect using STATUS only. Pending inputs are discarded; no automatic
movement retry/resume. Reconnection is not permission to repeat the old command.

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
