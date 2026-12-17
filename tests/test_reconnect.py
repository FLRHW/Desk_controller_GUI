"""Execute the actual Qt worker with signal/transport substitutes, no hardware."""
import ast
from pathlib import Path
import threading
import time
import types
import unittest

import desk_gui as gui
from desk_usb_protocol import Command as C, crc8
from test_remote import reply


def worker_class(args, factory, discover=None):
    tree = ast.parse(Path(gui.__file__).read_text())
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    worker = next(n for n in main.body if isinstance(n, ast.ClassDef) and n.name == 'Worker')

    class Signal:
        def __init__(self, *args): self.listeners = []
        def connect(self, fn): self.listeners.append(fn)
        def emit(self, value):
            for fn in self.listeners: fn(value)

    class QThread:
        def __init__(self): pass

    namespace = dict(vars(gui), args=args, Signal=Signal,
                     QtCore=types.SimpleNamespace(QThread=QThread), Transport=factory)
    if discover is not None:
        namespace['discover_ports'] = lambda: sorted(set(discover('Desk') + discover('STM32')))
    exec(compile(ast.fix_missing_locations(ast.Module(body=[worker], type_ignores=[])),
                 gui.__file__, 'exec'), namespace)
    return namespace['Worker']


class Device:
    def __init__(self, session, fail=None):
        self.session = session
        self.fail = fail
        self.calls = []
        self.closed = False
        self.failed = False

    def exchange(self, cmd, seq, arg=0, token=0):
        self.calls.append((cmd, seq, arg, token))
        if self.failed or cmd == self.fail:
            self.failed = True
            if self.fail in (C.JOG, C.STATUS): raise TimeoutError('Acknowledgement lost')
            raise OSError('USB removed')
        packet = bytearray(reply(cmd, seq, token=self.session,
                                 state=2 if cmd in (C.JOG, C.PRESET, C.KEEPALIVE) else 0))
        packet[63] = crc8(packet[:63])
        return gui.decode(packet)

    def close(self): self.closed = True


