#!/usr/bin/env python3
"""DT v1 desktop remote for Linux and Windows. No motion on startup."""
import argparse, glob, os, struct, time, threading
if os.name != "nt":
    import array, fcntl, select, termios, tty
from desk_windows_serial import WindowsTransport, discover_ports as discover_windows_ports
from pathlib import Path
from desk_usb_protocol import Command as C, Result, Decoder, request, decode, crc8

APP_ICON = Path(__file__).resolve().parent / 'assets' / 'desk-controller.png'

class Transport:
    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        try:
            fcntl.ioctl(self.fd, termios.TIOCEXCL)
            tty.setraw(self.fd)
            fcntl.ioctl(self.fd, termios.TIOCMBIS, array.array('i',[termios.TIOCM_DTR]))
            time.sleep(.1)
            termios.tcflush(self.fd, termios.TCIOFLUSH)
            self.decoder = Decoder()
            self.last_reply = 0.0
        except Exception:
            self.close()
            raise
    def exchange(self, cmd, seq, arg=0, token=0):
        if self.last_reply:
            time.sleep(max(0, .010-(time.monotonic()-self.last_reply)))
        deadline = time.monotonic()+.075
        data = request(cmd,seq,arg,token)
        while data:
            if not select.select([], [self.fd], [], max(0,deadline-time.monotonic()))[1]:
                raise TimeoutError('USB write timeout')
            data = data[os.write(self.fd,data):]
        while time.monotonic()<deadline:
            if not select.select([self.fd],[],[],max(0,deadline-time.monotonic()))[0]:
                break
            chunk = os.read(self.fd,4096)
            if not chunk: raise OSError('USB disconnected')
            for r in self.decoder.feed(chunk):
                if r.command == cmd and r.sequence == seq:
                    self.last_reply = time.monotonic()
                    return r
        raise TimeoutError(f'No matching DT reply: {cmd.name}, sequence {seq}')
    def close(self):
        try:
            fcntl.ioctl(self.fd,termios.TIOCMBIC,array.array('i',[termios.TIOCM_DTR]))
        except OSError: pass
        finally: os.close(self.fd)

if os.name == 'nt':
    Transport = WindowsTransport


def discover_ports():
    if os.name == 'nt':
        return discover_windows_ports()
    return sorted(set(glob.glob('/dev/serial/by-id/*Desk*Controller*')
                      + glob.glob('/dev/serial/by-id/*STM32*Virtual*ComPort*')))


class Demo:
    """Synthetic snapshots only; never opens hardware."""
    def __init__(self):
        self.height=8250; self.token=0; self.target=None; self.direction=0
        self.last=time.monotonic()
    def exchange(self,cmd,seq,arg=0,token=0):
        now=time.monotonic()
        if self.direction:
            self.height += round((now-self.last)*300)*self.direction
            if self.target is not None and (self.height-self.target)*self.direction>=0:
                self.height=self.target; self.direction=0
            self.height=max(7000,min(12000,self.height))
            if self.height in (7000,12000): self.direction=0
        self.last=now
        if cmd==C.ACQUIRE: self.token=1
        if cmd==C.STOP: self.token=0; self.direction=0; self.target=None
        if cmd==C.JOG: self.target=None; self.direction=1 if arg==1 else -1
        if cmd==C.PRESET:
            self.target=[7500,9000,11500][arg]
            self.direction=(self.target>self.height)-(self.target<self.height)
        b=bytearray(64); b[:4]=bytes([68,84,1,128|cmd])
        struct.pack_into('<H',b,4,seq); b[7]=5|(2 if self.token else 0)
        struct.pack_into('<iI',b,12,self.height,650 if self.direction else 0)
        b[28]=2 if self.direction>0 else 3 if self.direction<0 else 0
        struct.pack_into('<6H',b,34,self.token,70,120,75,90,115)
        b[63]=crc8(b[:63]); return decode(b)
    def close(self): pass

