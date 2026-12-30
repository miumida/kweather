"""Async HTTP client and response parser for the K-Weather API."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import logging
from typing import Any, Final

import aiohttp

_LOGGER = logging.getLogger(__name__)

API_BASE_URL: Final = (
    "https://weather.kweather.co.kr/weather/life_weather/get_life_factor_list/{area_code}"
)
DEFAULT_REQUEST_TIMEOUT: Final = 30

SSL_MODE_FALLBACK: Final = "fallback"
SSL_MODE_STRICT: Final = "strict"
SSL_MODE_IGNORE: Final = "ignore"
DEFAULT_SSL_MODE: Final = SSL_MODE_FALLBACK
SSL_MODES: Final[tuple[str, ...]] = (
    SSL_MODE_FALLBACK,
    SSL_MODE_STRICT,
    SSL_MODE_IGNORE,
)

AREA_CODES: Final[dict[str, str]] = {
    "01": "11B00000",  # 서울/경기
    "02": "11D10000",  # 강원영서
    "03": "11D20000",  # 강원영동
    "04": "11C10000",  # 충청북도
    "05": "11C20000",  # 충청남도
    "06": "11H10000",  # 경상북도
    "07": "11H20000",  # 경상남도
    "08": "11F10000",  # 전라북도
    "09": "11F20000",  # 전라남도
    "10": "11G00000",  # 제주도
}

AREA_NAMES: Final[dict[str, str]] = {
    "01": "서울/경기",
    "02": "강원영서",
    "03": "강원영동",
    "04": "충청북도",
    "05": "충청남도",
    "06": "경상북도",
    "07": "경상남도",
    "08": "전라북도",
    "09": "전라남도",
    "10": "제주도",
}

# API keys intentionally preserve upstream spellings such as "lundary" and "carWash".
ITEM_LOCAL_NAMES: Final[dict[str, str]] = {
    "picnic": "나들이",
    "lundary": "빨래",
    "carWash": "세차",
    "fire": "불조심",
    "fitness": "운동",
    "pollution": "공해",
    "spoilage": "부패",
    "uv": "자외선",
    "cold": "냉방",
    "heat": "난방",
    "discomfort": "불쾌",
    "influ": "감기",
}

# Upstream API contains typos such as "Discription" and "fireDiscrption".
DESCRIPTION_SUFFIXES: Final[tuple[str, ...]] = (
    "Discription",
    "Discrption",
    "Description",
)


class KWeatherError(Exception):
    """Base exception for K-Weather API errors."""


class KWeatherConnectionError(KWeatherError):
    """Raised when communicating with or parsing the K-Weather API fails."""


class KWeatherSSLError(KWeatherConnectionError):
    """Raised when SSL/TLS certificate verification fails."""


class KWeatherInvalidAreaError(KWeatherError):
    """Raised when an unsupported area identifier is requested."""


@dataclass(frozen=True, slots=True)
class KWeatherIndexItem:
    """Parsed life weather index entry for a single category."""

    api_key: str
    name: str
    factor_raw: str
    factor_value: int | None
    description: str


@dataclass(frozen=True, slots=True)
class KWeatherLifeData:
    """Parsed K-Weather life weather payload for a region."""

    area_id: str
    area_code: str
    area_name: str
    forecast_date: str | None
    items: dict[str, KWeatherIndexItem]
    syncdate: str | None = None
    last_updated: datetime | None = None


def parse_factor_value(raw: Any) -> tuple[str, int | None]:
    """Parse a raw factor value into its display string and optional integer."""
    if raw is None:
        return ("-", None)

    text = str(raw).strip()
    if not text or text == "-":
        return ("-", None)

    try:
        return (text, int(text))
    except ValueError:
        return (text, None)


def extract_item_description(payload: dict[str, Any], api_key: str) -> str:
    """Extract an item's description while handling upstream key typos."""
    for suffix in DESCRIPTION_SUFFIXES:
        value = payload.get(f"{api_key}{suffix}")
        if value is not None:
            text = str(value).strip()
            if text:
                return text
    return "-"


def parse_life_factors(
    payload: Any,
    area_id: str,
    syncdate: str | None = None,
    last_updated: datetime | None = None,
) -> KWeatherLifeData:
    """Parse a raw K-Weather API JSON response into structured data."""
    if area_id not in AREA_CODES:
        raise KWeatherInvalidAreaError(f"Unsupported K-Weather area ID: {area_id}")

    if not isinstance(payload, dict):
        raise KWeatherConnectionError("Unexpected K-Weather API response format")

    area_code_raw = payload.get("areacode")
    area_code = str(area_code_raw).strip() if area_code_raw else AREA_CODES[area_id]

    forecast_date_raw = payload.get("date")
    forecast_date = str(forecast_date_raw).strip() if forecast_date_raw is not None else None
    if forecast_date == "":
        forecast_date = None

    items: dict[str, KWeatherIndexItem] = {}
    for api_key, local_name in ITEM_LOCAL_NAMES.items():
        factor_raw, factor_value = parse_factor_value(payload.get(f"{api_key}Factor"))
        description = extract_item_description(payload, api_key)
        # Always use local Korean names because upstream *Name fields contain mojibake.
        items[api_key] = KWeatherIndexItem(
            api_key=api_key,
            name=local_name,
            factor_raw=factor_raw,
            factor_value=factor_value,
            description=description,
        )

    return KWeatherLifeData(
        area_id=area_id,
        area_code=area_code,
        area_name=AREA_NAMES[area_id],
        forecast_date=forecast_date,
        items=items,
        syncdate=syncdate,
        last_updated=last_updated,
    )


