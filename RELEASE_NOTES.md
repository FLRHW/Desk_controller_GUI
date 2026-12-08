# Desk Controller GUI v1.0.0

First public release of the Linux desktop application for the Desk Controller project.

This release provides a USB-connected remote interface for monitoring and operating the desk, complementing the physical touchscreen interface.

## Features

- Manual Raise and Lower controls.
- Automatic positioning using three stored height presets.
- Live height, motor current, movement state and configured height limits.
- Movement interruption through the STOP button.
- Motor fault indication and three-second fault acknowledgement.
- Automatic USB device detection, with optional manual serial port selection.
- Automatic reconnection following communication loss.
- Controller display wake-up and normal screensaver restoration.
- Support for motor-generated target-reached and prohibited-action notifications.
- Simulation mode for operation without physical hardware.

## Motion and communication safety

- Manual movement stops on button release or loss of window focus.
- Automatic positioning continues while the application is inactive or minimised.
- Closing the application stops remotely commanded movement.
- Communication loss causes the firmware to stop remote movement independently of the application.
- Interrupted movement does not automatically resume after reconnection.
- Movement commands are not automatically retried following uncertain communication results.
- Remote movement is inhibited while the controller is in incompatible operating modes.
- Motion control and motor protection remain the responsibility of the embedded firmware.

## Validation

All 16 automated regression tests passed on Ubuntu 26.04.1 LTS with Python 3.14.4.

Hardware and desktop validation included:

- Manual movement, automatic positioning and STOP operation.
- Live telemetry.
- Manual movement interruption on focus loss.
- Automatic positioning while minimised.
- Physical touchscreen interruption of remote movement.
- USB disconnection and automatic reconnection.
- Communication keepalive loss and recovery.
- Computer suspend and resume.
- Fault acknowledgement without automatic movement restart.
- Movement inhibition during controller menu and Motor Test operation.
- Controller display wake-up and screensaver restoration.
- KDE application launcher and taskbar integration.

[Automated regression test results](https://github.com/FLRHW/Desk_controller_GUI/actions/runs/48084617256)

## Compatibility

- Desk Controller firmware: **v1.0.0**
- Operating system: Linux
- Runtime: Python 3 with PyQt5 or PySide6
- Communication interface: USB serial

## Known limitations

- Timed positioning without an encoder remains under development.
- Controller configuration, calibration and preset programming are performed through the physical touchscreen.
- Windows and macOS are not currently supported.

## Installation

Download the release source archive or clone the repository.

Install the required Qt bindings and launch the application using:

```sh
/usr/bin/python3 desk_gui.py
```

Refer to the README for complete installation, operation and desktop integration instructions.

## Related projects

- [Desk Controller hardware](https://github.com/FLRHW/Desk_controller)
- [Desk Controller firmware v1.0.0](https://github.com/FLRHW/Desk_controller_source/releases/tag/v1.0.0)