class Controller:
    """Single transport owner; no queued movement or automatic retry."""
    def __init__(self, transport):
        self.t=transport; self.seq=0; self.token=0; self.mode=None
        self.reply=None; self.target=None
    def send(self,cmd,arg=0):
        self.seq=(self.seq+1)&65535
        r=self.t.exchange(cmd,self.seq,arg,self.token if cmd in (C.JOG,C.PRESET,C.KEEPALIVE,C.RESET) else 0)
        self.reply=r
        return r
    def stop(self):
        self.mode=None; self.target=None
        try: return self.send(C.STOP)
        finally: self.token=0
    def start(self,mode,arg):
        if self.mode: self.stop()
        r=self.send(C.ACQUIRE)
        if r.result!=Result.OK or not r.session:
            raise RuntimeError('Control unavailable: '+r.result.name)
        self.token=r.session
        self.mode=mode
        if mode=='preset': self.target=struct.unpack_from('<H',r.data,40+arg*2)[0]*100
        r=self.send({'jog':C.JOG,'preset':C.PRESET,'reset':C.RESET}[mode],arg)
        if r.result not in ((Result.OK,Result.RESET_WAIT) if mode=='reset' else (Result.OK,)):
            reason=r.result.name
            if (r.result in (Result.RANGE,Result.NOT_READY) and r.flags&128
                    and r.data[28]==0 and not r.data[29] and r.session==self.token):
                # Motion was rejected. Let its board-generated notification finish;
                # STOP would cancel it, including during the silent startup guard.
                self.mode='notification'; self.target=None
            else:
                self.stop()
            raise RuntimeError(reason)
        if mode=='reset' and r.result==Result.OK: self.mode=None; self.token=0
        return r
    def tick(self):
        if not self.mode: return self.send(C.STATUS)
        r=self.send(C.RESET if self.mode=='reset' else C.KEEPALIVE)
        if self.mode=='reset' and r.result==Result.OK:
            self.mode=None; self.token=0; return r
        if r.result not in ((Result.RESET_WAIT,) if self.mode=='reset' else (Result.OK,)) or r.session!=self.token or (r.data[29] and self.mode!='reset'):
            self.mode=None; self.token=0
            return r
        if self.mode in ('preset','notification') and r.data[28]==0 and not r.flags&128:
            return self.stop()
        return r

