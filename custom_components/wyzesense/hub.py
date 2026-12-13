from __future__ import annotations

import asyncio
from collections import deque
from dataclasses import asdict, dataclass, fields
import logging
import time
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_DEVICE
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.storage import Store
from homeassistant.util.hass_dict import HassKey

from . import wyzesense_custom as driver
from .const import (
    DEVICE_AUTO,
    DOMAIN,
    SCAN_TIMEOUT,
    SIGNAL_NEW_SENSOR,
    SIGNAL_UPDATE,
)

_LOGGER = logging.getLogger(__name__)

DATA_HUB: HassKey[WyzeSenseHub] = HassKey(DOMAIN)

STORAGE_VERSION = 1
STORAGE_KEY = f"{DOMAIN}.sensors"
LEGACY_STORAGE_KEY = DOMAIN
SAVE_DELAY = 30

RETRY_MIN = 10
RETRY_MAX = 300

HOUR = 3600
SENSOR_TYPES = {
    driver.SENSOR_SWITCH: ("Contact Sensor", "V1", "door", 8 * HOUR, 2.4, 32),
    driver.SENSOR_MOTION: ("Motion Sensor", "V1", "motion", 8 * HOUR, 2.4, 32),
    driver.SENSOR_LEAK: ("Leak Sensor", "V2", "moisture", 4 * HOUR, 2.4, 32),
    driver.SENSOR_SWITCH_V2: ("Contact Sensor", "V2", "door", 4 * HOUR, 1.8, 16),
    driver.SENSOR_MOTION_V2: ("Motion Sensor", "V2", "motion", 4 * HOUR, 2.4, 32),
}
UNKNOWN_TYPE = ("Sensor", None, None, 8 * HOUR, 2.4, 32)
FULL_BATTERY_VOLTS = 3.2


@callback
def async_find_device(
    hass: HomeAssistant, entry: ConfigEntry, identifier: tuple[str, str]
) -> dr.DeviceEntry | None:
    for device in dr.async_entries_for_config_entry(
        dr.async_get(hass), entry.entry_id
    ):
        if identifier in device.identifiers:
            return device
    return None


class HubError(HomeAssistantError):
    def __init__(self, code: str, **placeholders: str) -> None:
        super().__init__(
            code,
            translation_domain=DOMAIN,
            translation_key=code,
            translation_placeholders=placeholders,
        )
        self.code = code


def printable_mac(mac: str) -> str:
    if mac.isascii() and mac.isprintable():
        return mac
    return mac.encode("latin-1", "replace").hex().upper()


@dataclass
class Sensor:
    mac: str
    type_id: int | None = None
    custom_class: str | None = None
    legacy_class: str | None = None
    is_on: bool | None = None
    battery_raw: int | None = None
    signal: int | None = None
    last_seen: float | None = None

    @property
    def _type(self) -> tuple:
        return SENSOR_TYPES.get(self.type_id, UNKNOWN_TYPE)

    @property
    def label(self) -> str:
        return printable_mac(self.mac)

    @property
    def model(self) -> str:
        return self._type[0]

    @property
    def hw_version(self) -> str | None:
        return self._type[1]

    @property
    def device_class(self) -> str | None:
        return self.custom_class or self._type[2] or self.legacy_class

    @property
    def offline_after(self) -> int:
        return self._type[3]

    @property
    def battery(self) -> int | None:
        if self.battery_raw is None:
            return None
        empty, full = self._type[4], FULL_BATTERY_VOLTS
        volts = self.battery_raw / self._type[5]
        return round(max(0.0, min(1.0, (volts - empty) / (full - empty))) * 100)


SENSOR_FIELDS = {field.name for field in fields(Sensor)}


