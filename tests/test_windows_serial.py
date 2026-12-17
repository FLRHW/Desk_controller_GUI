"""Test Windows serial behavior with injected COM driver/clock; no hardware."""
import struct
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from desk_usb_protocol import Command as C
import desk_windows_serial as win
from test_remote import reply


class Clock:
    def __init__(self):
        self.now = 1.0

    def monotonic(self):
        return self.now

    def sleep(self, seconds):
        self.now += max(0, seconds)


class FakeSerial:
    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.write_timeout = kwargs["write_timeout"]
        self.is_open = False
        self.calls = []
        self.writes = []
        self.chunks = []
        self.partial = False

    def open(self):
        self.is_open = True
        self.calls.append(('open', self.port, self.dtr, self.rts))

    def reset_input_buffer(self):
        self.calls.append('input')

    def reset_output_buffer(self):
        self.calls.append('output')

    def write(self, data):
        self.writes.append((data, self.write_timeout))
        return len(data)-1 if self.partial else len(data)

    def read(self, size):
        chunk = self.chunks.pop(0) if self.chunks else b''
        if isinstance(chunk, Exception):
            raise chunk
        return chunk

    def close(self):
        self.calls.append(('close', self.dtr))
        self.is_open = False


class WindowsTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.time_patch = patch.object(win, 'time', self.clock)
        self.time_patch.start()
        self.addCleanup(self.time_patch.stop)
        self.transport = win.WindowsTransport('COM12', FakeSerial)
        self.serial = self.transport.serial
        self.addCleanup(self.transport.close)

    def test_discovery_usb_identity_and_multiple_candidates(self):
        def port(device, vid=None, pid=None):
            return SimpleNamespace(device=device, vid=vid, pid=pid)
        matches = [port('COM3', 0x0483, 0x5740), port('COM12', 0x0483, 0x5740),
                   port('com3', 0x0483, 0x5740), port('COM5', 0x0483, 0x5741),
                   port('COM6', 0x2341, 0x5740), port('COM7')]
        self.assertEqual(win.discover_ports(matches), ['COM12', 'COM3'])
        self.assertEqual(win.discover_ports(matches[3:]), [])

    def test_open_and_close_dtr_and_buffers(self):
        self.assertEqual(self.serial.calls, [('open', 'COM12', True, False), 'input', 'output'])
        self.assertEqual(self.serial.kwargs['timeout'], 0)
        self.assertFalse(self.serial.kwargs['rtscts'])
        self.transport.close()
        self.assertEqual(self.serial.calls[-1], ('close', False))

    def test_stream_noise_split_and_stale_reply(self):
        packet = reply(C.STATUS, 2)
        self.serial.chunks = [b'noise'+reply(C.STATUS, 1)+packet[:11], packet[11:]]
        self.assertEqual(self.transport.exchange(C.STATUS, 2).sequence, 2)
        self.assertEqual(len(self.serial.writes), 1)
        before = self.transport.last_reply
        self.serial.chunks = [reply(C.KEEPALIVE, 3)]
        self.transport.exchange(C.KEEPALIVE, 3, token=12)
        self.assertGreaterEqual(self.transport.last_reply-before, .00999)
        self.assertEqual(struct.unpack_from('<I', self.serial.writes[-1][0], 10)[0], 12)

    def test_no_reply_deadline_and_no_retry(self):
        start = self.clock.now
        with self.assertRaisesRegex(TimeoutError, 'JOG, sequence 9'):
            self.transport.exchange(C.JOG, 9, 1, 12)
        self.assertAlmostEqual(self.clock.now-start, .075)
        self.assertEqual(len(self.serial.writes), 1)

    def test_partial_write_is_not_repeated(self):
        self.serial.partial = True
        with self.assertRaisesRegex(TimeoutError, 'incomplete'):
            self.transport.exchange(C.PRESET, 1, 0, 12)
        self.assertEqual(len(self.serial.writes), 1)

    def test_read_error_is_propagated_without_retry(self):
        self.serial.chunks = [OSError('USB removed')]
        with self.assertRaisesRegex(OSError, 'USB removed'):
            self.transport.exchange(C.JOG, 1, 1, 12)
        self.assertEqual(len(self.serial.writes), 1)
