"""Tests for setup, entities, options and renewing the token."""

from datetime import timedelta
import json

import pytest

from conftest import DOMAIN, ROOT, page, submit, vehicle

pytestmark = pytest.mark.asyncio
ENGINE = "binary_sensor.van_1_engine"
RAW = "sensor.van_1_engine_state"
TRACKER = "device_tracker.van_1"


def entry_of(hass):
    [entry] = hass.config_entries.async_entries(DOMAIN)
    return entry


async def refresh(hass):
    await entry_of(hass).runtime_data.async_refresh()
    await hass.async_block_till_done()


async def test_vehicle_entities(running):
    async with running() as hass:
        assert (await submit(hass))["type"] == "create_entry"
        assert hass.states.get(ENGINE).state == "on"
        assert hass.states.get(RAW).state == "on"
        tracker = hass.states.get(TRACKER)
        assert (tracker.attributes["latitude"], tracker.attributes["longitude"]) == (1.5, 2.5)
        assert entry_of(hass).runtime_data.update_interval == timedelta(seconds=60)


async def test_idle_off_and_unknown(running, samsara):
    async with running() as hass:
        await submit(hass)
        for state, engine, raw in (
            ("Idle", "on", "idle"),
            ("Off", "off", "off"),
            (None, "unknown", "unknown"),
        ):
            samsara.accounts["good"] = [page(vehicle("1", state))]
            await refresh(hass)
            assert hass.states.get(ENGINE).state == engine
            assert hass.states.get(ENGINE).attributes["engine_state"] == state
            assert hass.states.get(RAW).state == raw


async def test_no_location_yet(running, samsara):
    samsara.accounts["good"] = [page(vehicle("1", gps=None))]
    async with running() as hass:
        await submit(hass)
        assert hass.states.get(TRACKER).state == "unknown"


async def test_vehicles_come_and_go(running, samsara):
    async with running() as hass:
        await submit(hass)
        samsara.accounts["good"] = [page(vehicle("2", "Off"))]
        await refresh(hass)
        assert hass.states.get("binary_sensor.van_2_engine").state == "off"
        assert hass.states.get("device_tracker.van_2")
        for entity_id in (ENGINE, RAW, TRACKER):
            assert hass.states.get(entity_id).state == "unavailable"
        samsara.accounts["good"] = [page(vehicle("1"), vehicle("2"))]
        await refresh(hass)
        assert hass.states.get(ENGINE).state == "on"
        assert len(hass.states.async_entity_ids("binary_sensor")) == 2


async def test_setup_errors(running, samsara):
    async with running() as hass:
        assert (await submit(hass, "bad"))["errors"] == {"base": "invalid_auth"}
        samsara.status = 500
        assert (await submit(hass))["errors"] == {"base": "cannot_connect"}
        assert not hass.config_entries.async_entries(DOMAIN)


async def test_same_account_only_once(running, samsara):
    samsara.accounts["second token"] = samsara.accounts["good"]
    samsara.accounts["other account"] = [page(vehicle("9"))]
    async with running() as hass:
        await submit(hass)
        for token in ("good", " good ", "second token"):
            assert (await submit(hass, token))["reason"] == "already_configured"
        assert (await submit(hass, "other account"))["type"] == "create_entry"


async def test_rejected_token_asks_for_a_new_one(running, samsara):
    async with running() as hass:
        await submit(hass)
        samsara.accounts = {
            "new": [page(vehicle("1", "Idle"))],
            "other account": [page(vehicle("9"))],
        }
        await refresh(hass)
        assert hass.states.get(ENGINE).state == "unavailable"
        [flow] = hass.config_entries.flow.async_progress()
        assert flow["step_id"] == "reauth_confirm"

        async def enter(token):
            result = await hass.config_entries.flow.async_configure(
                flow["flow_id"], {"api_token": token}
            )
            await hass.async_block_till_done()
            return result

        assert (await enter("bad"))["errors"] == {"base": "invalid_auth"}
        assert (await enter("other account"))["errors"] == {"base": "wrong_account"}
        assert (await enter("new"))["reason"] == "reauth_successful"
        assert entry_of(hass).data == {"api_token": "new"}
        assert hass.states.get(ENGINE).state == "on"


async def test_outage_does_not_ask_for_a_token(running, samsara):
    async with running() as hass:
        await submit(hass)
        samsara.status = 500
        await refresh(hass)
        assert hass.states.get(ENGINE).state == "unavailable"
        assert not hass.config_entries.flow.async_progress()


async def test_update_interval_option(running):
    async with running() as hass:
        await submit(hass)
        options = hass.config_entries.options
        flow = await options.async_init(entry_of(hass).entry_id)
        await options.async_configure(flow["flow_id"], {"scan_interval": 120.0})
        await hass.async_block_till_done()
        assert entry_of(hass).runtime_data.update_interval == timedelta(seconds=120)
        assert hass.states.get(ENGINE).state == "on"


async def test_only_missing_vehicles_can_be_deleted(running, samsara):
    from homeassistant.helpers import device_registry as dr
    from custom_components.samsara_tracker import async_remove_config_entry_device

    async with running() as hass:
        await submit(hass)
        entry = entry_of(hass)
        [device] = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
        assert not await async_remove_config_entry_device(hass, entry, device)
        samsara.accounts["good"] = [page()]
        await refresh(hass)
        assert await async_remove_config_entry_device(hass, entry, device)


async def test_card_is_served_and_unload_works(running):
    async with running() as hass:
        await submit(hass)
        [config] = hass.http.async_register_static_paths.call_args.args[0]
        with open(config.path, encoding="utf-8") as card:
            assert "samsara-tracker-card" in card.read()
        version = json.loads(
            (ROOT / "custom_components" / DOMAIN / "manifest.json").read_text()
        )["version"]
        assert hass.card_url.call_args.args[1] == f"{config.url_path}?v={version}"
        assert await hass.config_entries.async_unload(entry_of(hass).entry_id)


async def test_texts_and_layout():
    folder = ROOT / "custom_components" / DOMAIN
    strings = (folder / "strings.json").read_text(encoding="utf-8")
    assert strings == (folder / "translations/en.json").read_text(encoding="utf-8")
    assert "content_in_root" not in json.loads((ROOT / "hacs.json").read_text())
