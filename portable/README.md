# Desk Controller — portable Windows 11 (64-bit)

This package is the Desk Controller GUI for ordinary Intel/AMD x64 Windows 11
PCs, using the released v1.0.0 controller firmware. No installer, administrator
access or preinstalled Python/Qt is required by the GUI. The package includes the
runtime and opens locally without an internet connection.

## Run

1. Download Desk_Controller_Windows_x64.zip from this branch.
2. Extract **all** files into a writable user folder (for example Documents).
3. Open the extracted Desk Controller folder and double-click Desk Controller.exe.
   Keep _internal and the other files alongside the executable.
4. Connect the controller over USB. Windows must already expose it as a COM port.
   The GUI automatically searches for exactly one matching STM32 USB CDC device,
   then verifies the DT v1 STATUS reply before enabling live controls.

The executable is unsigned. Managed Windows PCs may block it or external USB
devices through their IT policy. Ask your IT team for approval/driver help if
necessary; do not bypass company policy. USB CDC driver availability and device
permissions are separate from the application. ARM64 has not been targeted.

If multiple matching devices exist or automatic detection fails, check Device
Manager > Ports (COM & LPT), then specify the correct port. From PowerShell
in the extracted Desk Controller folder, for example:

    & '.\Desk Controller.exe' --port COM3

Change COM3 to the actual controller port. For simulation (no controller needed):

    & '.\Desk Controller.exe' --demo

Optional checksum verification from the directory containing the ZIP:

    Get-FileHash .\Desk_Controller_Windows_x64.zip -Algorithm SHA256

Compare to the adjacent .sha256 file on the branch.

## Safety and validation

The firmware owns motion and protection, including its 300 ms command lease.
The GUI's motion logic, stop behavior and no automatic resume/retry policy
are unchanged. Remote movement is enabled only after verified status.
Test demo first, then verify live status with the desk stationary before
controlled jog/release, STOP, focus loss, presets, unplug/reconnect and shutdown.
Keep the physical stop/controls accessible. Windows hardware operation has not
yet been validated on the real controller.

Source: https://github.com/FLRHW/Desk_controller_GUI/tree/windows-portable
The archive includes BUILD_INFO.txt (exact build source commit and dependencies).
The adjacent SHA-256 file verifies archive integrity. The Windows Actions job
runs regression tests and launches the extracted executable in demo mode before
it commits the ZIP.
