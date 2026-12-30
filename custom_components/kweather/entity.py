"""Base entity for the K-Weather integration."""
from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import CONFIGURATION_URL, DEVICE_NAME, DOMAIN, MANUFACTURER, MODEL
from .coordinator import KWeatherConfigEntry, KWeatherDataUpdateCoordinator


def build_entity_id(platform: str, area_id: str, entity_key: str) -> str:
    """Build a concise Home Assistant entity ID (<platform>.kweather_<area>_<key>)."""
    return f"{platform}.{DOMAIN}_{area_id.lower()}_{entity_key}"


class KWeatherEntity(CoordinatorEntity[KWeatherDataUpdateCoordinator]):
    """Base class shared by K-Weather entities."""

    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: KWeatherDataUpdateCoordinator,
        entry: KWeatherConfigEntry,
        *,
        platform: str,
        entity_key: str,
    ) -> None:
        """Initialize the base K-Weather entity."""
        super().__init__(coordinator)
        self.entity_id = build_entity_id(platform, coordinator.area_id, entity_key)
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=DEVICE_NAME,
            manufacturer=MANUFACTURER,
            model=MODEL,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=CONFIGURATION_URL,
        )
