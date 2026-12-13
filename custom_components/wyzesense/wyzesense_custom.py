from builtins import bytes
from builtins import str

import os
import time
import struct
import threading
import datetime
import binascii
import errno

import logging
log = logging.getLogger(__name__)

def bytes_to_hex(s):
    if s:
        return binascii.hexlify(s)
    else:
        return "<None>"

def checksum_from_bytes(s):
    return sum(bytes(s)) & 0xFFFF

TYPE_SYNC   = 0x43
TYPE_ASYNC  = 0x53

def MAKE_CMD(type, cmd):
    return (type << 8) | cmd

class Packet(object):
    _CMD_TIMEOUT = 5

    # Sync packets:
    # Commands initiated from host side
    CMD_GET_ENR               = MAKE_CMD(TYPE_SYNC, 0x02)
    CMD_GET_MAC               = MAKE_CMD(TYPE_SYNC, 0x04)
    CMD_GET_KEY               = MAKE_CMD(TYPE_SYNC, 0x06)
    CMD_INQUIRY               = MAKE_CMD(TYPE_SYNC, 0x27)
    CMD_UPDATE_CC1310         = MAKE_CMD(TYPE_SYNC, 0x12)
    CMD_SET_CH554_UPGRADE     = MAKE_CMD(TYPE_SYNC, 0x0E)

    # Async packets:
    ASYNC_ACK                 = MAKE_CMD(TYPE_ASYNC, 0xFF)

    # Commands initiated from dongle side
    CMD_FINISH_AUTH           = MAKE_CMD(TYPE_ASYNC, 0x14)
    CMD_GET_DONGLE_VERSION    = MAKE_CMD(TYPE_ASYNC, 0x16)
    CMD_START_STOP_SCAN       = MAKE_CMD(TYPE_ASYNC, 0x1C)
    CMD_GET_SENSOR_R1         = MAKE_CMD(TYPE_ASYNC, 0x21)
    CMD_VERIFY_SENSOR         = MAKE_CMD(TYPE_ASYNC, 0x23)
    CMD_DEL_SENSOR            = MAKE_CMD(TYPE_ASYNC, 0x25)
    CMD_GET_SENSOR_COUNT      = MAKE_CMD(TYPE_ASYNC, 0x2E)
    CMD_GET_SENSOR_LIST       = MAKE_CMD(TYPE_ASYNC, 0x30)

    # Notifications initiated from dongle side
    NOTIFY_SENSOR_ALARM       = MAKE_CMD(TYPE_ASYNC, 0x19)
    NOTIFY_SENSOR_SCAN        = MAKE_CMD(TYPE_ASYNC, 0x20)
    NOTIFY_SYNC_TIME          = MAKE_CMD(TYPE_ASYNC, 0x32)
    NOTIFY_EVENT_LOG          = MAKE_CMD(TYPE_ASYNC, 0x35)

    def __init__(self, cmd, payload = bytes()):
        self._cmd = cmd
        if self._cmd == self.ASYNC_ACK:
            assert isinstance(payload, int)
        else:
            assert isinstance(payload, bytes)
        self._payload = payload

    def __str__(self):
        if self._cmd == self.ASYNC_ACK:
            return "Packet: Cmd=%04X, Payload=ACK(%04X)" % (self._cmd, self._payload)
        else:
            return "Packet: Cmd=%04X, Payload=%s" % (self._cmd, bytes_to_hex(self._payload))

    @property
    def Length(self):
        if self._cmd == self.ASYNC_ACK:
            return 7
        else:
            return len(self._payload) + 7

    @property
    def Cmd(self):
        return self._cmd
    
    @property
    def Payload(self):
        return self._payload

    def Send(self, fd):
        pkt = bytes()
        
        pkt += struct.pack(">HB", 0xAA55, self._cmd >> 8)
        if self._cmd == self.ASYNC_ACK:
            pkt += struct.pack("BB", (self._payload & 0xFF), self._cmd & 0xFF)
        else:
            pkt += struct.pack("BB", len(self._payload) + 3, self._cmd & 0xFF)
            if self._payload:
                pkt += self._payload

        checksum = checksum_from_bytes(pkt)
        pkt += struct.pack(">H", checksum)
        log.debug("Sending: %s", bytes_to_hex(pkt))
        ss = os.write(fd, pkt)
        assert ss == len(pkt)

    @classmethod
    def Parse(cls, s):
        assert isinstance(s, bytes)

        if len(s) < 5:
            log.error("Invalid packet: %s", bytes_to_hex(s))
            log.error("Invalid packet length: %d", len(s))
            return None

        magic, cmd_type, b2, cmd_id = struct.unpack_from(">HBBB", s)
        if magic != 0x55AA and magic != 0xAA55:
            log.error("Invalid packet: %s", bytes_to_hex(s))
            log.error("Invalid packet magic: %4X", magic)
            return None

        cmd = MAKE_CMD(cmd_type, cmd_id)
        if cmd == cls.ASYNC_ACK:
            assert len(s) >= 7
            s = s[:7]
            payload = MAKE_CMD(cmd_type, b2)
        elif len(s) >= b2 + 4:
            s = s[: b2 + 4]
            payload = s[5:-2]
        else:
            log.error("Invalid packet: %s", bytes_to_hex(s))
            return None

        cs_remote = (s[-2] << 8) | s[-1]
        cs_local = checksum_from_bytes(s[:-2])
        if cs_remote != cs_local:
            log.error("Invalid packet: %s", bytes_to_hex(s))
            log.error("Mismatched checksum, remote=%04X, local=%04X", cs_remote, cs_local)
            return None

        return cls(cmd, payload)

    @classmethod
    def GetVersion(cls):
        return cls(cls.CMD_GET_DONGLE_VERSION)
    
    @classmethod
    def Inquiry(cls):
        return cls(cls.CMD_INQUIRY)
    
    @classmethod
    def GetEnr(cls, r):
        assert isinstance(r, bytes)
        assert len(r) == 16
        return cls(cls.CMD_GET_ENR, r)

    @classmethod
    def GetMAC(cls):
        return cls(cls.CMD_GET_MAC)
        
    @classmethod
    def GetKey(cls):
        return cls(cls.CMD_GET_KEY)

    @classmethod
    def EnableScan(cls):
        return cls(cls.CMD_START_STOP_SCAN, b"\x01")

    @classmethod
    def DisableScan(cls):
        return cls(cls.CMD_START_STOP_SCAN, b"\x00")

    @classmethod
    def GetSensorCount(cls):
        return cls(cls.CMD_GET_SENSOR_COUNT)

    @classmethod
    def GetSensorList(cls, count):
        assert count <= 0xFF
        return cls(cls.CMD_GET_SENSOR_LIST, struct.pack("B", count))

    @classmethod
    def FinishAuth(cls):
        return cls(cls.CMD_FINISH_AUTH, b"\xFF")

    @classmethod
    def DelSensor(cls, mac):
        assert isinstance(mac, str)
        assert len(mac) == 8
        return cls(cls.CMD_DEL_SENSOR, mac.encode('latin-1'))
    
    @classmethod
    def GetSensorR1(cls, mac, r):
        assert isinstance(r, bytes)
        assert len(r) == 16
        assert isinstance(mac, str)
        assert len(mac) == 8
        return cls(cls.CMD_GET_SENSOR_R1, mac.encode('latin-1') + r)

    @classmethod
    def VerifySensor(cls, mac):
        assert isinstance(mac, str)
        assert len(mac) == 8
        return cls(cls.CMD_VERIFY_SENSOR, mac.encode('latin-1') + b"\xFF\x04")

    @classmethod
    def UpdateCC1310(cls):
        return cls(cls.CMD_UPDATE_CC1310)

    @classmethod
    def Ch554Upgrade(cls):
        return cls(cls.CMD_SET_CH554_UPGRADE)

    @classmethod
    def SyncTimeAck(cls):
        return cls(cls.NOTIFY_SYNC_TIME + 1, struct.pack(">Q", int(time.time() * 1000)))

    @classmethod
    def AsyncAck(cls, cmd):
        assert (cmd >> 0x8) == TYPE_ASYNC
        return cls(cls.ASYNC_ACK, cmd)

