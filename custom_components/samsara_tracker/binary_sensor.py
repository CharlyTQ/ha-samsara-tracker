"""Binary sensor platform for Samsara Vehicle Tracker (engine state)."""
from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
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
    """Set up one binary_sensor per vehicle."""
    coordinator: SamsaraCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = [
        SamsaraEngineSensor(coordinator, vehicle_id)
        for vehicle_id in coordinator.data
    ]
    async_add_entities(entities)


class SamsaraEngineSensor(CoordinatorEntity[SamsaraCoordinator], BinarySensorEntity):
    """Represents one vehicle's engine on/off state."""

    _attr_device_class = BinarySensorDeviceClass.RUNNING

    def __init__(self, coordinator: SamsaraCoordinator, vehicle_id: str) -> None:
        super().__init__(coordinator)
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_engine"
        self._attr_name = f"{coordinator.data[vehicle_id].name} Engine"

    @property
    def is_on(self) -> bool | None:
        """Return True if the engine is on."""
        vehicle = self.coordinator.data.get(self._vehicle_id)
        return vehicle.engine_on if vehicle else None

    @property
    def device_info(self) -> DeviceInfo:
        """Group this entity under a device representing the vehicle."""
        vehicle = self.coordinator.data.get(self._vehicle_id)
        name = vehicle.name if vehicle else self._vehicle_id
        return DeviceInfo(
            identifiers={(DOMAIN, self._vehicle_id)},
            name=name,
            manufacturer="Samsara",
        )
