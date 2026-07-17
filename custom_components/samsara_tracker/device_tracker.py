"""Device tracker platform for Samsara Vehicle Tracker (GPS location)."""
from __future__ import annotations

from homeassistant.components.device_tracker import SourceType, TrackerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SamsaraCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up one device_tracker per vehicle."""
    coordinator: SamsaraCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        SamsaraVehicleTracker(coordinator, vehicle_id)
        for vehicle_id in coordinator.data
    ]
    async_add_entities(entities)


class SamsaraVehicleTracker(CoordinatorEntity[SamsaraCoordinator], TrackerEntity):
    """Represents one vehicle's GPS location."""

    _attr_icon = "mdi:car"

    def __init__(self, coordinator: SamsaraCoordinator, vehicle_id: str) -> None:
        super().__init__(coordinator)
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_location"
        self._attr_name = coordinator.data[vehicle_id].name

    @property
    def source_type(self) -> SourceType:
        """Report this as a GPS-based tracker (not router/bluetooth)."""
        return SourceType.GPS

    @property
    def latitude(self) -> float | None:
        vehicle = self.coordinator.data.get(self._vehicle_id)
        return vehicle.latitude if vehicle else None

    @property
    def longitude(self) -> float | None:
        vehicle = self.coordinator.data.get(self._vehicle_id)
        return vehicle.longitude if vehicle else None

    @property
    def extra_state_attributes(self) -> dict:
        """Bonus info shown when you click the entity, beyond just the map pin."""
        vehicle = self.coordinator.data.get(self._vehicle_id)
        if not vehicle:
            return {}
        return {
            "engine_on": vehicle.engine_on,
            "speed_mph": vehicle.speed_mph,
            "heading_degrees": vehicle.heading,
            "address": vehicle.address,
        }

    @property
    def device_info(self) -> DeviceInfo:
        """Same device grouping as the binary_sensor, so they merge under one card."""
        vehicle = self.coordinator.data.get(self._vehicle_id)
        name = vehicle.name if vehicle else self._vehicle_id
        return DeviceInfo(
            identifiers={(DOMAIN, self._vehicle_id)},
            name=name,
            manufacturer="Samsara",
        )
