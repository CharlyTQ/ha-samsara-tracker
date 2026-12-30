"""Binary sensor platform for Samsara Vehicle Tracker (engine running)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SamsaraConfigEntry, SamsaraCoordinator
from .entity import SamsaraEntity, add_vehicle_entities


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SamsaraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one binary_sensor per vehicle."""
    add_vehicle_entities(entry, async_add_entities, SamsaraEngineSensor)


class SamsaraEngineSensor(SamsaraEntity, BinarySensorEntity):
    """On while the engine runs, also when idling."""

    _attr_device_class = BinarySensorDeviceClass.RUNNING
    _attr_translation_key = "engine"

    def __init__(self, coordinator: SamsaraCoordinator, vehicle_id: str) -> None:
        super().__init__(coordinator, vehicle_id, "engine")

    @property
    def is_on(self) -> bool | None:
        """Return True if the engine runs, None if Samsara did not say."""
        return self.vehicle.engine_on

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return Samsara's own state, which the card shows."""
        return {"engine_state": self.vehicle.engine_state}
