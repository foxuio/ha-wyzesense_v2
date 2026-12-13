from __future__ import annotations

import os
import select
import struct
import threading
import time
import tty

SYNC, ASYNC = 0x43, 0x53


class FakeDongle:
    def __init__(self, macs=()) -> None:
        self.paired = list(macs)
        self.scanning = False
        self.fail_delete = False
        self.commands = []
        self._master, slave = os.openpty()
        tty.setraw(self._master)
        tty.setraw(slave)
        self.path = os.ttyname(slave)
        self._slave = slave
        self._closed = False
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def unplug(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._thread.join()
        os.close(self._slave)
        os.close(self._master)

    def _send(self, kind: int, cmd: int, payload: bytes = b"") -> None:
        packet = struct.pack(">HBBB", 0x55AA, kind, len(payload) + 3, cmd) + payload
        packet += struct.pack(">H", sum(packet) & 0xFFFF)
        os.write(self._master, (bytes([len(packet)]) + packet).ljust(64, b"\0"))

    def event(self, mac, kind=0x01, on=False, battery=96, signal=60, event=0xA2):
        data = struct.pack(">BBBBBBHB", kind, 25, battery, 0, 0, on, 7, signal)
        stamp = int(time.time() * 1000)
        self._send(ASYNC, 0x19, struct.pack(">QB", stamp, event) + mac.encode("latin-1") + data)

    def press_reset(self, mac, kind=0x01) -> None:
        self._send(ASYNC, 0x20, b"\0" + mac.encode("latin-1") + bytes([kind, 1]))

    def _run(self) -> None:
        buffer = b""
        while not self._closed:
            if not select.select([self._master], [], [], 0.05)[0]:
                continue
            buffer += os.read(self._master, 256)
            while len(buffer) >= 7:
                kind, length, cmd = buffer[2:5]
                size = 7 if cmd == 0xFF else length + 4
                if len(buffer) < size:
                    break
                payload, buffer = buffer[5 : size - 2], buffer[size:]
                if cmd != 0xFF:
                    self._reply(kind, cmd, payload)

    def _reply(self, kind: int, cmd: int, payload: bytes) -> None:
        self.commands.append(cmd)
        if (kind, cmd) == (SYNC, 0x27):
            self._send(kind, 0x28, b"\1")
        elif (kind, cmd) == (SYNC, 0x04):
            self._send(kind, 0x05, b"77D0NGLE")
        elif cmd == 0x16:
            self._send(kind, 0x17, b"0.0.0.47")
        elif cmd == 0x14:
            self._send(kind, 0x15)
        elif cmd == 0x1C:
            self.scanning = payload == b"\1"
            self._send(kind, 0x1D, b"\1")
        elif cmd == 0x21:
            self._send(kind, 0x22, bytes(16))
        elif cmd == 0x23:
            self.paired.append(payload[:8].decode("latin-1"))
            self._send(kind, 0x24, payload[:8])
        elif cmd == 0x2E:
            self._send(kind, 0x2F, bytes([len(self.paired)]))
        elif cmd == 0x30:
            for mac in self.paired:
                self._send(kind, 0x31, mac.encode("latin-1"))
        elif cmd == 0x25:
            mac = payload.decode("latin-1")
            ok = mac in self.paired and not self.fail_delete
            if ok:
                self.paired.remove(mac)
            self._send(kind, 0x26, payload + (b"\xff" if ok else b"\0"))
