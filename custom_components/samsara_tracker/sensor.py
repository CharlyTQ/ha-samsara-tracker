"""Sensor platform for Samsara Vehicle Tracker (On, Idle or Off)."""
from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api import ENGINE_STATES
from .coordinator import SamsaraConfigEntry, SamsaraCoordinator
from .entity import SamsaraEntity, add_vehicle_entities


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SamsaraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one engine state sensor per vehicle."""
    add_vehicle_entities(entry, async_add_entities, SamsaraEngineStateSensor)


class SamsaraEngineStateSensor(SamsaraEntity, SensorEntity):
    """The engine state exactly as Samsara reports it, in lower case."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_icon = "mdi:engine"
    _attr_options = [state.lower() for state in ENGINE_STATES]
    _attr_translation_key = "engine_state"

    def __init__(self, coordinator: SamsaraCoordinator, vehicle_id: str) -> None:
        super().__init__(coordinator, vehicle_id, "engine_state")

    @property
    def native_value(self) -> str | None:
        """Return on, idle or off, or None if Samsara did not say."""
        state = self.vehicle.engine_state
        return state.lower() if state else None
