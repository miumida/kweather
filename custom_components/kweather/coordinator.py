"""DataUpdateCoordinator for the K-Weather integration."""
from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .client import (
    DEFAULT_SSL_MODE,
    KWeatherClient,
    KWeatherError,
    KWeatherLifeData,
    SSL_MODES,
    SSL_MODE_FALLBACK,
    SSL_MODE_IGNORE,
    SSL_MODE_STRICT,
)
from .const import DEFAULT_STATE_MODE, DOMAIN

_LOGGER = logging.getLogger(__name__)

type KWeatherConfigEntry = ConfigEntry[KWeatherDataUpdateCoordinator]


def create_kweather_client(
    hass: HomeAssistant,
    ssl_mode: str = DEFAULT_SSL_MODE,
) -> KWeatherClient:
    """Create a KWeatherClient with Home Assistant shared aiohttp sessions."""
    normalized = ssl_mode if ssl_mode in SSL_MODES else DEFAULT_SSL_MODE
    if normalized == SSL_MODE_IGNORE:
        return KWeatherClient(
            async_get_clientsession(hass, verify_ssl=False),
            ssl_mode=normalized,
        )
    if normalized == SSL_MODE_FALLBACK:
        return KWeatherClient(
            async_get_clientsession(hass, verify_ssl=True),
            ssl_mode=normalized,
            fallback_session=async_get_clientsession(hass, verify_ssl=False),
        )
    return KWeatherClient(
        async_get_clientsession(hass, verify_ssl=True),
        ssl_mode=SSL_MODE_STRICT,
    )


class KWeatherDataUpdateCoordinator(DataUpdateCoordinator[KWeatherLifeData]):
    """Coordinate polling updates for K-Weather life weather indices."""

    config_entry: KWeatherConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: KWeatherConfigEntry,
        client: KWeatherClient,
        area_id: str,
        update_interval: timedelta,
        state_mode: str = DEFAULT_STATE_MODE,
    ) -> None:
        """Initialize the K-Weather coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=update_interval,
        )
        self.client = client
        self.area_id = area_id
        self.state_mode = state_mode

    async def _async_update_data(self) -> KWeatherLifeData:
        """Fetch the latest life weather data from the K-Weather API."""
        now = dt_util.now()
        syncdate = now.strftime("%Y-%m-%d %H:%M:%S")
        try:
            return await self.client.async_get_life_factors(
                self.area_id,
                syncdate=syncdate,
                last_updated=now,
            )
        except KWeatherError as err:
            raise UpdateFailed(f"Error communicating with K-Weather API: {err}") from err