class KWeatherClient:
    """Asynchronous client for fetching K-Weather life weather indices."""

    def __init__(
        self,
        session: aiohttp.ClientSession,
        timeout: int = DEFAULT_REQUEST_TIMEOUT,
        *,
        ssl_mode: str = DEFAULT_SSL_MODE,
        fallback_session: aiohttp.ClientSession | None = None,
    ) -> None:
        """Initialize the K-Weather API client."""
        self._session = session
        self._timeout = aiohttp.ClientTimeout(total=timeout)
        self._ssl_mode = ssl_mode if ssl_mode in SSL_MODES else DEFAULT_SSL_MODE
        self._fallback_session = fallback_session
        self._ssl_fallback_active = False
        self._last_ssl_error: str | None = None

    @property
    def timeout_seconds(self) -> float | None:
        """Return the configured request timeout in seconds."""
        return self._timeout.total

    @property
    def ssl_mode(self) -> str:
        """Return the configured SSL verification mode."""
        return self._ssl_mode

    @property
    def ssl_fallback_active(self) -> bool:
        """Return True when currently falling back to unverified TLS."""
        return self._ssl_fallback_active

    @property
    def last_ssl_error(self) -> str | None:
        """Return the most recent SSL verification error message, if any."""
        return self._last_ssl_error

    async def _async_fetch_json(
        self,
        session: aiohttp.ClientSession,
        url: str,
        area_id: str,
    ) -> Any:
        """Perform a GET request on the given session and decode JSON."""
        try:
            async with session.get(url, timeout=self._timeout) as response:
                response.raise_for_status()
                return await response.json(content_type=None)
        except TimeoutError as err:
            _LOGGER.debug(
                "Timeout fetching K-Weather data for area %s: %s",
                area_id,
                err,
            )
            raise KWeatherConnectionError(
                f"Timeout communicating with K-Weather API for area {area_id}"
            ) from err
        except (
            aiohttp.ClientConnectorCertificateError,
            aiohttp.ClientConnectorSSLError,
        ) as err:
            _LOGGER.debug(
                "SSL verification error fetching K-Weather data for area %s: %s",
                area_id,
                err,
            )
            raise KWeatherSSLError(
                f"SSL certificate verification failed for K-Weather API: {err}"
            ) from err
        except aiohttp.ClientError as err:
            _LOGGER.debug(
                "HTTP error fetching K-Weather data for area %s: %s",
                area_id,
                err,
            )
            raise KWeatherConnectionError(
                f"Error communicating with K-Weather API for area {area_id}: {err}"
            ) from err
        except ValueError as err:
            _LOGGER.debug(
                "Invalid JSON from K-Weather API for area %s: %s",
                area_id,
                err,
            )
            raise KWeatherConnectionError(
                f"Invalid JSON response from K-Weather API for area {area_id}"
            ) from err

    async def async_get_life_factors(
        self,
        area_id: str,
        syncdate: str | None = None,
        last_updated: datetime | None = None,
    ) -> KWeatherLifeData:
        """Fetch and parse life weather indices for the given area ID."""
        area_code = AREA_CODES.get(area_id)
        if area_code is None:
            raise KWeatherInvalidAreaError(f"Unsupported K-Weather area ID: {area_id}")

        url = API_BASE_URL.format(area_code=area_code)
        _LOGGER.debug("Requesting K-Weather life factors: area=%s url=%s", area_id, url)

        if self._ssl_mode == SSL_MODE_FALLBACK:
            try:
                payload = await self._async_fetch_json(self._session, url, area_id)
            except KWeatherSSLError as ssl_err:
                self._last_ssl_error = str(ssl_err)
                if self._fallback_session is None:
                    raise
                payload = await self._async_fetch_json(
                    self._fallback_session,
                    url,
                    area_id,
                )
                if not self._ssl_fallback_active:
                    _LOGGER.warning(
                        "K-Weather SSL certificate verification failed (%s); "
                        "falling back to unverified TLS until certificate recovers",
                        ssl_err,
                    )
                self._ssl_fallback_active = True
            else:
                if self._ssl_fallback_active:
                    _LOGGER.info(
                        "K-Weather SSL verification recovered; "
                        "resumed verified TLS requests"
                    )
                self._ssl_fallback_active = False
                self._last_ssl_error = None
        elif self._ssl_mode == SSL_MODE_STRICT:
            try:
                payload = await self._async_fetch_json(self._session, url, area_id)
            except KWeatherSSLError as ssl_err:
                self._ssl_fallback_active = False
                self._last_ssl_error = str(ssl_err)
                raise
            else:
                self._ssl_fallback_active = False
                self._last_ssl_error = None
        else:
            payload = await self._async_fetch_json(self._session, url, area_id)
            self._ssl_fallback_active = False
            self._last_ssl_error = None

        data = parse_life_factors(
            payload,
            area_id=area_id,
            syncdate=syncdate,
            last_updated=last_updated,
        )
        _LOGGER.debug(
            "Received K-Weather life factors: area=%s date=%s items=%s",
            area_id,
            data.forecast_date,
            len(data.items),
        )
        return data
