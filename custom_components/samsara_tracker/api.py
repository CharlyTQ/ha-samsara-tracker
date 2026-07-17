"""Samsara API client for the Vehicle Tracker integration."""
from __future__ import annotations

import logging
from dataclasses import dataclass

import aiohttp

from .const import API_BASE_URL, STATS_ENDPOINT, STATS_TYPES

_LOGGER = logging.getLogger(__name__)


class SamsaraApiError(Exception):
    """Raised when the Samsara API returns an unexpected error."""


class SamsaraAuthError(SamsaraApiError):
    """Raised specifically for 401/403 — bad or revoked token."""


@dataclass
class VehicleData:
    """A clean, typed representation of one vehicle's stats."""

    id: str
    name: str
    engine_on: bool
    latitude: float | None
    longitude: float | None
    speed_mph: float | None
    heading: float | None
    address: str | None


class SamsaraApiClient:
    """Thin async wrapper around the Samsara stats endpoint."""

    def __init__(self, session: aiohttp.ClientSession, api_token: str) -> None:
        self._session = session
        self._token = api_token

    async def get_vehicles(self) -> list[VehicleData]:
        """Fetch current stats for all vehicles, handling pagination."""
        vehicles: list[VehicleData] = []
        cursor: str | None = None

        while True:
            params = {"types": STATS_TYPES}
            if cursor:
                params["after"] = cursor

            headers = {"Authorization": f"Bearer {self._token}"}
            url = f"{API_BASE_URL}{STATS_ENDPOINT}"

            try:
                async with self._session.get(
                    url, headers=headers, params=params
                ) as resp:
                    if resp.status in (401, 403):
                        raise SamsaraAuthError(
                            f"Samsara rejected the API token (status {resp.status})"
                        )
                    if resp.status != 200:
                        body = await resp.text()
                        raise SamsaraApiError(
                            f"Unexpected status {resp.status}: {body}"
                        )
                    payload = await resp.json()
            except aiohttp.ClientError as err:
                raise SamsaraApiError(f"Network error contacting Samsara: {err}") from err

            for item in payload.get("data", []):
                vehicles.append(self._parse_vehicle(item))

            pagination = payload.get("pagination", {})
            if pagination.get("hasNextPage"):
                cursor = pagination.get("endCursor")
            else:
                break

        return vehicles

    @staticmethod
    def _parse_vehicle(item: dict) -> VehicleData:
        """Convert one raw Samsara vehicle dict into a VehicleData object."""
        engine_state = item.get("engineState", {})
        gps = item.get("gps", {})
        reverse_geo = gps.get("reverseGeo", {})

        return VehicleData(
            id=item["id"],
            name=item.get("name", "Unknown vehicle"),
            engine_on=engine_state.get("value") == "On",
            latitude=gps.get("latitude"),
            longitude=gps.get("longitude"),
            speed_mph=gps.get("speedMilesPerHour"),
            heading=gps.get("headingDegrees"),
            address=reverse_geo.get("formattedLocation"),
        )
