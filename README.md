# Desk Controller GUI

Desktop application for monitoring and remotely controlling an adjustable desk equipped with the Desk Controller ([hardware](https://github.com/FLRHW/Desk_controller) and [firmware](https://github.com/FLRHW/Desk_controller_source)).

The application is available for Linux and Windows. It provides access to the main desk controls through a USB connection, complementing the controller's integrated touchscreen.

| Stationary | Movement in progress |
| --- | --- |
| ![Desk Controller GUI stationary](assets/desk-controller-stopped.webp) | ![Desk Controller GUI raising](assets/desk-controller-raising.webp) |

## Features

- Manual Raise and Lower controls.
- Automatic movement to three stored height presets (M1–M3).
- Live desk height, movement state, motor current and configured height limits.
- Stop button for interrupting movement.
- Motor fault indication and acknowledgement.
- Automatic USB device detection and reconnection.
- Automatic wake-up of the controller's display.

## Requirements

### Hardware (both operating systems)

- Desk Controller board running [firmware v1.0.0](https://github.com/FLRHW/Desk_controller_source/releases/tag/v1.0.0).
- USB data connection between the computer and the controller.

The controller must be correctly configured and calibrated before remote movement is attempted.

### Choose your operating system

| Operating system | Distribution | Runtime |
| --- | --- | --- |
| Linux | [v1.0.0 source release](https://github.com/FLRHW/Desk_controller_GUI/releases/tag/v1.0.0) | Python 3 and PyQt5 or PySide6 |
| Windows 11 (x64) | [Portable ZIP](https://raw.githubusercontent.com/FLRHW/Desk_controller_GUI/windows-portable/portable/Desk_Controller_Windows_x64.zip) | Included; no installation required |

## Linux

### Source and installation

The Linux application has been tested on Kubuntu with KDE Plasma. It runs directly from Python source and does not require a compiled executable or a separate binary package. The USB serial backend uses the Python standard library and does not require PySerial.

Download and extract the source archive from the [v1.0.0 release](https://github.com/FLRHW/Desk_controller_GUI/releases/tag/v1.0.0), or clone the released version using Git:

```sh
git clone --branch v1.0.0 --single-branch https://github.com/FLRHW/Desk_controller_GUI.git
cd Desk_controller_GUI
```

On Debian, Ubuntu and Kubuntu, install the required Python and Qt bindings:

```sh
sudo apt install python3 python3-pyqt5
```

Alternatively, use an existing Python environment with PySide6 installed.

### Running the application

Connect the controller through USB. Open a terminal in the extracted or cloned source directory and run:

```sh
/usr/bin/python3 desk_gui.py
```

If you are using a separate Python environment, run the application with that environment's Python interpreter instead.

The application automatically searches for the controller among available USB serial devices.

If automatic detection is unsuccessful, or multiple compatible devices are connected, specify the serial port explicitly:

```sh
/usr/bin/python3 desk_gui.py --port /dev/ttyACM0
```

Replace `/dev/ttyACM0` with the appropriate serial device.

If the application reports a permission error, verify that your user account has access to the serial device. On Debian-based distributions, this normally requires membership of the `dialout` group:

```sh
sudo usermod -aG dialout "$USER"
```

Log out and back in after changing group membership.

To explore the application without a connected controller, use simulation mode:

```sh
/usr/bin/python3 desk_gui.py --demo
```

### Desktop integration (optional)

To install the application launcher for the current user, run:

```sh
/usr/bin/python3 scripts/install_desktop.py
```

The application can then be opened as **Desk Controller** from the desktop environment's application menu. On KDE Plasma, the running application can also be pinned to the taskbar.

If using a separate Python environment, run the installer with that environment’s Python interpreter so the launcher uses it as well.

No administrator privileges are required to install the launcher. It references the local source files; if the application directory is moved, run the launcher installer again.

## Windows

### Portable package (recommended)

The portable version targets Windows 11 on Intel and AMD 64-bit (x64) PCs. It includes the Python runtime, Qt libraries and PySerial; no separate installation of these components is necessary.

**[Download Desk_Controller_Windows_x64.zip](https://raw.githubusercontent.com/FLRHW/Desk_controller_GUI/windows-portable/portable/Desk_Controller_Windows_x64.zip)** · [SHA-256 checksum](portable/Desk_Controller_Windows_x64.zip.sha256)

1. Download the ZIP archive.
2. Extract all its contents to a local folder where your account is authorised to run applications.
3. Open the extracted `Desk Controller` folder and double-click `Desk Controller.exe`.
4. Connect the controller through USB. The application automatically detects a single compatible USB serial device.

Keep the `_internal` folder and other bundled files alongside the executable. Do not run the executable directly from inside the ZIP or copy it out on its own.

No installer, administrator privileges, preinstalled Python or internet connection is required to run the portable application. Windows must recognise the controller as a COM port and permit access to it.

The executable is unsigned. On managed PCs, application execution and USB access may be restricted by IT policy. Contact your IT team if approval or driver support is required.

### Running the portable application

If multiple matching USB devices are connected or automatic detection fails, identify the correct COM port under **Device Manager → Ports (COM & LPT)**.

Open PowerShell in the extracted `Desk Controller` folder and run:

```powershell
& '.\Desk Controller.exe' --port COM3
```

Replace `COM3` with the controller's actual port.

For simulation mode without connected hardware:

```powershell
& '.\Desk Controller.exe' --demo
```

See the [portable package documentation](portable/README.md) for checksum verification and additional details.

### Source and development installation (optional)

The Windows-compatible source is maintained in the [windows-portable branch](https://github.com/FLRHW/Desk_controller_GUI/tree/windows-portable). These instructions are intended for development or for users who prefer running from source. They are not required when using the portable ZIP.

If Python 3.12 and Git are already available, clone the Windows branch and create a local Python environment:

```powershell
git clone --branch windows-portable --single-branch https://github.com/FLRHW/Desk_controller_GUI.git
cd Desk_controller_GUI
py -3.12 -m venv .venv
& '.\.venv\Scripts\python.exe' -m pip install PySide6-Essentials==6.8.3 pyserial==3.5
```

Run the application:

```powershell
& '.\.venv\Scripts\python.exe' desk_gui.py
```

The same `--port COM3` and `--demo` options are available when running from source.

### Building the Windows package (optional)

On a Windows x64 development PC, using a Python 3.12 environment from the source checkout:

```powershell
& '.\.venv\Scripts\python.exe' -m pip install -r requirements-windows-build.txt
& '.\.venv\Scripts\python.exe' scripts/package_windows.py
```

The build script produces the portable ZIP and its SHA-256 checksum under `portable/`. The [Windows build workflow](.github/workflows/windows-portable.yml) also builds and tests the package, then commits it to the Windows branch. The bundled `BUILD_INFO.txt` records the exact source commit and build dependencies.

## Operation

### Manual movement

Press and hold **Raise** or **Lower** to move the desk in the corresponding direction.

Manual movement stops when:

- The movement button is released.
- The application loses window focus.
- The application is minimised.
- The STOP button is pressed.
- A firmware protection mechanism interrupts movement.

### Automatic positioning

Press **M1**, **M2** or **M3** to move the desk to the corresponding stored height.

Unlike manual movement, automatic positioning continues when the application loses focus or is minimised.

Automatic movement can be interrupted using the STOP button or the controller's physical touchscreen.

### Fault acknowledgement

Motor faults are displayed in the application.

Where the controller permits remote fault acknowledgement, press and hold the fault reset button for three seconds.

Clearing a fault does not automatically restart movement. A new movement command is required.

### Connection loss and recovery

If USB communication is interrupted, the controller stops remotely commanded movement and the application disables stale movement controls.

The application automatically attempts to reconnect and restores live monitoring once communication is re-established.

Interrupted movement is never automatically resumed. A fresh movement command is required after reconnection.

### Controller display

Opening the application wakes the controller's display and keeps it awake while connected.

Closing the application restores normal screensaver operation.

Remote movement is unavailable while the controller is in settings, calibration, diagnostic or other incompatible operating modes.

## Architecture and safety

The desktop application acts as a remote interface to the desk controller. Motion control, calibration, settings, position tracking and motor protection are handled by the embedded firmware.

The application exchanges commands and status information with the controller through USB serial communication.

The firmware supervises remote communication using a 300 ms command lease. If communication is lost or commands are no longer renewed, the firmware initiates a stop independently of the desktop application.

Movement commands are not automatically retried following an uncertain communication result.

The controller retains responsibility for:

- Motor current protection.
- Physical limit switches.
- Configured height limits.
- Encoder direction and movement supervision.
- Maximum movement duration.
- Hardware watchdog supervision.
- Fault handling.

Following a firmware watchdog reset, the controller requires local acknowledgement before remote movement becomes available.

The desktop application does not replace the controller's physical safety mechanisms.

For further information about the embedded architecture and protection mechanisms, refer to the [firmware documentation](https://github.com/FLRHW/Desk_controller_source).

## Current limitations

- Timed positioning without an encoder is under development. Displayed heights in this mode are estimates.
- Configuration, calibration and preset programming are performed through the controller's physical touchscreen.
- The portable package targets Windows 11 x64; Windows ARM64 and macOS have not been validated.
- Windows launch has been confirmed, but full operation with a physical controller on Windows is still pending validation.
- Communication is through a direct USB connection.

## Testing

The automated regression suite can be executed without a connected desk controller or installed Qt bindings.

On Linux, from the source directory:

```sh
python3 -m unittest discover -s tests -v
```

On Windows, using the source development environment:

```powershell
& '.\.venv\Scripts\python.exe' -m unittest discover -s tests -v
```

The tests cover serial communication, movement command handling, connection recovery, notification handling, focus-related behaviour and desktop launcher installation.

The Linux v1.0.0 release passed all 16 regression tests. The Windows-compatible branch passed 22 tests on Linux and 18 tests on Windows (four Linux-only tests were skipped). The extracted Windows executable also passed a simulation-mode launch and shutdown test on the [Windows build runner](https://github.com/FLRHW/Desk_controller_GUI/actions/runs/50067508823). These automated tests do not replace physical-controller validation.

## Related repositories

- [Desk_controller](https://github.com/FLRHW/Desk_controller) — hardware design, schematics and PCB files.
- [Desk_controller_source](https://github.com/FLRHW/Desk_controller_source) — embedded controller firmware.
- [Desk_controller_GUI](https://github.com/FLRHW/Desk_controller_GUI) — desktop application.