SENSOR_SWITCH    = 0x01
SENSOR_MOTION    = 0x02
SENSOR_LEAK      = 0x03
SENSOR_SWITCH_V2 = 0x0E
SENSOR_MOTION_V2 = 0x0F

EVENT_HEARTBEAT  = 0xA1
EVENT_ALARM      = 0xA2

class SensorEvent(object):
    def __init__(self, mac, timestamp, event_type, sensor_type=None, state=None, battery=None, signal=None, raw=b""):
        self.MAC = mac
        self.Timestamp = timestamp
        self.Type = event_type
        self.SensorType = sensor_type
        self.State = state
        self.Battery = battery
        self.Signal = signal
        self.Raw = raw

    def __str__(self):
        return "[%s][%s] %s: sensor_type=%s, state=%s, battery=%s, signal=%s, raw=%s" % (
            self.Timestamp, self.MAC, self.Type, self.SensorType, self.State,
            self.Battery, self.Signal, bytes_to_hex(self.Raw))

class Dongle(object):
    _CMD_TIMEOUT = 5

    class CmdContext(object):
        def __init__(self, **kwargs):
            for key in kwargs:
                setattr(self, key, kwargs[key])

    def _OnSensorAlarm(self, pkt):
        if len(pkt.Payload) < 18:
            log.info("Unknown alarm packet: %s", bytes_to_hex(pkt.Payload))
            return

        timestamp, event_type, sensor_mac = struct.unpack_from(">QB8s", pkt.Payload)
        timestamp = datetime.datetime.fromtimestamp(timestamp/1000.0)
        sensor_mac = sensor_mac.decode('latin-1')
        data = pkt.Payload[17:]
        if event_type in (EVENT_ALARM, EVENT_HEARTBEAT) and len(data) >= 9:
            is_alarm = event_type == EVENT_ALARM
            e = SensorEvent(
                sensor_mac, timestamp, "state" if is_alarm else "status",
                sensor_type=data[0],
                state=data[5] == 1 if is_alarm else None,
                battery=data[2],
                signal=-data[8],
                raw=data)
        else:
            e = SensorEvent(sensor_mac, timestamp, "raw_%02X" % event_type, raw=data)

        self.__on_event(self, e)

    def _OnSyncTime(self, pkt):
        self._SendPacket(Packet.SyncTimeAck())

    def _OnEventLog(self, pkt):
        assert len(pkt.Payload) >= 9
        ts, msg_len = struct.unpack_from(">QB", pkt.Payload)
        # assert msg_len + 8 == len(pkt.Payload)
        tm = datetime.datetime.fromtimestamp(ts/1000.0)
        msg = pkt.Payload[9:]
        log.info("LOG: time=%s, data=%s", tm.isoformat(), bytes_to_hex(msg))

    def __init__(self, device, event_handler, disconnect_handler=None):
        self.__lock = threading.Lock()
        self.__cmd_lock = threading.RLock()
        self.__scan_event = None
        self.__on_disconnect = disconnect_handler
        self.__device = device
        self.__fd = os.open(device, os.O_RDWR | os.O_NONBLOCK)
        self.__sensors = {}
        self.__exit_event = threading.Event()
        self.__thread = threading.Thread(target=self._Worker, name="wyzesense", daemon=True)
        self.__on_event = event_handler

        self.__handlers = {
            Packet.NOTIFY_SYNC_TIME: self._OnSyncTime,
            Packet.NOTIFY_SENSOR_ALARM:  self._OnSensorAlarm,
            Packet.NOTIFY_EVENT_LOG: self._OnEventLog,
        }

        self._Start()

    def _ReadRawHID(self):
        try:
            s = os.read(self.__fd, 0x40)
        except OSError as e:
            if e.errno == errno.EWOULDBLOCK:
                return b""
            else:
                raise e

        if not s:
            if not os.path.exists(self.__device):
                raise OSError(errno.EIO, "The dongle was unplugged")
            log.info("Nothing read")
            return b""

        s = bytes(s)
        length = s[0]
        assert length > 0
        if length > 0x3F:
            length = 0x3F

        #log.debug("Raw HID packet: %s", bytes_to_hex(s))
        assert len(s) >= length + 1
        return s[1: 1 + length]

    def _SetHandler(self, cmd, handler):
        with self.__lock:
            oldHandler = self.__handlers.pop(cmd, None)
            if handler:
                self.__handlers[cmd] = handler
        return oldHandler

    def _SendPacket(self, pkt):
        log.debug("===> Sending: %s", str(pkt))
        pkt.Send(self.__fd)

    def _DefaultHandler(self, pkt):
        pass

    def _HandlePacket(self, pkt):
        log.debug("<=== Received: %s", str(pkt))
        with self.__lock:
            handler = self.__handlers.get(pkt.Cmd, self._DefaultHandler)
        
        if (pkt.Cmd >> 8) == TYPE_ASYNC and pkt.Cmd != Packet.ASYNC_ACK:
            #log.info("Sending ACK packet for cmd %04X", pkt.Cmd)
            self._SendPacket(Packet.AsyncAck(pkt.Cmd))
        handler(pkt)

    def _Worker(self):
        while not self.__exit_event.is_set(): #Watchdog
            try:
                s = b""
                while not self.__exit_event.is_set():
                    s += self._ReadRawHID()
                    #if s:
                    #    log.info("Incoming buffer: %s", bytes_to_hex(s))
                    start = s.find(b"\x55\xAA")
                    if start == -1:
                        time.sleep(0.1)
                        continue

                    s = s[start:]
                    log.debug("Trying to parse: %s", bytes_to_hex(s))
                    pkt = Packet.Parse(s)
                    if not pkt:
                        s = s[2:]
                        continue

                    log.debug("Received: %s", bytes_to_hex(s[:pkt.Length]))
                    s = s[pkt.Length:]
                    self._HandlePacket(pkt)
            except OSError as e:
                if not self.__exit_event.is_set():
                    log.warning("Lost connection to the dongle: %s", e)
                    self.__exit_event.set()
                    self.StopScan()
                    if self.__on_disconnect:
                        self.__on_disconnect(self, e)
                break
            except Exception:
                log.exception("Ignoring non-OSError in worker thread. Please share the error logs with the developers.")

    def _DoCommand(self, pkt, handler, timeout=_CMD_TIMEOUT):
        if self.__exit_event.is_set():
            raise ConnectionError("Dongle is disconnected")
        with self.__cmd_lock:
            e = threading.Event()
            oldHandler = self._SetHandler(pkt.Cmd + 1, lambda pkt: handler(pkt, e))
            try:
                self._SendPacket(pkt)
                result = e.wait(timeout)
            finally:
                self._SetHandler(pkt.Cmd + 1, oldHandler)

        if not result:
            raise TimeoutError("Command %04X timed out" % pkt.Cmd)

    def _DoSimpleCommand(self, pkt, timeout=_CMD_TIMEOUT):
        ctx = self.CmdContext(result = None)

        def cmd_handler(pkt, e):
            ctx.result = pkt
            e.set()

        self._DoCommand(pkt, cmd_handler, timeout)
        return ctx.result

    def _Inquiry(self):
        log.debug("Start Inquiry...")
        resp = self._DoSimpleCommand(Packet.Inquiry())

        assert len(resp.Payload) == 1
        result = resp.Payload[0]
        log.debug("Inquiry returns %d", result)

        assert result == 1, "Inquiry failed, result=%d" % result

    def _GetEnr(self, r):
        log.debug("Start GetEnr...")
        assert len(r) == 4
        assert all(isinstance(x,  int) for x in r)
        r_string = bytes(struct.pack("<LLLL", *r))

        resp = self._DoSimpleCommand(Packet.GetEnr(r_string))
        assert len(resp.Payload) == 16
        log.debug("GetEnr returns %s", bytes_to_hex(resp.Payload))
        return resp.Payload

    def _GetMac(self):
        log.debug("Start GetMAC...")
        resp = self._DoSimpleCommand(Packet.GetMAC())
        assert len(resp.Payload) == 8
        mac = resp.Payload.decode('latin-1')
        log.debug("GetMAC returns %s", mac)
        return mac
    
    def _GetKey(self):
        log.debug("Start GetKey...")
        resp = self._DoSimpleCommand(Packet.GetKey())
        assert len(resp.Payload) == 16
        log.debug("GetKey returns %s", resp.Payload)
        return resp.Payload
    
    def _GetVersion(self):
        log.debug("Start GetVersion...")
        resp = self._DoSimpleCommand(Packet.GetVersion())
        version = resp.Payload.decode('latin-1')
        log.debug("GetVersion returns %s", version)
        return version

    def _GetSensorR1(self, mac, r1):
        log.debug("Start GetSensorR1...")
        resp = self._DoSimpleCommand(Packet.GetSensorR1(mac, r1))
        return resp.Payload

    def _EnableScan(self):
        log.debug("Start EnableScan...")
        resp = self._DoSimpleCommand(Packet.EnableScan())
        assert len(resp.Payload) == 1
        result = resp.Payload[0]
        assert result == 0x01, "EnableScan failed, result=%d"

    def _DisableScan(self):
        log.debug("Start DisableScan...")
        resp = self._DoSimpleCommand(Packet.DisableScan())
        assert len(resp.Payload) == 1
        result = resp.Payload[0]
        assert result == 0x01, "DisableScan failed, result=%d"

    def _GetSensors(self):
        log.debug("Start GetSensors...")

        resp = self._DoSimpleCommand(Packet.GetSensorCount())
        assert len(resp.Payload) == 1
        count = resp.Payload[0]

        ctx = self.CmdContext(count=count, index=0, sensors=[])
        if count > 0:
            log.debug("%d sensors reported, waiting for each one to report...", count)

            def cmd_handler(pkt, e):
                assert len(pkt.Payload) == 8
                mac = pkt.Payload.decode('latin-1')
                log.debug("Sensor %d/%d, MAC:%s", ctx.index + 1, ctx.count, mac)

                ctx.sensors.append(mac)
                ctx.index += 1
                if ctx.index == ctx.count:
                    e.set()

            self._DoCommand(Packet.GetSensorList(count), cmd_handler, timeout=self._CMD_TIMEOUT * count)
        else:
            log.debug("No sensors bond yet...")
        return ctx.sensors

    def _FinishAuth(self):
        resp = self._DoSimpleCommand(Packet.FinishAuth())
        assert len(resp.Payload) == 0

    def _Start(self):
        self.__thread.start()

        try:
            self._Inquiry()

            # self.ENR = self._GetEnr([0x30303030] * 4)
            # self.MAC = self._GetMac()
            # log.debug("Dongle MAC is [%s]", self.MAC)

            # self.Version = self._GetVersion()
            # log.debug("Dongle version: %s", self.Version)

            self._FinishAuth()
        except BaseException:
            self.Stop()
            raise

    @property
    def Connected(self):
        return not self.__exit_event.is_set()

    def List(self):
        sensors = self._GetSensors()
        for x in sensors:
            log.debug("Sensor found: %s", x)

        return sensors

    def Stop(self, timeout=_CMD_TIMEOUT):
        self.__exit_event.set()
        self.StopScan()
        if self.__thread.is_alive() and self.__thread is not threading.current_thread():
            self.__thread.join(timeout)
        fd, self.__fd = self.__fd, None
        if fd is not None:
            os.close(fd)

    def StopScan(self):
        evt = self.__scan_event
        if evt:
            evt.set()

    def Scan(self, timeout=60):
        log.debug("Start Scan...")

        ctx = self.CmdContext(evt=threading.Event(), result=None)
        def scan_handler(pkt):
            assert len(pkt.Payload) == 11
            if pkt.Payload[1:9] == b"\xff" * 8:
                log.warning("Ignoring a sensor that reported an invalid MAC")
                return
            ctx.result = (pkt.Payload[1:9].decode('latin-1'), pkt.Payload[9], pkt.Payload[10])
            ctx.evt.set()

        self.__scan_event = ctx.evt
        old_handler = self._SetHandler(Packet.NOTIFY_SENSOR_SCAN, scan_handler)
        try:
            self._DoSimpleCommand(Packet.EnableScan())

            ctx.evt.wait(timeout)
            if ctx.result:
                s_mac, s_type, s_ver = ctx.result
                log.debug("Sensor found: mac=[%s], type=%d, version=%d", s_mac, s_type, s_ver)
                r1 = self._GetSensorR1(s_mac, b'Ok5HPNQ4lf77u754')
                log.debug("Sensor R1: %r", bytes_to_hex(r1))
            else:
                log.debug("No sensor discovered")

            self._DoSimpleCommand(Packet.DisableScan())
        finally:
            self.__scan_event = None
            self._SetHandler(Packet.NOTIFY_SENSOR_SCAN, old_handler)
        if ctx.result:
            s_mac, s_type, s_ver = ctx.result
            self._DoSimpleCommand(Packet.VerifySensor(s_mac))
        return ctx.result

    def Delete(self, mac):
        resp = self._DoSimpleCommand(Packet.DelSensor(str(mac)))
        log.debug("CmdDelSensor returns %s", bytes_to_hex(resp.Payload))
        assert len(resp.Payload) == 9
        ack_mac = resp.Payload[:8].decode('latin-1')
        ack_code = resp.Payload[8]
        assert ack_code == 0xFF, "CmdDelSensor: Unexpected ACK code: 0x%02X" % ack_code
        assert ack_mac == mac, "CmdDelSensor: MAC mismatch, requested:%s, returned:%s" % (mac, ack_mac)
        log.debug("CmdDelSensor: %s deleted", mac)


def Open(device, event_handler, disconnect_handler=None):
    return Dongle(device, event_handler, disconnect_handler)


def FindDongles():
    base = "/sys/class/hidraw"
    try:
        names = sorted(os.listdir(base))
    except OSError:
        return []
    paths = {name: os.path.realpath(os.path.join(base, name)).lower() for name in names}
    return ["/dev/" + name for name, path in paths.items() if "e024" in path and "1a86" in path]
