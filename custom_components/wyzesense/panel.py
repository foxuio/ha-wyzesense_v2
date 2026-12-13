from __future__ import annotations

from pathlib import Path

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import HomeAssistant, callback
from homeassistant.loader import async_get_integration
from homeassistant.util.hass_dict import HassKey

from .const import DOMAIN

STATIC_URL = f"/{DOMAIN}_static"
DATA_PANEL: HassKey[bool] = HassKey(f"{DOMAIN}_panel")


async def async_setup_panel(hass: HomeAssistant) -> None:
    path = str(Path(__file__).parent / "frontend")
    await hass.http.async_register_static_paths(
        [StaticPathConfig(STATIC_URL, path, cache_headers=False)]
    )


async def async_register_panel(hass: HomeAssistant) -> None:
    if hass.data.get(DATA_PANEL):
        return
    hass.data[DATA_PANEL] = True
    version = (await async_get_integration(hass, DOMAIN)).version
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=DOMAIN,
        webcomponent_name="wyzesense-panel",
        module_url=f"{STATIC_URL}/wyzesense-panel.js?v={version}",
        sidebar_title="WyzeSense",
        sidebar_icon="mdi:motion-sensor",
        require_admin=True,
        config_panel_domain=DOMAIN,
    )


@callback
def async_unregister_panel(hass: HomeAssistant) -> None:
    if hass.data.pop(DATA_PANEL, False):
        frontend.async_remove_panel(hass, DOMAIN)
