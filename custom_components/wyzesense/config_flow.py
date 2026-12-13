from __future__ import annotations

import logging
import os
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_DEVICE
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from . import wyzesense_custom as driver
from .const import DEVICE_AUTO, DOMAIN

_LOGGER = logging.getLogger(__name__)

TITLE = "WyzeSense"


def check_device(device: str, connect: bool) -> str | None:
    if device.lower() == DEVICE_AUTO:
        found = driver.FindDongles()
        if not found:
            return "not_found"
        device = found[0]
    if not os.path.exists(device):
        return "not_found"
    if connect:
        try:
            driver.Open(device, lambda dongle, event: None).Stop()
        except PermissionError:
            return "no_permission"
        except Exception as err:
            _LOGGER.warning("Cannot connect to %s: %r", device, err)
            return "cannot_connect"
    return None


class WyzeSenseConfigFlow(ConfigFlow, domain=DOMAIN):
    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        errors = {}
        if user_input is not None:
            if error := await self._async_check(user_input[CONF_DEVICE], True):
                errors["base"] = error
            else:
                return self.async_create_entry(title=TITLE, data=user_input)
        return await self._async_show("user", user_input, errors)

    async def async_step_reconfigure(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors = {}
        if user_input is not None:
            if error := await self._async_check(user_input[CONF_DEVICE], False):
                errors["base"] = error
            else:
                return self.async_update_reload_and_abort(entry, data=user_input)
        return await self._async_show(
            "reconfigure", user_input or dict(entry.data), errors
        )

    async def async_step_import(self, data: dict[str, Any]) -> ConfigFlowResult:
        return self.async_create_entry(title=TITLE, data=data)

    async def _async_check(self, device: str, connect: bool) -> str | None:
        return await self.hass.async_add_executor_job(check_device, device, connect)

    async def _async_show(
        self, step: str, values: dict[str, Any] | None, errors: dict[str, str]
    ) -> ConfigFlowResult:
        found = await self.hass.async_add_executor_job(driver.FindDongles)
        schema = vol.Schema(
            {
                vol.Required(CONF_DEVICE, default=DEVICE_AUTO): SelectSelector(
                    SelectSelectorConfig(
                        options=[DEVICE_AUTO, *found],
                        custom_value=True,
                        mode=SelectSelectorMode.DROPDOWN,
                        translation_key="device",
                    )
                )
            }
        )
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(schema, values),
            errors=errors,
        )
