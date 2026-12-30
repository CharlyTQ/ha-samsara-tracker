"""Runs real Home Assistant code against a fake Samsara server."""

from contextlib import asynccontextmanager
from pathlib import Path
import shutil
import sys
import types
from unittest.mock import AsyncMock, Mock, patch

import pytest

if sys.platform == "win32":  # Unix-only modules that Home Assistant imports
    for _name in ("fcntl", "resource"):
        sys.modules.setdefault(_name, types.ModuleType(_name))

from homeassistant import bootstrap, config_entries, loader
from homeassistant.core import HomeAssistant

ROOT = Path(__file__).parents[1]
DOMAIN = "samsara_tracker"
BASE = f"custom_components.{DOMAIN}"


def vehicle(vid, state="On", name=None, **extra):
    """Build one vehicle as Samsara sends it."""
    item = {
        "id": vid,
        "name": name or f"Van {vid}",
        "gps": {
            "latitude": 1.5,
            "longitude": 2.5,
            "headingDegrees": 90,
            "speedMilesPerHour": 12.5,
            "reverseGeo": {"formattedLocation": "Example Street"},
        },
    }
    if state:
        item["engineState"] = {"time": "2026-01-01T00:00:00Z", "value": state}
    return item | extra


def page(*vehicles, cursor=""):
    """Build one page of the response."""
    return {
        "data": list(vehicles),
        "pagination": {"endCursor": cursor, "hasNextPage": bool(cursor)},
    }


class FakeSamsara:
    """Stands in for the aiohttp session. Tokens map to pages of vehicles."""

    def __init__(self):
        self.accounts = {"good": [page(vehicle("1"))]}
        self.status = 200
        self.error = None
        self.requests = []

    def get(self, url, *, headers, params, timeout):
        self.requests.append((url, dict(params)))
        return self._respond(headers["Authorization"].removeprefix("Bearer "), params)

    @asynccontextmanager
    async def _respond(self, token, params):
        if self.error:
            raise self.error
        pages = self.accounts.get(token)
        index = int(params.get("after", 0))
        yield types.SimpleNamespace(
            status=self.status if pages else 401,
            json=AsyncMock(return_value=pages[index] if pages else None),
        )


@pytest.fixture
def samsara():
    """Return the fake server."""
    return FakeSamsara()


@pytest.fixture
def running(tmp_path, samsara):
    """Return a context manager that runs Home Assistant."""

    @asynccontextmanager
    async def run():
        shutil.copytree(
            ROOT / "custom_components",
            tmp_path / "custom_components",
            ignore=shutil.ignore_patterns("__pycache__"),
        )
        hass = HomeAssistant(str(tmp_path))
        loader.async_setup(hass)
        hass.config_entries = config_entries.ConfigEntries(hass, {})
        assert await bootstrap.async_load_base_functionality(hass)
        hass.config.components.update({"http", "frontend"})
        hass.http = Mock(async_register_static_paths=AsyncMock())
        await hass.async_start()
        try:
            with (
                patch(f"{BASE}.coordinator.async_get_clientsession", lambda _: samsara),
                patch(f"{BASE}.config_flow.async_get_clientsession", lambda _: samsara),
                patch(f"{BASE}.add_extra_js_url") as hass.card_url,
            ):
                yield hass
        finally:
            await hass.async_stop(force=True)

    return run


async def submit(hass, token="good"):
    """Fill in the setup screen."""
    flow = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": "user"}
    )
    result = await hass.config_entries.flow.async_configure(
        flow["flow_id"], {"api_token": token}
    )
    await hass.async_block_till_done()
    return result
