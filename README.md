# Desk Controller GUI

Desktop application for Linux and, on the windows-portable branch, Windows for monitoring and remotely controlling an adjustable desk equipped with the Desk Controller ([hardware](https://github.com/FLRHW/Desk_controller) and [firmware](https://github.com/FLRHW/Desk_controller_source)).

The application provides access to the main desk controls through a USB connection, complementing the controller's integrated touchscreen.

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

### Windows portable package

On 64-bit Intel/AMD Windows 11, see [portable package instructions](portable/README.md). Extract the complete ZIP and run Desk Controller.exe; no Python or admin installation is required. Windows USB access and IT policy are separate prerequisites. The following Linux instructions remain unchanged.

### Hardware

- Desk Controller board running [firmware v1.0.0](https://github.com/FLRHW/Desk_controller_source/releases/tag/v1.0.0).
- USB data connection between the computer and the controller.

The controller must be correctly configured and calibrated before remote movement is attempted.

### Software

- Linux.
- Python 3.
- PyQt5 or PySide6.

The USB serial communication backend uses the Python standard library and does not require PySerial.

The application has been tested on Kubuntu with KDE Plasma.

## Installation

Clone the repository:

```sh
git clone https://github.com/FLRHW/Desk_controller_GUI.git
cd Desk_controller_GUI
git checkout v1.0.0
```

On Debian, Ubuntu and Kubuntu, the required Qt bindings can be installed using:

```sh
sudo apt install python3-pyqt5
```

Alternatively, use an existing Python environment with PySide6 installed.

## Running the application

### Automatic device detection

Connect the desk controller through USB and run:

```sh
/usr/bin/python3 desk_gui.py
```

The application automatically searches for the controller among available USB serial devices.

### Manual device selection

If automatic detection is unsuccessful, or multiple compatible devices are connected, specify the serial port explicitly:

```sh
/usr/bin/python3 desk_gui.py --port /dev/ttyACM0
```

Replace `/dev/ttyACM0` with the appropriate device path.

If the application reports a permission error, verify that your user account has permission to access the serial device. On Debian-based distributions, this normally requires membership of the `dialout` group:

```sh
sudo usermod -aG dialout "$USER"
```

Log out and back in after changing group membership.

### Simulation mode

The application can be operated without a physical desk controller:

```sh
/usr/bin/python3 desk_gui.py --demo
```

Simulation mode provides simulated height, movement and preset controls for exploring the application.

## Desktop integration

To install the application launcher for the current user, run:

```sh
/usr/bin/python3 scripts/install_desktop.py
```

The application can then be opened as **Desk Controller** from the desktop environment's application menu.

On KDE Plasma, the running application can also be pinned to the taskbar.

No administrator privileges are required to install the launcher.

The launcher references the application files in the local repository. If the repository is moved, run the installer again to update the launcher.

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
- The portable Windows port requires hardware validation; Linux remains the hardware-validated platform.
- Communication is through a direct USB connection.

## Testing

The automated regression suite can be executed without a connected desk controller or installed Qt bindings:

```sh
python3 -m unittest discover -s tests -v
```

The tests cover serial communication, movement command handling, connection recovery, notification handling, focus-related behaviour and desktop launcher installation.

## Related repositories

- [Desk_controller](https://github.com/FLRHW/Desk_controller) — hardware design, schematics and PCB files.
- [Desk_controller_source](https://github.com/FLRHW/Desk_controller_source) — embedded controller firmware.
- [Desk_controller_GUI](https://github.com/FLRHW/Desk_controller_GUI) — desktop application.
