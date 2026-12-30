"""Samsara API client for the Vehicle Tracker integration."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import aiohttp

from .const import API_BASE_URL, STATS_ENDPOINT, STATS_TYPES

TIMEOUT = aiohttp.ClientTimeout(total=30)
ENGINE_STATES = ("On", "Idle", "Off")


class SamsaraApiError(Exception):
    """Raised when the Samsara API returns an unexpected error."""


class SamsaraAuthError(SamsaraApiError):
    """Raised specifically for 401/403 — bad or revoked token."""


@dataclass
class VehicleData:
    """A clean, typed representation of one vehicle's stats."""

    id: str
    name: str
    engine_state: str | None  # "On", "Idle", "Off", or None if not reported
    latitude: float | None
    longitude: float | None
    speed_mph: float | None
    heading: float | None
    address: str | None

    @property
    def engine_on(self) -> bool | None:
        """Return if the engine runs. Idle means running but not moving."""
        if self.engine_state is None:
            return None
        return self.engine_state in ("On", "Idle")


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
            payload = await self._get_page(cursor)
            try:
                vehicles.extend(parse_vehicle(item) for item in payload["data"])
                pagination = payload.get("pagination") or {}
                next_cursor = pagination.get("endCursor")
                has_next = pagination.get("hasNextPage")
            except (AttributeError, KeyError, TypeError) as err:
                raise SamsaraApiError("Samsara sent an unexpected response") from err

            if not has_next:
                return vehicles
            if not next_cursor or next_cursor == cursor:
                raise SamsaraApiError("Samsara sent an incomplete vehicle list")
            cursor = next_cursor

    async def _get_page(self, cursor: str | None) -> dict[str, Any]:
        """Fetch one page of stats."""
        params = {"types": STATS_TYPES}
        if cursor:
            params["after"] = cursor

        try:
            async with self._session.get(
                f"{API_BASE_URL}{STATS_ENDPOINT}",
                headers={"Authorization": f"Bearer {self._token}"},
                params=params,
                timeout=TIMEOUT,
            ) as resp:
                if resp.status in (401, 403):
                    raise SamsaraAuthError(
                        f"Samsara rejected the API token (status {resp.status})"
                    )
                if resp.status != 200:
                    raise SamsaraApiError(f"Unexpected status {resp.status}")
                return await resp.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise SamsaraApiError(
                f"Error contacting Samsara: {type(err).__name__}"
            ) from err


def parse_vehicle(item: dict[str, Any]) -> VehicleData:
    """Convert one raw Samsara vehicle dict into a VehicleData object."""
    # Samsara leaves out, or sends null for, whatever a vehicle has not reported.
    gps = item.get("gps") or {}
    reverse_geo = gps.get("reverseGeo") or {}
    state = (item.get("engineState") or {}).get("value")

    return VehicleData(
        id=str(item["id"]),
        name=item.get("name") or "Unknown vehicle",
        engine_state=state if state in ENGINE_STATES else None,
        latitude=gps.get("latitude"),
        longitude=gps.get("longitude"),
        speed_mph=gps.get("speedMilesPerHour"),
        heading=gps.get("headingDegrees"),
        address=reverse_geo.get("formattedLocation"),
    )
