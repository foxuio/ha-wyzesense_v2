from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.components.binary_sensor import (
    PLATFORM_SCHEMA as BINARY_SENSOR_PLATFORM_SCHEMA,
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import SOURCE_IMPORT, ConfigEntry
from homeassistant.const import (
    ATTR_BATTERY_LEVEL,
    ATTR_DEVICE_CLASS,
    CONF_DEVICE,
    STATE_OFF,
    STATE_ON,
    EntityCategory,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, issue_registry as ir
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from .const import ATTR_MAC, DEVICE_AUTO, DEVICE_CLASSES, DOMAIN
from .entity import HubEntity, SensorEntityBase, async_add_for_each_sensor
from .hub import DATA_HUB, Sensor, WyzeSenseHub

PLATFORM_SCHEMA = BINARY_SENSOR_PLATFORM_SCHEMA.extend(
    {
        vol.Optional(CONF_DEVICE, default=DEVICE_AUTO): cv.string,
        vol.Optional("initial_state"): object,
    }
)


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    ir.async_create_issue(
        hass,
        DOMAIN,
        "deprecated_yaml",
        is_fixable=False,
        severity=ir.IssueSeverity.WARNING,
        translation_key="deprecated_yaml",
    )
    hass.async_create_task(
        hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_IMPORT},
            data={CONF_DEVICE: config[CONF_DEVICE]},
        )
    )


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    hub = hass.data[DATA_HUB]
    async_add_entities([DongleConnected(hub)])

    @callback
    def add(sensor: Sensor) -> None:
        async_add_entities([WyzeSensor(hub, sensor)])

    async_add_for_each_sensor(hass, entry, add)


class WyzeSensor(SensorEntityBase, BinarySensorEntity, RestoreEntity):
    _attr_name = None

    def __init__(self, hub: WyzeSenseHub, sensor: Sensor) -> None:
        super().__init__(hub, sensor)
        self._attr_unique_id = sensor.mac

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        sensor = self.sensor
        if last := await self.async_get_last_state():
            if sensor.is_on is None and last.state in (STATE_ON, STATE_OFF):
                sensor.is_on = last.state == STATE_ON
            last_class = last.attributes.get(ATTR_DEVICE_CLASS)
            if sensor.legacy_class is None and last_class in DEVICE_CLASSES:
                sensor.legacy_class = last_class

    @property
    def is_on(self) -> bool | None:
        return self.sensor.is_on

    @property
    def device_class(self) -> BinarySensorDeviceClass | None:
        value = self.sensor.device_class
        return BinarySensorDeviceClass(value) if value else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        return {
            "available": True,
            ATTR_MAC: self.sensor.label,
            "rssi": self.sensor.signal,
            ATTR_BATTERY_LEVEL: self.sensor.battery_raw,
        }


class DongleConnected(HubEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, hub: WyzeSenseHub) -> None:
        super().__init__(hub)
        self._attr_unique_id = f"{hub.entry.entry_id}_connected"
        self._attr_device_info = DeviceInfo(identifiers={hub.identifier})

    @property
    def is_on(self) -> bool:
        return self.hub.connected
