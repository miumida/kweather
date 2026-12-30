"""Sensor platform for the K-Weather integration."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Final

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import EntityCategory, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .client import KWeatherIndexItem
from .const import (
    ATTR_DESCRIPTION,
    ATTR_FACTOR,
    ATTR_NAME,
    ATTR_SYNCDATE,
    ITEM_LOCAL_NAMES,
    LAST_UPDATE_ENTITY_KEY,
    STATE_MODE_DESCRIPTION,
    STATE_MODE_FACTOR,
)
from .coordinator import KWeatherConfigEntry, KWeatherDataUpdateCoordinator
from .entity import KWeatherEntity


@dataclass(frozen=True, kw_only=True)
class KWeatherSensorEntityDescription(SensorEntityDescription):
    """Describe a K-Weather life index sensor."""

    api_key: str


SENSOR_DESCRIPTIONS: Final[tuple[KWeatherSensorEntityDescription, ...]] = (
    KWeatherSensorEntityDescription(
        key="picnic",
        translation_key="picnic",
        api_key="picnic",
    ),
    KWeatherSensorEntityDescription(
        key="laundry",
        translation_key="laundry",
        api_key="lundary",
    ),
    KWeatherSensorEntityDescription(
        key="car_wash",
        translation_key="car_wash",
        api_key="carWash",
    ),
    KWeatherSensorEntityDescription(
        key="fire",
        translation_key="fire",
        api_key="fire",
    ),
    KWeatherSensorEntityDescription(
        key="fitness",
        translation_key="fitness",
        api_key="fitness",
    ),
    KWeatherSensorEntityDescription(
        key="pollution",
        translation_key="pollution",
        api_key="pollution",
    ),
    KWeatherSensorEntityDescription(
        key="spoilage",
        translation_key="spoilage",
        api_key="spoilage",
    ),
    KWeatherSensorEntityDescription(
        key="uv",
        translation_key="uv",
        api_key="uv",
    ),
    KWeatherSensorEntityDescription(
        key="cooling",
        translation_key="cooling",
        api_key="cold",
    ),
    KWeatherSensorEntityDescription(
        key="heating",
        translation_key="heating",
        api_key="heat",
    ),
    KWeatherSensorEntityDescription(
        key="discomfort",
        translation_key="discomfort",
        api_key="discomfort",
    ),
    KWeatherSensorEntityDescription(
        key="flu",
        translation_key="flu",
        api_key="influ",
    ),
)

LAST_UPDATE_SENSOR_DESCRIPTION: Final = SensorEntityDescription(
    key=LAST_UPDATE_ENTITY_KEY,
    translation_key=LAST_UPDATE_ENTITY_KEY,
    device_class=SensorDeviceClass.TIMESTAMP,
    entity_category=EntityCategory.DIAGNOSTIC,
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KWeatherConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up K-Weather sensor entities from a config entry."""
    coordinator = entry.runtime_data
    entities: list[SensorEntity] = [
        KWeatherSensor(coordinator, entry, description)
        for description in SENSOR_DESCRIPTIONS
    ]
    entities.append(
        KWeatherLastUpdateSensor(coordinator, entry, LAST_UPDATE_SENSOR_DESCRIPTION)
    )
    async_add_entities(entities)


class KWeatherSensor(KWeatherEntity, SensorEntity):
    """Representation of a K-Weather life weather index sensor."""

    entity_description: KWeatherSensorEntityDescription

    def __init__(
        self,
        coordinator: KWeatherDataUpdateCoordinator,
        entry: KWeatherConfigEntry,
        description: KWeatherSensorEntityDescription,
    ) -> None:
        """Initialize the K-Weather sensor."""
        super().__init__(
            coordinator,
            entry,
            platform=Platform.SENSOR,
            entity_key=description.key,
        )
        self.entity_description = description
        # Preserve legacy unique_id format so existing entity registries stay intact.
        self._attr_unique_id = f"sensor.kweather_{description.api_key.lower()}"
        self._state_mode = coordinator.state_mode
        # Avoid MEASUREMENT state_class when emitting string descriptions (HA raises ValueError).
        self._attr_state_class = (
            SensorStateClass.MEASUREMENT
            if self._state_mode == STATE_MODE_FACTOR
            else None
        )

    @property
    def _current_item(self) -> KWeatherIndexItem | None:
        """Return the latest parsed item for this sensor."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.items.get(self.entity_description.api_key)

    @property
    def native_value(self) -> int | str | None:
        """Return the numeric factor or description text based on options."""
        item = self._current_item
        if item is None:
            return None
        if self._state_mode == STATE_MODE_DESCRIPTION:
            return None if item.description == "-" else item.description
        return item.factor_value

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return backward-compatible state attributes."""
        data = self.coordinator.data
        item = self._current_item
        api_key = self.entity_description.api_key
        syncdate = data.syncdate if data and data.syncdate else "-"

        if item is None:
            return {
                ATTR_NAME: ITEM_LOCAL_NAMES[api_key],
                ATTR_FACTOR: "-",
                ATTR_DESCRIPTION: "-",
                ATTR_SYNCDATE: syncdate,
            }

        return {
            ATTR_NAME: item.name,
            ATTR_FACTOR: item.factor_raw,
            ATTR_DESCRIPTION: item.description,
            ATTR_SYNCDATE: syncdate,
        }


class KWeatherLastUpdateSensor(KWeatherEntity, SensorEntity):
    """Diagnostic sensor reporting the last successful K-Weather update time."""

    def __init__(
        self,
        coordinator: KWeatherDataUpdateCoordinator,
        entry: KWeatherConfigEntry,
        description: SensorEntityDescription,
    ) -> None:
        """Initialize the K-Weather last update sensor."""
        super().__init__(
            coordinator,
            entry,
            platform=Platform.SENSOR,
            entity_key=description.key,
        )
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"

    @property
    def native_value(self) -> datetime | None:
        """Return the timezone-aware timestamp of the last successful update."""
        if self.coordinator.data is None:
            return None
        return self.coordinator.data.last_updated

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return metadata associated with the last successful update."""
        data = self.coordinator.data
        if data is None:
            return {}
        return {
            "area_code": data.area_code,
            "area_name": data.area_name,
            "forecast_date": data.forecast_date,
            "syncdate": data.syncdate or "-",
        }