class ReconnectTests(unittest.TestCase):
    def run_worker(self, worker, timeout=5):
        errors = []
        def run():
            try: worker.run()
            except BaseException as e: errors.append(e)
        thread = threading.Thread(target=run)
        thread.start()
        thread.join(timeout)
        worker.shutdown()
        thread.join(1)
        self.assertFalse(thread.is_alive(), 'worker failed to stop')
        if errors: raise errors[0]

    def test_unplug_drops_old_inputs_and_rediscovers_without_movement_replay(self):
        old = Device(10, C.KEEPALIVE)
        new = Device(20)
        opens = []
        # Unplug, absent, ambiguous, then re-enumeration on a different path.
        paths = iter([['/dev/board0'], [], ['/dev/board1', '/dev/board2'], ['/dev/board1']])
        def discover(pattern):
            return next(paths) if 'Desk' in pattern else []
        def factory(path):
            opens.append(path)
            return old if len(opens) == 1 else new
        Worker = worker_class(types.SimpleNamespace(demo=False, port=None), factory, discover)
        w = Worker()
        disconnected = []
        snapshots = []
        recovered = []
        def message(text):
            if text.startswith('Disconnected'):
                disconnected.append(text)
                # Includes inputs queued by the old Qt display before it disables.
                for mode in ('jog', 'preset', 'reset', 'stop'): w.action(mode, 1)
                w.release()
                self.assertIsNone(w.pending)
                self.assertIsNone(w.held)
            if text == 'Connected (recovered)': recovered.append(text)
        def snapshot(r):
            snapshots.append(r)
            if r is not None and not opens[1:]:
                if r.command == C.STATUS: w.action('preset', 1)
            if len(new.calls) >= 3: w.shutdown()
        w.message.connect(message)
        w.snapshot.connect(snapshot)
        self.run_worker(w)
        self.assertEqual(opens, ['/dev/board0', '/dev/board1'])
        self.assertEqual(len(disconnected), 3)
        self.assertEqual(len(recovered), 1)
        self.assertIn(None, snapshots)
        self.assertEqual([c[0] for c in new.calls], [C.STATUS] * 3)
        self.assertTrue(all(c[3] == 0 for c in new.calls))
        self.assertEqual([c[0] for c in old.calls],
                         [C.STATUS, C.ACQUIRE, C.PRESET, C.KEEPALIVE, C.STOP])
        self.assertTrue(old.closed and new.closed)

    def test_uncertain_jog_is_never_retried_and_fresh_press_gets_new_session(self):
        old, new = Device(10, C.JOG), Device(20)
        opens = []
        def factory(path):
            opens.append(path)
            return old if len(opens) == 1 else new
        Worker = worker_class(types.SimpleNamespace(demo=False, port='/dev/ttyACM0'), factory)
        w = Worker()
        statuses = []
        def snapshot(r):
            if r is None: return
            if len(opens) == 1 and r.command == C.STATUS: w.action('jog', 2)
            if len(opens) == 2:
                if r.command == C.STATUS:
                    statuses.append(r)
                    # Prove several read-only replies precede a new human press.
                    if len(statuses) == 3: w.action('jog', 1)
                if r.command == C.JOG: w.shutdown()
        w.snapshot.connect(snapshot)
        self.run_worker(w)
        self.assertEqual([c[0] for c in old.calls], [C.STATUS, C.ACQUIRE, C.JOG, C.STOP])
        self.assertEqual([c[0] for c in new.calls],
                         [C.STATUS] * 3 + [C.ACQUIRE, C.JOG, C.STOP])
        jog = new.calls[-2]
        self.assertEqual((jog[2], jog[3]), (1, 20))  # New direction and token.
        self.assertTrue(old.closed and new.closed)

    def test_startup_absence_and_idle_status_failure_recover_read_only(self):
        old, new = Device(10, C.STATUS), Device(20)
        attempts = []
        def factory(path):
            attempts.append(path)
            if len(attempts) == 1: raise FileNotFoundError('not plugged in')
            return old if len(attempts) == 2 else new
        Worker = worker_class(types.SimpleNamespace(demo=False, port='/dev/ttyACM0'), factory)
        w = Worker()
        w.action('preset', 2)  # Startup input is ignored.
        self.assertIsNone(w.pending)
        w.snapshot.connect(lambda r: w.shutdown() if r is not None else None)
        self.run_worker(w)
        self.assertEqual(len(attempts), 3)
        self.assertEqual([c[0] for c in old.calls + new.calls], [C.STATUS, C.STATUS])
        self.assertTrue(old.closed and new.closed)

    def test_idle_status_timeout_reopens_without_acquiring(self):
        old, new = Device(10), Device(20)
        opens = []
        def factory(path):
            opens.append(path)
            return old if len(opens) == 1 else new
        Worker = worker_class(types.SimpleNamespace(demo=False, port='/dev/ttyACM0'), factory)
        w = Worker()
        seen_idle = []
        def snapshot(r):
            if r is None: return
            if len(opens) == 1:
                seen_idle.append(r)
                old.fail = C.STATUS
            else: w.shutdown()
        w.snapshot.connect(snapshot)
        self.run_worker(w)
        self.assertEqual(len(seen_idle), 1)
        self.assertEqual([c[0] for c in old.calls + new.calls], [C.STATUS] * 3)
        self.assertTrue(old.closed and new.closed)

    def test_close_while_device_absent_stops_retrying_promptly(self):
        attempts = []
        waiting = threading.Event()
        def factory(path):
            attempts.append(path)
            raise FileNotFoundError('unplugged')
        Worker = worker_class(types.SimpleNamespace(demo=False, port='/dev/ttyACM0'), factory)
        w = Worker()
        w.message.connect(lambda text: waiting.set())
        thread = threading.Thread(target=w.run)
        thread.start()
        try:
            self.assertTrue(waiting.wait(1))
            start = time.monotonic()
            w.shutdown()
            thread.join(.3)
            self.assertFalse(thread.is_alive())
            self.assertLess(time.monotonic() - start, .3)
            self.assertEqual(len(attempts), 1)
        finally:
            w.shutdown()
            thread.join(1)


if __name__ == '__main__': unittest.main()
