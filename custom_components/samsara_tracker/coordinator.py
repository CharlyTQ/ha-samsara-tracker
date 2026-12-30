"""Data update coordinator for the Samsara Vehicle Tracker integration."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SamsaraApiClient, SamsaraApiError, SamsaraAuthError, VehicleData
from .const import CONF_API_TOKEN, DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)

type SamsaraConfigEntry = ConfigEntry[SamsaraCoordinator]


class SamsaraCoordinator(DataUpdateCoordinator[dict[str, VehicleData]]):
    """Polls Samsara on an interval and hands out a dict keyed by vehicle id."""

    config_entry: SamsaraConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SamsaraConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(
                seconds=entry.options.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
            ),
        )
        self._client = SamsaraApiClient(
            async_get_clientsession(hass), entry.data[CONF_API_TOKEN]
        )

    async def _async_update_data(self) -> dict[str, VehicleData]:
        """Fetch fresh data from Samsara. Called automatically every interval."""
        try:
            vehicles = await self._client.get_vehicles()
        except SamsaraAuthError as err:
            # Makes Home Assistant ask the user for a new token.
            raise ConfigEntryAuthFailed(str(err)) from err
        except SamsaraApiError as err:
            raise UpdateFailed(str(err)) from err

        return {vehicle.id: vehicle for vehicle in vehicles}
