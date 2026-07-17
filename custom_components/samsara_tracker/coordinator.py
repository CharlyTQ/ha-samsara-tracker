"""Data update coordinator for the Samsara Vehicle Tracker integration."""
from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import SamsaraApiClient, SamsaraApiError, SamsaraAuthError, VehicleData
from .const import DEFAULT_SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)


class SamsaraCoordinator(DataUpdateCoordinator[dict[str, VehicleData]]):
    """Polls Samsara on an interval and hands out a dict keyed by vehicle id."""

    def __init__(self, hass: HomeAssistant, api_token: str) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name="samsara_tracker",
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )
        session = async_get_clientsession(hass)
        self._client = SamsaraApiClient(session, api_token)

    async def _async_update_data(self) -> dict[str, VehicleData]:
        """Fetch fresh data from Samsara. Called automatically every interval."""
        try:
            vehicles = await self._client.get_vehicles()
        except SamsaraAuthError as err:
            raise UpdateFailed(f"Authentication failed: {err}") from err
        except SamsaraApiError as err:
            raise UpdateFailed(f"Error communicating with Samsara: {err}") from err

        return {vehicle.id: vehicle for vehicle in vehicles}
