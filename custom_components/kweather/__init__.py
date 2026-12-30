"""The K-Weather integration."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import config_validation as cv, entity_registry as er

from .const import (
    CONF_AREA,
    CONF_SSL_MODE,
    CONF_STATE_MODE,
    CONF_UPDATE_INTERVAL,
    DEFAULT_SSL_MODE,
    DEFAULT_STATE_MODE,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    ITEM_ENTITY_KEYS,
    LAST_UPDATE_ENTITY_KEY,
    PLATFORMS,
    REFRESH_BUTTON_ENTITY_KEY,
    SSL_MODES,
    STATE_MODES,
)
from .coordinator import (
    KWeatherConfigEntry,
    KWeatherDataUpdateCoordinator,
    create_kweather_client,
)
from .entity import build_entity_id

_LOGGER = logging.getLogger(__name__)

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)


def _build_expected_entity_ids(
    entry_id: str,
    area_id: str,
) -> dict[tuple[str, str], str]:
    """Return a mapping of (domain, unique_id) to concise entity_id."""
    mapping: dict[tuple[str, str], str] = {
        (Platform.SENSOR, f"sensor.kweather_{api_key.lower()}"): build_entity_id(
            Platform.SENSOR, area_id, entity_key
        )
        for api_key, entity_key in ITEM_ENTITY_KEYS.items()
    }
    mapping[(Platform.SENSOR, f"{entry_id}_{LAST_UPDATE_ENTITY_KEY}")] = (
        build_entity_id(Platform.SENSOR, area_id, LAST_UPDATE_ENTITY_KEY)
    )
    mapping[(Platform.BUTTON, f"{entry_id}_{REFRESH_BUTTON_ENTITY_KEY}")] = (
        build_entity_id(Platform.BUTTON, area_id, REFRESH_BUTTON_ENTITY_KEY)
    )
    return mapping


@callback
def _async_migrate_entity_ids(
    hass: HomeAssistant,
    entry: KWeatherConfigEntry,
    area_id: str,
) -> None:
    """Migrate existing registry entity IDs to kweather_<area_id>_<key>."""
    entity_registry = er.async_get(hass)
    expected = _build_expected_entity_ids(entry.entry_id, area_id)

    for entity_entry in list(
        er.async_entries_for_config_entry(entity_registry, entry.entry_id)
    ):
        target_entity_id = expected.get(
            (entity_entry.domain, entity_entry.unique_id)
        )
        if target_entity_id is None or entity_entry.entity_id == target_entity_id:
            continue

        if entity_registry.async_get(target_entity_id) is not None:
            _LOGGER.warning(
                "Skipping entity ID migration %s -> %s because target already exists",
                entity_entry.entity_id,
                target_entity_id,
            )
            continue

        try:
            entity_registry.async_update_entity(
                entity_entry.entity_id,
                new_entity_id=target_entity_id,
            )
        except ValueError as err:
            _LOGGER.warning(
                "Failed to migrate entity ID %s -> %s: %s",
                entity_entry.entity_id,
                target_entity_id,
                err,
            )
        else:
            _LOGGER.info(
                "Migrated K-Weather entity ID: %s -> %s",
                entity_entry.entity_id,
                target_entity_id,
            )


async def async_setup_entry(hass: HomeAssistant, entry: KWeatherConfigEntry) -> bool:
    """Set up K-Weather from a config entry."""
    area_id = str(entry.options.get(CONF_AREA, entry.data[CONF_AREA]))
    update_interval_minutes = int(
        entry.options.get(CONF_UPDATE_INTERVAL, DEFAULT_UPDATE_INTERVAL)
    )
    state_mode = str(entry.options.get(CONF_STATE_MODE, DEFAULT_STATE_MODE))
    if state_mode not in STATE_MODES:
        state_mode = DEFAULT_STATE_MODE
    ssl_mode = str(entry.options.get(CONF_SSL_MODE, DEFAULT_SSL_MODE))
    if ssl_mode not in SSL_MODES:
        ssl_mode = DEFAULT_SSL_MODE

    client = create_kweather_client(hass, ssl_mode)
    coordinator = KWeatherDataUpdateCoordinator(
        hass,
        entry=entry,
        client=client,
        area_id=area_id,
        update_interval=timedelta(minutes=update_interval_minutes),
        state_mode=state_mode,
    )

    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    _async_migrate_entity_ids(hass, entry, area_id)
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: KWeatherConfigEntry) -> bool:
    """Unload a K-Weather config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_update_listener(
    hass: HomeAssistant,
    entry: KWeatherConfigEntry,
) -> None:
    """Reload the config entry when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)
