from __future__ import annotations

from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.components.websocket_api import ActiveConnection
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import ATTR_FORCE, ATTR_MAC, DEVICE_CLASSES, DOMAIN, SIGNAL_UPDATE
from .hub import DATA_HUB, HubError, WyzeSenseHub


@callback
def async_setup_websocket_api(hass: HomeAssistant) -> None:
    for command in (
        ws_subscribe,
        ws_scan_start,
        ws_scan_stop,
        ws_reconnect,
        ws_sensor_update,
        ws_sensor_remove,
    ):
        websocket_api.async_register_command(hass, command)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/subscribe"})
@websocket_api.require_admin
@callback
def ws_subscribe(
    hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
) -> None:
    @callback
    def send(*_args: Any) -> None:
        hub = hass.data.get(DATA_HUB)
        connection.send_message(
            websocket_api.event_message(
                msg["id"], hub.async_snapshot() if hub else None
            )
        )

    unsubscribe = [
        async_dispatcher_connect(hass, SIGNAL_UPDATE, send),
        hass.bus.async_listen(dr.EVENT_DEVICE_REGISTRY_UPDATED, send),
    ]

    @callback
    def unsubscribe_all() -> None:
        for unsub in unsubscribe:
            unsub()

    connection.subscriptions[msg["id"]] = unsubscribe_all
    connection.send_result(msg["id"])
    send()


def hub_command(
    func: Callable[[WyzeSenseHub, dict[str, Any]], Awaitable[None]],
) -> Callable:
    @wraps(func)
    async def wrapper(
        hass: HomeAssistant, connection: ActiveConnection, msg: dict[str, Any]
    ) -> None:
        try:
            if (hub := hass.data.get(DATA_HUB)) is None:
                raise HubError("not_connected")
            await func(hub, msg)
        except HubError as err:
            detail = (err.translation_placeholders or {}).get("error", "")
            connection.send_error(msg["id"], err.code, detail)
        else:
            connection.send_result(msg["id"])

    return websocket_api.require_admin(websocket_api.async_response(wrapper))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/scan/start"})
@hub_command
async def ws_scan_start(hub: WyzeSenseHub, msg: dict[str, Any]) -> None:
    hub.async_start_scan()


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/scan/stop"})
@hub_command
async def ws_scan_stop(hub: WyzeSenseHub, msg: dict[str, Any]) -> None:
    hub.async_stop_scan()


@websocket_api.websocket_command({vol.Required("type"): f"{DOMAIN}/reconnect"})
@hub_command
async def ws_reconnect(hub: WyzeSenseHub, msg: dict[str, Any]) -> None:
    await hub.async_reconnect()


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/sensor/update",
        vol.Required(ATTR_MAC): str,
        vol.Required("device_class"): vol.Any(None, vol.In(DEVICE_CLASSES)),
    }
)
@hub_command
async def ws_sensor_update(hub: WyzeSenseHub, msg: dict[str, Any]) -> None:
    hub.async_set_class(msg[ATTR_MAC], msg["device_class"])


@websocket_api.websocket_command(
    {
        vol.Required("type"): f"{DOMAIN}/sensor/remove",
        vol.Required(ATTR_MAC): str,
        vol.Optional(ATTR_FORCE, default=False): bool,
    }
)
@hub_command
async def ws_sensor_remove(hub: WyzeSenseHub, msg: dict[str, Any]) -> None:
    await hub.async_remove(msg[ATTR_MAC], msg[ATTR_FORCE])
