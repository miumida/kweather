"""Constants for the K-Weather integration."""
from __future__ import annotations

from typing import Final

from homeassistant.const import Platform

from .client import (
    API_BASE_URL,
    AREA_CODES,
    AREA_NAMES,
    DEFAULT_REQUEST_TIMEOUT,
    DEFAULT_SSL_MODE,
    ITEM_LOCAL_NAMES,
    SSL_MODES,
    SSL_MODE_FALLBACK,
    SSL_MODE_IGNORE,
    SSL_MODE_STRICT,
)

DOMAIN: Final = "kweather"
PLATFORMS: Final[list[Platform]] = [Platform.SENSOR, Platform.BUTTON]

MANUFACTURER: Final = "Kweather"
MODEL: Final = "케이웨더 생활지수"
DEVICE_NAME: Final = "케이웨더 생활지수"
CONFIGURATION_URL: Final = "https://weather.kweather.co.kr/weather/life_weather"

CONF_AREA: Final = "area"
CONF_SSL_MODE: Final = "ssl_mode"
CONF_UPDATE_INTERVAL: Final = "update_interval"
CONF_STATE_MODE: Final = "state_mode"

DEFAULT_AREA: Final = "01"
DEFAULT_UPDATE_INTERVAL: Final = 60  # minutes
MIN_UPDATE_INTERVAL: Final = 10  # minutes
MAX_UPDATE_INTERVAL: Final = 1440  # minutes

STATE_MODE_FACTOR: Final = "factor"
STATE_MODE_DESCRIPTION: Final = "description"
DEFAULT_STATE_MODE: Final = STATE_MODE_FACTOR
STATE_MODES: Final[tuple[str, ...]] = (
    STATE_MODE_FACTOR,
    STATE_MODE_DESCRIPTION,
)

# Sensor attribute keys (legacy description typo fixed).
ATTR_NAME: Final = "Name"
ATTR_FACTOR: Final = "Factor"
ATTR_DESCRIPTION: Final = "Description"
ATTR_SYNCDATE: Final = "syncdate"

ITEM_ENTITY_KEYS: Final[dict[str, str]] = {
    "picnic": "picnic",
    "lundary": "laundry",
    "carWash": "car_wash",
    "fire": "fire",
    "fitness": "fitness",
    "pollution": "pollution",
    "spoilage": "spoilage",
    "uv": "uv",
    "cold": "cooling",
    "heat": "heating",
    "discomfort": "discomfort",
    "influ": "flu",
}
LAST_UPDATE_ENTITY_KEY: Final = "last_update"
REFRESH_BUTTON_ENTITY_KEY: Final = "refresh"

__all__ = [
    "API_BASE_URL",
    "AREA_CODES",
    "AREA_NAMES",
    "ATTR_DESCRIPTION",
    "ATTR_FACTOR",
    "ATTR_NAME",
    "ATTR_SYNCDATE",
    "CONF_AREA",
    "CONF_SSL_MODE",
    "CONF_STATE_MODE",
    "CONF_UPDATE_INTERVAL",
    "CONFIGURATION_URL",
    "DEFAULT_AREA",
    "DEFAULT_REQUEST_TIMEOUT",
    "DEFAULT_SSL_MODE",
    "DEFAULT_STATE_MODE",
    "DEFAULT_UPDATE_INTERVAL",
    "DEVICE_NAME",
    "DOMAIN",
    "ITEM_ENTITY_KEYS",
    "ITEM_LOCAL_NAMES",
    "LAST_UPDATE_ENTITY_KEY",
    "MANUFACTURER",
    "MAX_UPDATE_INTERVAL",
    "MIN_UPDATE_INTERVAL",
    "MODEL",
    "PLATFORMS",
    "REFRESH_BUTTON_ENTITY_KEY",
    "SSL_MODES",
    "SSL_MODE_FALLBACK",
    "SSL_MODE_IGNORE",
    "SSL_MODE_STRICT",
    "STATE_MODES",
    "STATE_MODE_DESCRIPTION",
    "STATE_MODE_FACTOR",
]
