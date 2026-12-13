from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant

from .hub import DATA_HUB

TO_REDACT = {"mac", "label", "name", "entity_id"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    return {
        "config": dict(entry.data),
        "hub": async_redact_data(hass.data[DATA_HUB].async_snapshot(), TO_REDACT),
    }
