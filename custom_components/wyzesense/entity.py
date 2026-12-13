from __future__ import annotations

from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMAIN, SIGNAL_NEW_SENSOR, SIGNAL_UPDATE
from .hub import DATA_HUB, Sensor, WyzeSenseHub


@callback
def async_add_for_each_sensor(
    hass: HomeAssistant, entry: ConfigEntry, add: Callable[[Sensor], None]
) -> None:
    for sensor in list(hass.data[DATA_HUB].sensors.values()):
        add(sensor)
    entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_NEW_SENSOR, add))


HAS_VIA_DEVICE_ID = "via_device_id" in DeviceInfo.__annotations__


class HubEntity(Entity):
    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, hub: WyzeSenseHub) -> None:
        self.hub = hub

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass, SIGNAL_UPDATE, self.async_write_ha_state
            )
        )


class SensorEntityBase(HubEntity):
    def __init__(self, hub: WyzeSenseHub, sensor: Sensor) -> None:
        super().__init__(hub)
        self.sensor = sensor
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, sensor.mac)},
            manufacturer="Wyze",
            model=sensor.model,
            hw_version=sensor.hw_version,
            name=f"WyzeSense {sensor.label}",
            serial_number=sensor.label,
        )
        if HAS_VIA_DEVICE_ID:
            self._attr_device_info["via_device_id"] = hub.device_id
        else:
            self._attr_device_info["via_device"] = hub.identifier
