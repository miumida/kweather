"""Config flow and options flow for K-Weather."""
from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectOptionDict,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)

from .client import (
    KWeatherConnectionError,
    KWeatherInvalidAreaError,
    KWeatherSSLError,
)
from .const import (
    AREA_NAMES,
    CONF_AREA,
    CONF_SSL_MODE,
    CONF_STATE_MODE,
    CONF_UPDATE_INTERVAL,
    DEFAULT_AREA,
    DEFAULT_SSL_MODE,
    DEFAULT_STATE_MODE,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    MAX_UPDATE_INTERVAL,
    MIN_UPDATE_INTERVAL,
    SSL_MODES,
    STATE_MODES,
)
from .coordinator import create_kweather_client

_LOGGER = logging.getLogger(__name__)


def _build_area_selector() -> SelectSelector:
    """Build a dropdown selector for supported K-Weather regions."""
    options = [
        SelectOptionDict(value=area_id, label=area_name)
        for area_id, area_name in AREA_NAMES.items()
    ]
    return SelectSelector(
        SelectSelectorConfig(
            options=options,
            mode=SelectSelectorMode.DROPDOWN,
        )
    )


def _build_state_mode_selector() -> SelectSelector:
    """Build a dropdown selector for sensor state display mode."""
    return SelectSelector(
        SelectSelectorConfig(
            options=list(STATE_MODES),
            mode=SelectSelectorMode.DROPDOWN,
            translation_key=CONF_STATE_MODE,
        )
    )


def _build_ssl_mode_selector() -> SelectSelector:
    """Build a dropdown selector for SSL certificate verification mode."""
    return SelectSelector(
        SelectSelectorConfig(
            options=list(SSL_MODES),
            mode=SelectSelectorMode.DROPDOWN,
            translation_key=CONF_SSL_MODE,
        )
    )


async def _async_validate_area(
    hass: HomeAssistant,
    area_id: str,
    ssl_mode: str = DEFAULT_SSL_MODE,
) -> None:
    """Validate that the selected region responds from the K-Weather API."""
    client = create_kweather_client(hass, ssl_mode)
    await client.async_get_life_factors(area_id)


class KWeatherConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for K-Weather."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> KWeatherOptionsFlow:
        """Return the options flow handler."""
        return KWeatherOptionsFlow()

    async def async_step_user(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Handle the initial configuration step."""
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")

        errors: dict[str, str] = {}
        suggested_area = DEFAULT_AREA

        if user_input is not None:
            area_id = str(user_input[CONF_AREA])
            suggested_area = area_id
            try:
                await _async_validate_area(self.hass, area_id)
            except KWeatherInvalidAreaError:
                errors["base"] = "invalid_area"
            except KWeatherSSLError:
                errors["base"] = "ssl_error"
            except KWeatherConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during K-Weather setup")
                errors["base"] = "unknown"
            else:
                await self.async_set_unique_id(f"kweather-area-{area_id}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=AREA_NAMES[area_id],
                    data={CONF_AREA: area_id},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_AREA, default=suggested_area): _build_area_selector(),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)


class KWeatherOptionsFlow(OptionsFlow):
    """Handle options flow for K-Weather."""

    async def async_step_init(
        self,
        user_input: dict[str, Any] | None = None,
    ) -> ConfigFlowResult:
        """Manage K-Weather options."""
        errors: dict[str, str] = {}
        current_area = str(
            self.config_entry.options.get(
                CONF_AREA,
                self.config_entry.data.get(CONF_AREA, DEFAULT_AREA),
            )
        )
        current_interval = int(
            self.config_entry.options.get(
                CONF_UPDATE_INTERVAL,
                DEFAULT_UPDATE_INTERVAL,
            )
        )
        current_state_mode = str(
            self.config_entry.options.get(
                CONF_STATE_MODE,
                DEFAULT_STATE_MODE,
            )
        )
        if current_state_mode not in STATE_MODES:
            current_state_mode = DEFAULT_STATE_MODE
        current_ssl_mode = str(
            self.config_entry.options.get(
                CONF_SSL_MODE,
                DEFAULT_SSL_MODE,
            )
        )
        if current_ssl_mode not in SSL_MODES:
            current_ssl_mode = DEFAULT_SSL_MODE

        suggested_area = current_area
        suggested_interval = current_interval
        suggested_state_mode = current_state_mode
        suggested_ssl_mode = current_ssl_mode

        if user_input is not None:
            area_id = str(user_input[CONF_AREA])
            update_interval = int(user_input[CONF_UPDATE_INTERVAL])
            state_mode = str(user_input.get(CONF_STATE_MODE, DEFAULT_STATE_MODE))
            if state_mode not in STATE_MODES:
                state_mode = DEFAULT_STATE_MODE
            ssl_mode = str(user_input.get(CONF_SSL_MODE, DEFAULT_SSL_MODE))
            if ssl_mode not in SSL_MODES:
                ssl_mode = DEFAULT_SSL_MODE
            suggested_area = area_id
            suggested_interval = update_interval
            suggested_state_mode = state_mode
            suggested_ssl_mode = ssl_mode

            try:
                await _async_validate_area(self.hass, area_id, ssl_mode)
            except KWeatherInvalidAreaError:
                errors["base"] = "invalid_area"
            except KWeatherSSLError:
                errors["base"] = "ssl_error"
            except KWeatherConnectionError:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected error during K-Weather options update")
                errors["base"] = "unknown"
            else:
                if area_id != current_area:
                    self.hass.config_entries.async_update_entry(
                        self.config_entry,
                        title=AREA_NAMES[area_id],
                    )
                return self.async_create_entry(
                    title="",
                    data={
                        CONF_AREA: area_id,
                        CONF_UPDATE_INTERVAL: update_interval,
                        CONF_STATE_MODE: state_mode,
                        CONF_SSL_MODE: ssl_mode,
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_AREA, default=suggested_area): _build_area_selector(),
                vol.Required(
                    CONF_UPDATE_INTERVAL,
                    default=suggested_interval,
                ): vol.All(
                    NumberSelector(
                        NumberSelectorConfig(
                            min=MIN_UPDATE_INTERVAL,
                            max=MAX_UPDATE_INTERVAL,
                            step=5,
                            mode=NumberSelectorMode.BOX,
                            unit_of_measurement="min",
                        )
                    ),
                    vol.Coerce(int),
                    vol.Range(min=MIN_UPDATE_INTERVAL, max=MAX_UPDATE_INTERVAL),
                ),
                vol.Required(
                    CONF_STATE_MODE,
                    default=suggested_state_mode,
                ): _build_state_mode_selector(),
                vol.Required(
                    CONF_SSL_MODE,
                    default=suggested_ssl_mode,
                ): _build_ssl_mode_selector(),
            }
        )
        return self.async_show_form(step_id="init", data_schema=schema, errors=errors)
