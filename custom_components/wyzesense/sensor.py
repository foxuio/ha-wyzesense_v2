from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from .entity import SensorEntityBase, async_add_for_each_sensor
from .hub import DATA_HUB, Sensor, WyzeSenseHub


@dataclass(frozen=True, kw_only=True)
class WyzeSensorDescription(SensorEntityDescription):
    value: Callable[[Sensor], int | datetime | None]


DESCRIPTIONS = (
    WyzeSensorDescription(
        key="battery",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value=lambda sensor: sensor.battery,
    ),
    WyzeSensorDescription(
        key="signal",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value=lambda sensor: sensor.signal,
    ),
    WyzeSensorDescription(
        key="last_seen",
        translation_key="last_seen",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        entity_registry_enabled_default=False,
        value=lambda sensor: (
            dt_util.utc_from_timestamp(sensor.last_seen) if sensor.last_seen else None
        ),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    hub = hass.data[DATA_HUB]

    @callback
    def add(sensor: Sensor) -> None:
        async_add_entities(
            WyzeDiagnosticSensor(hub, sensor, description)
            for description in DESCRIPTIONS
        )

    async_add_for_each_sensor(hass, entry, add)


class WyzeDiagnosticSensor(SensorEntityBase, SensorEntity):
    entity_description: WyzeSensorDescription

    def __init__(
        self, hub: WyzeSenseHub, sensor: Sensor, description: WyzeSensorDescription
    ) -> None:
        super().__init__(hub, sensor)
        self.entity_description = description
        self._attr_unique_id = f"{sensor.mac}_{description.key}"

    @property
    def native_value(self) -> int | datetime | None:
        return self.entity_description.value(self.sensor)