class WyzeSenseHub:
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        self.device_id: str | None = None
        self.sensors: dict[str, Sensor] = {}
        self.error: str | None = None
        self.device_path: str | None = None
        self.scan: dict[str, Any] = {"active": False, "result": None}
        self.events: deque[dict[str, Any]] = deque(maxlen=50)
        self._dongle: driver.Dongle | None = None
        self._legacy_entities: dict[str, str] = {}
        self._stopping = False
        self._wake = asyncio.Event()
        self._lock = asyncio.Lock()
        self._scan_task: asyncio.Task | None = None
        self._runner: asyncio.Task | None = None
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)

    @property
    def connected(self) -> bool:
        return self._dongle is not None and self._dongle.Connected

    @property
    def identifier(self) -> tuple[str, str]:
        return (DOMAIN, self.entry.entry_id)

    async def async_setup(self) -> None:
        await self._async_load()
        device = dr.async_get(self.hass).async_get_or_create(
            config_entry_id=self.entry.entry_id,
            identifiers={self.identifier},
            manufacturer="Wyze",
            model="Sense Bridge",
            name="WyzeSense Bridge",
        )
        self.device_id = device.id
        await self._async_connect()
        self._runner = self.entry.async_create_background_task(
            self.hass, self._async_keep_connected(), "wyzesense connection"
        )

    async def async_stop(self) -> None:
        self._stopping = True
        if self._runner:
            self._runner.cancel()
        await self._async_release()
        if self._scan_task and not self._scan_task.done():
            await asyncio.wait([self._scan_task])
        await self._store.async_save(self._data_to_save())

    async def _async_load(self) -> None:
        if (data := await self._store.async_load()) is not None:
            for item in data["sensors"]:
                known = {k: v for k, v in item.items() if k in SENSOR_FIELDS}
                self.sensors[known["mac"]] = Sensor(**known)
            return

        legacy = await Store(self.hass, 1, LEGACY_STORAGE_KEY).async_load()
        macs = {mac for mac in legacy or [] if isinstance(mac, str) and len(mac) == 8}
        self._legacy_entities = {
            entity.entity_id: entity.unique_id
            for entity in er.async_get(self.hass).entities.values()
            if entity.platform == DOMAIN
            and entity.domain == "binary_sensor"
            and entity.config_entry_id is None
            and len(entity.unique_id) == 8
        }
        macs.update(self._legacy_entities.values())
        self.sensors = {mac: Sensor(mac) for mac in sorted(macs)}
        if macs:
            _LOGGER.info("Imported %d sensors from a previous version", len(macs))
        await self._store.async_save(self._data_to_save())

    @callback
    def async_adopt_legacy_names(self) -> None:
        devices = dr.async_get(self.hass)
        entities = er.async_get(self.hass)
        for entity_id, mac in self._legacy_entities.items():
            entity = entities.async_get(entity_id)
            device = self._find_device(mac)
            if not entity or not device or not (entity.name or entity.area_id):
                continue
            devices.async_update_device(
                device.id,
                name_by_user=device.name_by_user or entity.name,
                area_id=device.area_id or entity.area_id,
            )
            entities.async_update_entity(entity_id, name=None, area_id=None)
        self._legacy_entities = {}

    @callback
    def _data_to_save(self) -> dict[str, Any]:
        return {"sensors": [asdict(sensor) for sensor in self.sensors.values()]}

    @callback
    def async_notify(self) -> None:
        async_dispatcher_send(self.hass, SIGNAL_UPDATE)

    def _open(self) -> driver.Dongle:
        path = self.entry.data[CONF_DEVICE]
        if path.lower() == DEVICE_AUTO:
            found = driver.FindDongles()
            if not found:
                raise FileNotFoundError("No WyzeSense dongle found")
            path = found[0]
        self.device_path = path

        call = self.hass.loop.call_soon_threadsafe
        dongle = driver.Open(
            path,
            lambda _dongle, event: call(self._handle_event, event),
            lambda _dongle, _err: call(self._handle_disconnect),
        )
        if self._stopping:
            dongle.Stop()
            raise ConnectionError("Stopped while connecting")
        return dongle

    async def _async_connect(self) -> None:
        try:
            self._dongle = await self.hass.async_add_executor_job(self._open)
        except Exception as err:
            message = str(err) or type(err).__name__
            if message != self.error:
                _LOGGER.warning("Cannot connect to the WyzeSense dongle: %s", message)
            self.error = message
            self.async_notify()
            return

        _LOGGER.info("Connected to the WyzeSense dongle at %s", self.device_path)
        self.error = None
        self.async_notify()

    async def _async_keep_connected(self) -> None:
        delay = RETRY_MIN
        while True:
            if self.connected:
                delay = RETRY_MIN
                await self._wake.wait()
                self._wake.clear()
                continue
            try:
                async with asyncio.timeout(delay):
                    await self._wake.wait()
            except TimeoutError:
                delay = min(delay * 2, RETRY_MAX)
            self._wake.clear()
            async with self._lock:
                if not self.connected:
                    await self._async_release()
                    await self._async_connect()

    async def _async_release(self) -> None:
        dongle, self._dongle = self._dongle, None
        if dongle:
            await self.hass.async_add_executor_job(dongle.Stop)

    @callback
    def _handle_disconnect(self) -> None:
        if self._stopping:
            return
        self.error = "disconnected"
        self.async_notify()
        self._wake.set()

    async def async_reconnect(self) -> None:
        if self.scan["active"]:
            raise HubError("scan_in_progress")
        async with self._lock:
            await self._async_release()
            self.async_notify()
            await self._async_connect()
        self._wake.set()

    def _require_dongle(self) -> driver.Dongle:
        if not self.connected:
            raise HubError("not_connected")
        return self._dongle

    @callback
    def _find_device(self, mac: str) -> dr.DeviceEntry | None:
        return async_find_device(self.hass, self.entry, (DOMAIN, mac))

    @callback
    def _add_sensor(self, sensor: Sensor) -> None:
        self.sensors[sensor.mac] = sensor
        self._store.async_delay_save(self._data_to_save, 1)
        async_dispatcher_send(self.hass, SIGNAL_NEW_SENSOR, sensor)

    @callback
    def _handle_event(self, event: driver.SensorEvent) -> None:
        if self._stopping:
            return
        _LOGGER.debug("%s", event)
        sensor = self.sensors.get(event.MAC)
        is_new = sensor is None
        if sensor is None:
            if event.Type not in ("state", "status"):
                return
            sensor = Sensor(event.MAC)

        sensor.last_seen = time.time()
        if event.SensorType is not None:
            self._set_type(sensor, event.SensorType)
            sensor.battery_raw = event.Battery
            sensor.signal = event.Signal
        if event.State is not None:
            sensor.is_on = event.State
            self.events.appendleft(
                {"mac": sensor.mac, "is_on": event.State, "time": sensor.last_seen}
            )

        if is_new:
            self._add_sensor(sensor)
        else:
            self._store.async_delay_save(self._data_to_save, SAVE_DELAY)
        self.async_notify()

    @callback
    def _set_type(self, sensor: Sensor, type_id: int) -> None:
        if sensor.type_id == type_id:
            return
        sensor.type_id = type_id
        if device := self._find_device(sensor.mac):
            dr.async_get(self.hass).async_update_device(
                device.id, model=sensor.model, hw_version=sensor.hw_version
            )

    @callback
    def async_set_class(self, mac: str, device_class: str | None) -> None:
        if (sensor := self.sensors.get(mac)) is None:
            raise HubError("unknown_sensor", mac=printable_mac(mac))
        sensor.custom_class = device_class
        self._store.async_delay_save(self._data_to_save, 1)
        self.async_notify()

    async def async_remove(
        self, mac: str, force: bool = False, remove_device: bool = True
    ) -> None:
        if mac not in self.sensors:
            raise HubError("unknown_sensor", mac=printable_mac(mac))
        if self.scan["active"]:
            raise HubError("scan_in_progress")

        async with self._lock:
            try:
                await self._async_unpair(mac)
            except HubError as err:
                if not force:
                    raise
                _LOGGER.warning(
                    "Sensor forgotten without unpairing it: %s, %r",
                    err.code,
                    err.__cause__,
                )

            self.sensors.pop(mac, None)
            await self._store.async_save(self._data_to_save())

        if remove_device and (device := self._find_device(mac)):
            dr.async_get(self.hass).async_remove_device(device.id)
        self.async_notify()

    async def _async_unpair(self, mac: str) -> None:
        dongle = self._require_dongle()
        run = self.hass.async_add_executor_job
        try:
            await run(dongle.Delete, mac)
        except Exception as err:
            try:
                if mac not in await run(dongle.List):
                    return
            except Exception:
                _LOGGER.debug("The dongle did not list its sensors either")
            raise HubError(
                "delete_failed", error=str(err) or type(err).__name__
            ) from err

    @callback
    def async_start_scan(self) -> asyncio.Task:
        dongle = self._require_dongle()
        if self.scan["active"]:
            raise HubError("scan_in_progress")
        self.scan = {
            "active": True,
            "ends": time.time() + SCAN_TIMEOUT,
            "result": None,
        }
        self.async_notify()
        self._scan_task = self.hass.async_create_background_task(
            self._async_scan(dongle), "wyzesense scan"
        )
        return self._scan_task

    async def _async_scan(self, dongle: driver.Dongle) -> None:
        result: dict[str, Any] = {"status": "not_found"}
        try:
            async with self._lock:
                found = await self.hass.async_add_executor_job(
                    dongle.Scan, SCAN_TIMEOUT
                )
            if found:
                mac, type_id, _version = found
                known = mac in self.sensors
                sensor = self.sensors.get(mac) or Sensor(mac)
                self._set_type(sensor, type_id)
                sensor.last_seen = time.time()
                if not known:
                    self._add_sensor(sensor)
                result = {"status": "found", "mac": mac, "known": known}
                persistent_notification.async_create(
                    self.hass,
                    f"{sensor.model}: {sensor.label}",
                    "WyzeSense",
                    f"{DOMAIN}_scan",
                )
        except Exception as err:
            _LOGGER.warning("Scan failed: %r", err)
            result = {"status": "error", "error": str(err) or type(err).__name__}
        finally:
            self.scan = {"active": False, "result": result}
            self.async_notify()

    @callback
    def async_stop_scan(self) -> None:
        if self._dongle:
            self._dongle.StopScan()

    @callback
    def async_snapshot(self) -> dict[str, Any]:
        entities = er.async_get(self.hass)
        devices = {
            identifier: device
            for device in dr.async_entries_for_config_entry(
                dr.async_get(self.hass), self.entry.entry_id
            )
            for identifier in device.identifiers
        }
        sensors = []
        for mac, sensor in self.sensors.items():
            device = devices.get((DOMAIN, mac))
            sensors.append(
                {
                    "mac": mac,
                    "label": sensor.label,
                    "model": sensor.model,
                    "hw_version": sensor.hw_version,
                    "device_class": sensor.device_class,
                    "custom_class": sensor.custom_class,
                    "is_on": sensor.is_on,
                    "battery": sensor.battery,
                    "signal": sensor.signal,
                    "last_seen": sensor.last_seen,
                    "offline_after": sensor.offline_after,
                    "device_id": device.id if device else None,
                    "name": (device.name_by_user or device.name) if device else None,
                    "area_id": device.area_id if device else None,
                    "entity_id": entities.async_get_entity_id(
                        "binary_sensor", DOMAIN, mac
                    ),
                }
            )
        return {
            "connected": self.connected,
            "error": None if self.connected else self.error,
            "device": self.device_path,
            "auto": self.entry.data[CONF_DEVICE].lower() == DEVICE_AUTO,
            "scan": self.scan,
            "sensors": sensors,
            "events": list(self.events),
        }


async def async_forget_everything(hass: HomeAssistant) -> None:
    await Store(hass, STORAGE_VERSION, STORAGE_KEY).async_remove()
    await Store(hass, 1, LEGACY_STORAGE_KEY).async_remove()