def main():
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true'); p.add_argument('--port')
    p.add_argument('--smoke-test',action='store_true',help=argparse.SUPPRESS)
    args=p.parse_args()
    if args.smoke_test and not args.demo:
        p.error('--smoke-test requires --demo')
    try:
        from PyQt5 import QtCore,QtGui,QtWidgets
        Signal=QtCore.pyqtSignal
    except ImportError:
        from PySide6 import QtCore,QtGui,QtWidgets
        Signal=QtCore.Signal
    class Worker(QtCore.QThread):
        snapshot=Signal(object); message=Signal(str)
        def __init__(self):
            super().__init__(); self.lock=threading.Lock(); self.pending=None; self.quit_flag=False
            self.held=None; self.active='connecting'
        def action(self,mode,arg=0):
            with self.lock:
                if self.active=='connecting': return
                if mode=='stop':
                    self.held=None; self.pending=('stop',0)
                elif self.pending is None and self.active is None:
                    self.held=mode if mode in ('jog','reset') else None
                    self.pending=(mode,arg)
        def release(self):
            with self.lock:
                if self.held:
                    self.held=None; self.pending=('stop',0)
        def update_mode(self,mode):
            with self.lock:
                self.active=mode
                # A rejected jog never became a held movement. Subsequent release
                # must not erase its notification; an already queued STOP wins.
                if mode=='notification': self.held=None
        def shutdown(self):
            with self.lock:
                self.quit_flag=True; self.held=None
        def disconnect_inputs(self):
            with self.lock:
                self.pending=None; self.held=None; self.active='connecting'
        def run_connected(self,c):
            # Match the proven read-only polling cadence from the first reply.
            time.sleep(.095)
            while True:
                start=time.monotonic()
                with self.lock:
                    if self.quit_flag: return
                    action=self.pending; self.pending=None
                    if action and action[0]!='stop': self.active=action[0]
                try:
                    if action:
                        if action[0]=='stop': r=c.stop()
                        else: r=c.start(*action)
                    else: r=c.tick()
                except RuntimeError as e:
                    self.message.emit(str(e)); r=c.reply
                self.update_mode(c.mode)
                if r: self.snapshot.emit(r)
                # Wake promptly for STOP/release, without flooding the link.
                while time.monotonic()-start<.095:
                    with self.lock:
                        if self.pending or self.quit_flag: break
                    time.sleep(.005)
        def run(self):
            recovered=False
            while True:
                with self.lock:
                    if self.quit_flag: return
                c=None; t=None
                try:
                    if args.demo: t=Demo()
                    else:
                        # Rediscover after unplug/re-enumeration; never choose
                        # arbitrarily when more than one controller is present.
                        candidates=[args.port] if args.port else discover_ports()
                        if len(candidates)!=1:
                            example='COM3' if os.name=='nt' else '/dev/ttyACM0'
                            raise RuntimeError(f'Specify --port {example} (exactly one controller required; {len(candidates)} detected)')
                        t=Transport(candidates[0])
                    c=Controller(t)
                    r=c.tick()  # Reconnection is read-only: no ACQUIRE or replay.
                    if r.result!=Result.OK: raise RuntimeError('STATUS failed')
                    with self.lock:
                        if self.quit_flag: return
                        self.pending=None; self.held=None; self.active=None
                    self.snapshot.emit(r)
                    self.message.emit('SIMULATION' if args.demo else 'Connected (recovered)' if recovered else 'Connected')
                    self.run_connected(c)
                    return
                except Exception as e:
                    # Gate input before notifying Qt; queued presses/releases
                    # from the old connection must not reach a new session.
                    self.disconnect_inputs()
                    self.snapshot.emit(None)
                    self.message.emit('Disconnected; reconnecting: '+str(e))
                finally:
                    self.disconnect_inputs()
                    if c and c.mode:
                        try: c.stop()
                        except Exception: pass
                    if t:
                        try: t.close()
                        except OSError: pass
                recovered=True
                # Retry connection/status only, with promptly cancellable wait.
                retry_at=time.monotonic()+.5
                while time.monotonic()<retry_at:
                    with self.lock:
                        if self.quit_flag: return
                    time.sleep(.025)
    class Window(QtWidgets.QWidget):
        def __init__(self):
            super().__init__(); self.setWindowTitle('Desk Controller'+(' — DEMO' if args.demo else ''))
            self.resize(540,340); self.worker=Worker()
            layout=QtWidgets.QVBoxLayout(self)
            self.connection=QtWidgets.QLabel('Connecting…'); layout.addWidget(self.connection)
            row=QtWidgets.QHBoxLayout(); layout.addLayout(row)
            left=QtWidgets.QVBoxLayout(); right=QtWidgets.QVBoxLayout(); row.addLayout(left,3); row.addLayout(right,1)
            self.height=QtWidgets.QLabel('— cm'); self.height.setStyleSheet('font-size: 42px; font-weight: bold;')
            left.addWidget(self.height); self.state=QtWidgets.QLabel(''); left.addWidget(self.state)
            presets=QtWidgets.QHBoxLayout(); left.addLayout(presets); self.presets=[]
            for i in range(3):
                b=QtWidgets.QPushButton('M'+str(i+1)); b.setMinimumHeight(55)
                b.clicked.connect(lambda checked=False,n=i:self.worker.action('preset',n))
                presets.addWidget(b); self.presets.append(b)
            self.stop=QtWidgets.QPushButton('STOP'); self.stop.setMinimumHeight(48)
            self.stop.setStyleSheet('QPushButton:enabled {background:#a52626;color:white;font-weight:bold}')
            self.stop.clicked.connect(lambda:self.worker.action('stop')); left.addWidget(self.stop)
            self.jogs=[]
            for label,n in [('↑ Raise',1),('↓ Lower',2)]:
                b=QtWidgets.QPushButton(label); b.setMinimumHeight(85)
                b.pressed.connect(lambda n=n:self.worker.action('jog',n)); b.released.connect(self.worker.release)
                right.addWidget(b); self.jogs.append(b)
            self.details=QtWidgets.QLabel(''); layout.addWidget(self.details)
            self.fault=QtWidgets.QLabel(''); self.fault.setWordWrap(True); layout.addWidget(self.fault)
            self.reset=QtWidgets.QPushButton('Hold 3 s to reset fault')
            self.reset.pressed.connect(lambda:self.worker.action('reset')); self.reset.released.connect(self.worker.release)
            layout.addWidget(self.reset)
            self.render(None)
            self.worker.snapshot.connect(self.render); self.worker.message.connect(self.connection.setText)
            self.worker.start()
        def render(self,r):
            enabled=bool(r and r.flags&1 and not r.data[29] and not r.flags&2 and r.data[28]==0)
            for b in self.presets+self.jogs:
                # Keep a held jog enabled so Qt can deliver its release.
                b.setEnabled(enabled or (b in self.jogs and b.isDown() and r is not None and not r.data[29]))
            self.stop.setEnabled(r is not None)
            self.reset.setEnabled(bool(r and r.data[29] and (r.flags&1 or self.reset.isDown())))
            if r is None:
                self.height.setText('— cm'); self.state.setText('No live data'); self.details.clear(); self.fault.clear(); return
            h=r.height_centi_cm
            self.height.setText('— cm' if h is None or h==-2147483648 else f'{h/100:.2f} cm')
            states=['Stopped','Starting','Raising','Lowering','Reversing','Fault','Stopping']
            state=r.data[28]; mode='Timed / estimated (under development)' if r.data[46] else 'Encoder'
            self.state.setText((states[state] if state<len(states) else 'Unknown state')+' · '+mode+(' · uncertain' if r.flags&16 else ''))
            lo,hi,*heights=struct.unpack_from('<5H',r.data,36)
            for i,b in enumerate(self.presets): b.setText(f'M{i+1}\n{heights[i]} cm')
            current='Unavailable' if r.current_ma is None else f'{r.current_ma/1000:.2f} A'
            self.details.setText(f'Motor current: {current}    Limits: {lo}–{hi} cm')
            faults=['No active faults','Command timeout','Clock','Emergency','Overcurrent','Current sense','Encoder','No progress','Wrong direction','Run time','Limit switches']
            f=r.data[29]; self.fault.setText(faults[f] if f<len(faults) else f'Unknown fault {f}')
        def changeEvent(self,event):
            if event.type()==QtCore.QEvent.ActivationChange and not self.isActiveWindow(): self.worker.release()
            super().changeEvent(event)
        def hideEvent(self,event):
            self.worker.release(); super().hideEvent(event)
        def closeEvent(self,event):
            self.worker.shutdown()
            if self.worker.wait(1500): event.accept()
            else: event.ignore()
    app=QtWidgets.QApplication([])
    app.setApplicationName('Desk Controller')
    if os.name != 'nt':
        app.setDesktopFileName('desk-controller')
    app.setWindowIcon(QtGui.QIcon(str(APP_ICON)))
    w=Window(); w.show()
    if args.smoke_test:
        # Run the actual Qt application and synthetic worker, never USB.
        def finish_smoke():
            ok=(not app.windowIcon().isNull() and w.connection.text()=='SIMULATION'
                and w.height.text()=='82.50 cm' and all(b.isEnabled() for b in w.jogs+w.presets))
            closed=w.close()
            app.exit(0 if ok and closed and not w.worker.isRunning() else 1)
        QtCore.QTimer.singleShot(1500,finish_smoke)
    return app.exec() if hasattr(app,'exec') else app.exec_()

if __name__=='__main__': raise SystemExit(main())
