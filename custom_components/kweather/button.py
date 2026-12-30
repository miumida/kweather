"""Button platform for the K-Weather integration."""
from __future__ import annotations

from typing import Final

from homeassistant.components.button import ButtonEntity, ButtonEntityDescription
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import REFRESH_BUTTON_ENTITY_KEY
from .coordinator import KWeatherConfigEntry, KWeatherDataUpdateCoordinator
from .entity import KWeatherEntity

REFRESH_BUTTON_DESCRIPTION: Final = ButtonEntityDescription(
    key=REFRESH_BUTTON_ENTITY_KEY,
    translation_key=REFRESH_BUTTON_ENTITY_KEY,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KWeatherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up K-Weather button entities from a config entry."""
    coordinator = entry.runtime_data
    async_add_entities(
        [KWeatherRefreshButton(coordinator, entry, REFRESH_BUTTON_DESCRIPTION)]
    )


class KWeatherRefreshButton(KWeatherEntity, ButtonEntity):
    """Button entity to trigger a manual K-Weather data refresh."""

    def __init__(
        self,
        coordinator: KWeatherDataUpdateCoordinator,
        entry: KWeatherConfigEntry,
        description: ButtonEntityDescription,
    ) -> None:
        """Initialize the K-Weather refresh button."""
        super().__init__(
            coordinator,
            entry,
            platform=Platform.BUTTON,
            entity_key=description.key,
        )
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def available(self) -> bool:
        """Keep the refresh button available so users can retry after failures."""
        return True

    async def async_press(self) -> None:
        """Request a coordinator data refresh."""
        await self.coordinator.async_request_refresh()
