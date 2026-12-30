"""Config flow for the Samsara Vehicle Tracker integration."""
from __future__ import annotations

from collections.abc import Mapping
import hashlib
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .api import SamsaraApiClient, SamsaraApiError, SamsaraAuthError
from .const import (
    CONF_API_TOKEN,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    MAX_SCAN_INTERVAL,
    MIN_SCAN_INTERVAL,
)

TOKEN_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_TOKEN): TextSelector(
            TextSelectorConfig(type=TextSelectorType.PASSWORD)
        )
    }
)


def _unique_id(token: str) -> str:
    """Identify a token without storing it in readable form a second time."""
    return hashlib.sha256(token.encode()).hexdigest()


class SamsaraConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle the config flow for Samsara Vehicle Tracker."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> SamsaraOptionsFlow:
        """Return the options flow."""
        return SamsaraOptionsFlow()

    async def _check_token(self, token: str, errors: dict[str, str]) -> set[str]:
        """Return the ids of the vehicles the token can read."""
        client = SamsaraApiClient(async_get_clientsession(self.hass), token)
        try:
            return {vehicle.id for vehicle in await client.get_vehicles()}
        except SamsaraAuthError:
            errors["base"] = "invalid_auth"
        except SamsaraApiError:
            errors["base"] = "cannot_connect"
        return set()

    def _known_vehicles(self, entry: ConfigEntry) -> set[str]:
        """Return the ids of the vehicles that belong to an entry."""
        devices = dr.async_entries_for_config_entry(
            dr.async_get(self.hass), entry.entry_id
        )
        return {
            identifier[1]
            for device in devices
            for identifier in device.identifiers
            if identifier[0] == DOMAIN
        }

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for the API token."""
        errors: dict[str, str] = {}
        if user_input is not None:
            token = user_input[CONF_API_TOKEN].strip()
            await self.async_set_unique_id(_unique_id(token))
            self._abort_if_unique_id_configured()
            vehicles = await self._check_token(token, errors)
            if not errors:
                # A different token can still belong to the same account.
                for entry in self._async_current_entries():
                    if vehicles & self._known_vehicles(entry):
                        return self.async_abort(reason="already_configured")
                return self.async_create_entry(
                    title="Samsara Vehicle Tracker", data={CONF_API_TOKEN: token}
                )

        return self.async_show_form(
            step_id="user", data_schema=TOKEN_SCHEMA, errors=errors
        )

    async def async_step_reauth(
        self, entry_data: Mapping[str, Any]
    ) -> ConfigFlowResult:
        """Start when Samsara rejects the stored token."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask for a new token and keep everything else."""
        errors: dict[str, str] = {}
        if user_input is not None:
            entry = self._get_reauth_entry()
            token = user_input[CONF_API_TOKEN].strip()
            vehicles = await self._check_token(token, errors)
            if not errors:
                known = self._known_vehicles(entry)
                if known and vehicles and not known & vehicles:
                    errors["base"] = "wrong_account"
                else:
                    return self.async_update_reload_and_abort(
                        entry,
                        unique_id=_unique_id(token),
                        data_updates={CONF_API_TOKEN: token},
                    )

        return self.async_show_form(
            step_id="reauth_confirm", data_schema=TOKEN_SCHEMA, errors=errors
        )


class SamsaraOptionsFlow(OptionsFlowWithReload):
    """Let the user choose how often to ask Samsara for data."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the only step."""
        if user_input is not None:
            return self.async_create_entry(
                data={CONF_SCAN_INTERVAL: int(user_input[CONF_SCAN_INTERVAL])}
            )

        current = self.config_entry.options.get(
            CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL
        )
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_SCAN_INTERVAL, default=current): NumberSelector(
                        NumberSelectorConfig(
                            min=MIN_SCAN_INTERVAL,
                            max=MAX_SCAN_INTERVAL,
                            step=1,
                            unit_of_measurement="s",
                            mode=NumberSelectorMode.BOX,
                        )
                    )
                }
            ),
        )
