"""Windows USB CDC transport for DT v1. Importing this module does not open USB."""
import time
from desk_usb_protocol import Decoder, request

# Firmware v1.0.0 USB_Device/App/usbd_desc.c (STM32 CDC).
USB_VID = 0x0483
USB_PID = 0x5740


def discover_ports(ports=None):
    # Windows may show "USB Serial Device" rather than the product string.
    # Do not auto-open unidentified serial ports or choose between multiple
    # matching CDC devices. The worker still requires a valid DT STATUS reply.
    if ports is None:
        from serial.tools import list_ports
        ports = list_ports.comports()
    return sorted({p.device.upper() for p in ports
                   if (p.vid, p.pid) == (USB_VID, USB_PID)})


class WindowsTransport:
    """One outstanding DT request; no command retry on a partial write or timeout."""
    def __init__(self, path, serial_factory=None):
        if serial_factory is None:
            from serial import Serial
            serial_factory = Serial
        self.serial = serial_factory(port=None, baudrate=115200,
                                     timeout=0, write_timeout=.075,
                                     xonxoff=False, rtscts=False, dsrdtr=False)
        self.decoder = Decoder()
        self.last_reply = 0.0
        try:
            self.serial.port = path
            self.serial.dtr = True
            self.serial.rts = False
            self.serial.open()
            time.sleep(.1)
            self.serial.reset_input_buffer()
            self.serial.reset_output_buffer()
        except Exception:
            self.close()
            raise

    def exchange(self, cmd, seq, arg=0, token=0):
        if self.last_reply:
            time.sleep(max(0, .010-(time.monotonic()-self.last_reply)))
        deadline = time.monotonic()+.075
        data = request(cmd, seq, arg, token)
        # Never resend a request after an uncertain serial write.
        if self.serial.write(data) != len(data):
            raise TimeoutError('USB write incomplete')
        while time.monotonic()<deadline:
            chunk = self.serial.read(4096)  # timeout=0: non-blocking
            if chunk:
                for r in self.decoder.feed(chunk):
                    if r.command == cmd and r.sequence == seq:
                        now = time.monotonic()
                        if now >= deadline:
                            break
                        self.last_reply = now
                        return r
            else:
                time.sleep(min(.001, max(0, deadline-time.monotonic())))
        raise TimeoutError(f'No matching DT reply: {cmd.name}, sequence {seq}')

    def close(self):
        try:
            if self.serial.is_open:
                self.serial.dtr = False
        except OSError:
            pass
        finally:
            self.serial.close()
