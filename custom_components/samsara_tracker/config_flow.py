"""Config flow for the Samsara Vehicle Tracker integration."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol
import aiohttp

from homeassistant import config_entries
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SamsaraApiClient, SamsaraApiError, SamsaraAuthError
from .const import DOMAIN, CONF_API_TOKEN

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema({vol.Required(CONF_API_TOKEN): str})


class SamsaraConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle the config flow for Samsara Vehicle Tracker."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial (and only) step: ask for the API token."""
        errors: dict[str, str] = {}

        if user_input is not None:
            token = user_input[CONF_API_TOKEN]
            session = async_get_clientsession(self.hass)
            client = SamsaraApiClient(session, token)

            try:
                await client.get_vehicles()
            except SamsaraAuthError:
                errors["base"] = "invalid_auth"
            except (SamsaraApiError, aiohttp.ClientError):
                errors["base"] = "cannot_connect"
            else:
                return self.async_create_entry(
                    title="Samsara Vehicle Tracker",
                    data={CONF_API_TOKEN: token},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )
