"""Run with python3 -m unittest discover -s tests -v. No Qt/device required."""
import ast
import os
from pathlib import Path
if os.name != "nt":
    import pty
import struct
import sys
import threading
import time
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import desk_gui as gui
from desk_usb_protocol import Command as C, Result, crc8


def reply(command, seq, token=1, state=0):
    b=bytearray(64); b[:4]=bytes([68,84,1,128|command])
    struct.pack_into('<H',b,4,seq); b[7]=7; b[28]=state
    struct.pack_into('<H',b,34,token); struct.pack_into('<3H',b,40,75,90,115)
    b[63]=crc8(b[:63]); return bytes(b)


class SerialTests(unittest.TestCase):
    @unittest.skipUnless(os.name != 'nt', 'POSIX PTY test')
    def test_real_linux_stream_and_deadline(self):
        master, slave=pty.openpty(); path=os.ttyname(slave)
        original_ioctl=gui.fcntl.ioctl
        def ioctl(fd, op, *args):
            if op in (gui.termios.TIOCMBIS,gui.termios.TIOCMBIC): return 0
            return original_ioctl(fd,op,*args)
        # PTYs lack modem-control pins; only DTR ioctl is substituted.
        with patch.object(gui.fcntl,'ioctl',ioctl):
            transport=gui.Transport(path)
            seen=[]; errors=[]
            def board():
                try:
                    for i in range(3):
                        frame=b''
                        while len(frame)<16: frame+=os.read(master,16-len(frame))
                        self.assertEqual(crc8(frame[:15]),frame[15]); seen.append(time.monotonic())
                        op,seq=frame[3],struct.unpack_from('<H',frame,4)[0]
                        if i==2: time.sleep(.090)  # Deliberately later than 75 ms.
                        packet=reply(op,seq)
                        os.write(master,b'noise'+packet[:11]); time.sleep(.001)
                        os.write(master,packet[11:])
                except Exception as e: errors.append(e)
            worker=threading.Thread(target=board); worker.start()
            try:
                self.assertEqual(transport.exchange(C.STATUS,1).sequence,1)
                first_reply=transport.last_reply
                self.assertEqual(transport.exchange(C.STATUS,2).sequence,2)
                self.assertGreaterEqual(seen[1]-first_reply,.009)
                with self.assertRaisesRegex(TimeoutError,'JOG, sequence 3'):
                    transport.exchange(C.JOG,3,1,1)
            finally:
                worker.join(1); transport.close(); os.close(master); os.close(slave)
            self.assertFalse(worker.is_alive()); self.assertFalse(errors,errors)
            self.assertEqual(len(seen),3)  # No command retry after timeout.

    def test_controller_acquire_start_renew_stop(self):
        class Fake:
            def __init__(self): self.calls=[]
            def exchange(self,op,seq,arg=0,token=0):
                self.calls.append((op,seq,arg,token))
                return gui.decode(reply(op,seq,state=2 if op==C.KEEPALIVE else 0))
        t=Fake(); c=gui.Controller(t)
        c.start('jog',1); c.tick(); c.stop()
        self.assertEqual([x[0] for x in t.calls],[C.ACQUIRE,C.JOG,C.KEEPALIVE,C.STOP])
        self.assertEqual([x[3] for x in t.calls],[0,1,1,0])
        self.assertIsNone(c.mode); self.assertEqual(c.token,0)

    def test_preset_waits_for_target_sound_before_stop(self):
        class Fake:
            def __init__(self): self.calls=[]; self.poll=0
            def exchange(self,op,seq,arg=0,token=0):
                self.calls.append(op)
                packet=bytearray(reply(op,seq))
                if op==C.KEEPALIVE:
                    self.poll+=1
                    if self.poll<=3: packet[7]|=128
                packet[63]=crc8(packet[:63]); return gui.decode(packet)
        t=Fake(); c=gui.Controller(t); c.start('preset',0)
        for _ in range(3):
            c.tick(); self.assertEqual(c.mode,'preset'); self.assertNotIn(C.STOP,t.calls)
        c.tick(); self.assertEqual(t.calls[-2:],[C.KEEPALIVE,C.STOP]); self.assertIsNone(c.mode)
        self.assertEqual(t.calls.count(C.PRESET),1)

    def test_rejected_jog_preserves_invalid_sound_but_stop_wins(self):
        for explicit_stop in (False,True):
            with self.subTest(explicit_stop=explicit_stop):
                class Fake:
                    def __init__(self): self.calls=[]; self.poll=0
                    def exchange(self,op,seq,arg=0,token=0):
                        self.calls.append(op); packet=bytearray(reply(op,seq))
                        if op==C.JOG: packet[6]=Result.RANGE; packet[7]|=128
                        if op==C.KEEPALIVE:
                            self.poll+=1
                            if self.poll==1: packet[7]|=128
                        packet[63]=crc8(packet[:63]); return gui.decode(packet)
                t=Fake(); c=gui.Controller(t)
                with self.assertRaisesRegex(RuntimeError,'RANGE'): c.start('jog',2)
                self.assertEqual(c.mode,'notification'); self.assertNotIn(C.STOP,t.calls)
                if explicit_stop: c.stop()
                else:
                    c.tick(); self.assertEqual(c.mode,'notification'); c.tick()
                self.assertEqual(t.calls[-1],C.STOP); self.assertIsNone(c.mode)
                self.assertEqual(t.calls.count(C.JOG),1)

    def test_uncertain_jog_is_not_retried(self):
        class Fake:
            def __init__(self): self.calls=[]
            def exchange(self,op,seq,arg=0,token=0):
                self.calls.append(op)
                if op==C.JOG: raise TimeoutError('late acknowledgement')
                return gui.decode(reply(op,seq))
        t=Fake(); c=gui.Controller(t)
        with self.assertRaises(TimeoutError): c.start('jog',1)
        # Worker's fatal-error finally performs STOP, never another movement.
        if c.mode: c.stop()
        self.assertEqual(t.calls,[C.ACQUIRE,C.JOG,C.STOP])


class FocusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Execute the actual Qt event/action methods without emulating Qt rendering.
        tree=ast.parse(Path(gui.__file__).read_text())
        main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
        classes={n.name:n for n in main.body if isinstance(n,ast.ClassDef)}
        class Base:
            def changeEvent(self,event): pass
            def hideEvent(self,event): pass
        class QtCore:
            class QEvent: ActivationChange=1
        namespace={'threading':threading,'Base':Base,'QtCore':QtCore,'struct':struct}
        for name,methods in [('Worker',{'action','release','update_mode'}),('Window',{'changeEvent','hideEvent','render'})]:
            node=classes[name]; node.bases=[ast.Name(id='Base',ctx=ast.Load())]
            node.body=[n for n in node.body if isinstance(n,ast.FunctionDef) and n.name in methods]
            exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),gui.__file__,'exec'),namespace)
        cls.Worker=namespace['Worker']; cls.Window=namespace['Window']
    def test_rejected_jog_release_preserves_notice_and_queued_stop(self):
        w=self.Worker(); w.lock=threading.Lock(); w.pending=w.active=w.held=None
        w.action('jog',2); w.pending=None; w.update_mode('notification'); w.release()
        self.assertIsNone(w.pending); self.assertIsNone(w.held)
        w.action('stop'); self.assertEqual(w.pending,('stop',0))
        # Release/Stop arriving while the request was uncertain is never discarded.
        w.update_mode('notification'); self.assertEqual(w.pending,('stop',0))

    def test_home_availability_reenables_controls_after_wake(self):
        class Widget:
            def isDown(self): return False
            def setEnabled(self,enabled): self.enabled=bool(enabled)
            def setText(self,text): self.text=text
            def clear(self): self.text=''
        window=self.Window()
        window.presets=[Widget() for _ in range(3)]
        window.jogs=[Widget(),Widget()]
        for name in ('stop','reset','height','state','details','fault'):
            setattr(window,name,Widget())
        for home in (False,True):
            packet=bytearray(reply(C.STATUS,1,token=0))
            packet[7]=4|int(home);packet[63]=crc8(packet[:63])
            window.render(gui.decode(packet))
            self.assertTrue(all(b.enabled==home for b in window.presets+window.jogs))
            self.assertTrue(window.stop.enabled)
        packet[46]=1;packet[63]=crc8(packet[:63])
        window.render(gui.decode(packet))
        self.assertIn('under development',window.state.text)

    def test_focus_loss_and_minimise_cancel_only_manual_controls(self):
        for event in ('changeEvent','hideEvent'):
            for mode in ('jog','reset','preset'):
                with self.subTest(event=event,mode=mode):
                    w=self.Worker(); w.lock=threading.Lock(); w.pending=w.active=w.held=None
                    w.action(mode,1)
                    window=self.Window(); window.worker=w; window.isActiveWindow=lambda:False
                    class Event:
                        def type(self): return 1
                    getattr(window,event)(Event())
                    self.assertEqual(w.pending[0],'preset' if mode=='preset' else 'stop')
                    # Also test an already running preset, rather than only a queued press.
                    w.active=mode; w.pending=None; w.held=mode if mode!='preset' else None
                    getattr(window,event)(Event())
                    self.assertEqual(w.pending,None if mode=='preset' else ('stop',0))

if __name__=='__main__': unittest.main()
