"""Shared parts of the Samsara entities."""
from __future__ import annotations

from collections.abc import Callable

from homeassistant.core import callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .api import VehicleData
from .const import DOMAIN
from .coordinator import SamsaraConfigEntry, SamsaraCoordinator


class SamsaraEntity(CoordinatorEntity[SamsaraCoordinator]):
    """One entity of one vehicle."""

    _attr_has_entity_name = True

    def __init__(
        self, coordinator: SamsaraCoordinator, vehicle_id: str, key: str
    ) -> None:
        super().__init__(coordinator)
        self._vehicle_id = vehicle_id
        self._attr_unique_id = f"{vehicle_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, vehicle_id)},
            name=self.vehicle.name,
            manufacturer="Samsara",
        )

    @property
    def available(self) -> bool:
        """Be unavailable when Samsara no longer lists the vehicle."""
        return super().available and self._vehicle_id in self.coordinator.data

    @property
    def vehicle(self) -> VehicleData:
        """Return the vehicle's latest data. Only valid while available."""
        return self.coordinator.data[self._vehicle_id]


def add_vehicle_entities(
    entry: SamsaraConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
    entity_class: Callable[[SamsaraCoordinator, str], SamsaraEntity],
) -> None:
    """Add entities for the current vehicles, and for new ones as they appear."""
    coordinator = entry.runtime_data
    known: set[str] = set()

    @callback
    def add_new() -> None:
        new = coordinator.data.keys() - known
        if new:
            known.update(new)
            async_add_entities(
                entity_class(coordinator, vehicle_id) for vehicle_id in sorted(new)
            )

    add_new()
    entry.async_on_unload(coordinator.async_add_listener(add_new))
