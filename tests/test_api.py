"""Tests for reading Samsara's responses."""

import asyncio

import aiohttp
import pytest

from conftest import FakeSamsara, page, vehicle
from custom_components.samsara_tracker.api import (
    SamsaraApiClient,
    SamsaraApiError,
    SamsaraAuthError,
    parse_vehicle,
)


def fetch(samsara, token="good"):
    return asyncio.run(SamsaraApiClient(samsara, token).get_vehicles())


@pytest.mark.parametrize(
    ("state", "raw", "running"),
    [
        ("On", "On", True),
        ("Idle", "Idle", True),
        ("Off", "Off", False),
        (None, None, None),
        ("Something new", None, None),
    ],
)
def test_engine_state(state, raw, running):
    parsed = parse_vehicle(vehicle("1", state))
    assert (parsed.engine_state, parsed.engine_on) == (raw, running)


def test_location():
    parsed = parse_vehicle(vehicle("1"))
    assert (parsed.latitude, parsed.longitude) == (1.5, 2.5)
    assert (parsed.speed_mph, parsed.heading) == (12.5, 90)
    assert parsed.address == "Example Street"


def test_missing_data_is_unknown():
    for item in ({"id": "1"}, {"id": "1", "name": None, "gps": None, "engineState": None}):
        parsed = parse_vehicle(item)
        assert parsed.name == "Unknown vehicle"
        assert parsed.engine_on is parsed.latitude is parsed.address is None


def test_all_pages_are_read():
    samsara = FakeSamsara()
    samsara.accounts["good"] = [
        page(vehicle("1"), cursor="1"),
        page(vehicle("2"), cursor="2"),
        page(vehicle("3")),
    ]
    assert [v.id for v in fetch(samsara)] == ["1", "2", "3"]
    assert [r[1].get("after") for r in samsara.requests] == [None, "1", "2"]


def test_repeating_page_does_not_loop_forever():
    samsara = FakeSamsara()
    samsara.accounts["good"] = [page(vehicle("1"), cursor="0")]
    with pytest.raises(SamsaraApiError):
        fetch(samsara)


def test_rejected_token():
    with pytest.raises(SamsaraAuthError):
        fetch(FakeSamsara(), "bad")


@pytest.mark.parametrize("status", [429, 500])
def test_server_errors_are_not_token_errors(status):
    samsara = FakeSamsara()
    samsara.status = status
    with pytest.raises(SamsaraApiError) as err:
        fetch(samsara)
    assert not isinstance(err.value, SamsaraAuthError)


@pytest.mark.parametrize(
    "error", [TimeoutError(), aiohttp.ClientConnectionError(), ValueError()]
)
def test_connection_errors(error):
    samsara = FakeSamsara()
    samsara.error = error
    with pytest.raises(SamsaraApiError):
        fetch(samsara)


@pytest.mark.parametrize("payload", [{}, [], {"data": None}, {"data": [{}]}])
def test_unexpected_responses(payload):
    samsara = FakeSamsara()
    samsara.accounts["good"] = [payload]
    with pytest.raises(SamsaraApiError):
        fetch(samsara)
