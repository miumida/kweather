"""Diagnostics support for the K-Weather integration."""
from __future__ import annotations

from typing import Any, Final

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import AREA_CODES, AREA_NAMES
from .coordinator import KWeatherConfigEntry

TO_REDACT: Final[set[str]] = {"api_key", "password", "token"}


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant,
    entry: KWeatherConfigEntry,
) -> dict[str, Any]:
    """Return diagnostics for a K-Weather config entry."""
    coordinator = entry.runtime_data
    data = coordinator.data

    data_summary: dict[str, Any] | None = None
    if data is not None:
        data_summary = {
            "area_code": data.area_code,
            "forecast_date": data.forecast_date,
            "syncdate": data.syncdate,
            "last_updated": (
                data.last_updated.isoformat()
                if data.last_updated is not None
                else None
            ),
            "item_count": len(data.items),
            "items": {
                api_key: {
                    "name": item.name,
                    "factor_raw": item.factor_raw,
                    "factor_value": item.factor_value,
                    "description": item.description,
                }
                for api_key, item in data.items.items()
            },
        }

    return {
        "entry": {
            "title": entry.title,
            "data": async_redact_data(dict(entry.data), TO_REDACT),
            "options": async_redact_data(dict(entry.options), TO_REDACT),
        },
        "coordinator": {
            "area_id": coordinator.area_id,
            "area_code": AREA_CODES.get(coordinator.area_id),
            "area_name": AREA_NAMES.get(coordinator.area_id),
            "state_mode": coordinator.state_mode,
            "update_interval_seconds": (
                coordinator.update_interval.total_seconds()
                if coordinator.update_interval is not None
                else None
            ),
            "last_update_success": coordinator.last_update_success,
            "timeout_seconds": coordinator.client.timeout_seconds,
            "ssl_mode": coordinator.client.ssl_mode,
            "ssl_fallback_active": coordinator.client.ssl_fallback_active,
            "last_ssl_error": coordinator.client.last_ssl_error,
        },
        "data": data_summary,
    }
