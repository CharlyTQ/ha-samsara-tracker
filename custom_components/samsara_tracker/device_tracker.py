"""Device tracker platform for Samsara Vehicle Tracker (GPS location)."""
from __future__ import annotations

from typing import Any

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SamsaraConfigEntry, SamsaraCoordinator
from .entity import SamsaraEntity, add_vehicle_entities


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SamsaraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up one device_tracker per vehicle."""
    add_vehicle_entities(entry, async_add_entities, SamsaraVehicleTracker)


class SamsaraVehicleTracker(SamsaraEntity, TrackerEntity):
    """Represents one vehicle's GPS location."""

    _attr_icon = "mdi:car"
    _attr_name = None  # Use the vehicle's name
    _attr_source_type = SourceType.GPS

    def __init__(self, coordinator: SamsaraCoordinator, vehicle_id: str) -> None:
        super().__init__(coordinator, vehicle_id, "location")

    @property
    def latitude(self) -> float | None:
        """Return the latitude."""
        return self.vehicle.latitude if self.available else None

    @property
    def longitude(self) -> float | None:
        """Return the longitude."""
        return self.vehicle.longitude if self.available else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Bonus info shown when you click the entity, beyond just the map pin."""
        vehicle = self.vehicle
        return {
            "engine_on": vehicle.engine_on,
            "speed_mph": vehicle.speed_mph,
            "heading_degrees": vehicle.heading,
            "address": vehicle.address,
        }
