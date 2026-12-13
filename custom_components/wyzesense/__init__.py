from __future__ import annotations

import asyncio

import voluptuous as vol

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EVENT_HOMEASSISTANT_STOP
from homeassistant.core import Event, HomeAssistant, ServiceCall
from homeassistant.helpers import config_validation as cv, device_registry as dr
from homeassistant.helpers.typing import ConfigType

from .const import (
    ATTR_FORCE,
    ATTR_MAC,
    DOMAIN,
    PLATFORMS,
    SERVICE_REMOVE,
    SERVICE_SCAN,
)
from .hub import DATA_HUB, HubError, WyzeSenseHub, async_forget_everything
from .panel import async_register_panel, async_setup_panel, async_unregister_panel
from .websocket_api import async_setup_websocket_api

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

SERVICE_REMOVE_SCHEMA = vol.Schema(
    {
        vol.Required(ATTR_MAC): cv.string,
        vol.Optional(ATTR_FORCE, default=False): cv.boolean,
    }
)


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    def get_hub() -> WyzeSenseHub:
        if (hub := hass.data.get(DATA_HUB)) is None:
            raise HubError("not_connected")
        return hub

    async def scan(call: ServiceCall) -> None:
        await asyncio.shield(get_hub().async_start_scan())

    async def remove(call: ServiceCall) -> None:
        hub = get_hub()
        mac = call.data[ATTR_MAC]
        mac = next((s.mac for s in hub.sensors.values() if s.label == mac), mac)
        await hub.async_remove(mac, call.data[ATTR_FORCE])

    hass.services.async_register(DOMAIN, SERVICE_SCAN, scan, vol.Schema({}))
    hass.services.async_register(DOMAIN, SERVICE_REMOVE, remove, SERVICE_REMOVE_SCHEMA)
    async_setup_websocket_api(hass)
    await async_setup_panel(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    hub = WyzeSenseHub(hass, entry)
    await hub.async_setup()
    hass.data[DATA_HUB] = hub

    async def stop(_event: Event) -> None:
        await hub.async_stop()

    entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STOP, stop))
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    hub.async_adopt_legacy_names()
    await async_register_panel(hass)
    hub.async_notify()
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if not await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        return False
    hub = hass.data.pop(DATA_HUB)
    await hub.async_stop()
    hub.async_notify()
    if entry.disabled_by:
        async_unregister_panel(hass)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    async_unregister_panel(hass)
    await async_forget_everything(hass)


async def async_remove_config_entry_device(
    hass: HomeAssistant, entry: ConfigEntry, device: dr.DeviceEntry
) -> bool:
    hub = hass.data[DATA_HUB]
    if hub.identifier in device.identifiers:
        return False
    for domain, mac in device.identifiers:
        if domain == DOMAIN and mac in hub.sensors:
            await hub.async_remove(mac, remove_device=False)
    return True
