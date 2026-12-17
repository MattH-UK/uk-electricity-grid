"""Data update coordinator for UK Electricity Grid."""

from datetime import UTC, datetime, timedelta
import asyncio
import logging

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import ELEXON_BASE_URL, NESO_BASE_URL, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

INTERCONNECTORS = {
    "Eleclink": "Eleclink (INTELEC)",
    "Ireland East West": "Ireland(East-West)",
    "France IFA": "France(IFA)",
    "Greenlink": "Ireland (Greenlink)",
    "France IFA2": "IFA2 (INTIFA2)",
    "Moyle": "Northern Ireland(Moyle)",
    "BritNed": "Netherlands(BritNed)",
    "Nemo": "Belgium (Nemolink)",
    "North Sea Link": "North Sea Link (INTNSL)",
    "Viking Link": "Denmark (Viking link)",
}

FUEL_TYPES = {
    "CCGT": "CCGT",
    "OCGT": "OCGT",
    "Wind": "WIND",
    "Nuclear": "NUCLEAR",
    "Biomass": "BIOMASS",
    "Coal": "COAL",
    "Hydro": "NPSHYD",
    "Pumped Storage": "PS",
    "Oil": "OIL",
    "Other": "OTHER",
}


def _utc_string(value: datetime) -> str:
    """Return a UTC timestamp accepted by the Elexon API."""
    return value.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _rows(response) -> list[dict]:
    """Extract rows from either a bare-list or metadata-wrapped API response."""
    if isinstance(response, list):
        return response
    if isinstance(response, dict) and isinstance(response.get("data"), list):
        return response["data"]
    return []


class UkElectricityGridCoordinator(DataUpdateCoordinator[dict]):
    """Fetch and normalize data from NESO and Elexon independently."""

    def __init__(self, hass: HomeAssistant) -> None:
        self.session = async_get_clientsession(hass)
        super().__init__(
            hass,
            _LOGGER,
            name="UK Electricity Grid",
            update_interval=SCAN_INTERVAL,
        )

    async def _get_json(self, url: str):
        """Fetch JSON from a public API."""
        try:
            async with self.session.get(
                url, timeout=aiohttp.ClientTimeout(total=20)
            ) as response:
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Unable to fetch {url}: {err}") from err

    async def _async_update_data(self) -> dict:
        """Update each source independently, retaining its last good data."""
        now = datetime.now(UTC)
        two_hours_ago = _utc_string(now - timedelta(hours=2))
        now_string = _utc_string(now)

        urls = {
            "carbon": f"{NESO_BASE_URL}/intensity",
            "generation": f"{NESO_BASE_URL}/generation",
            "fuel_output": f"{ELEXON_BASE_URL}/generation/outturn/current?format=json",
            "demand": f"{ELEXON_BASE_URL}/demand/outturn/summary",
            "price": (
                f"{ELEXON_BASE_URL}/balancing/pricing/market-index"
                f"?from={two_hours_ago}&to={now_string}&dataProviders=APXMIDP&format=json"
            ),
            "interconnectors": (
                f"{ELEXON_BASE_URL}/generation/outturn/interconnectors"
                f"?publishDateTimeFrom={two_hours_ago}&publishDateTimeTo={now_string}&format=json"
            ),
        }

        # A failure from one provider must not block successful providers.
        keys = list(urls)
        responses = await asyncio.gather(
            *(self._get_json(urls[key]) for key in keys),
            return_exceptions=True,
        )
        results = dict(zip(keys, responses))
        previous = self.data or {}

        data = {
            "carbon_intensity": previous.get("carbon_intensity"),
            "carbon_actual": previous.get("carbon_actual"),
            "carbon_index": previous.get("carbon_index"),
            "carbon_updated": previous.get("carbon_updated"),
            "generation_mix": previous.get("generation_mix", {}),
            "generation_updated": previous.get("generation_updated"),
            "fuel_output": previous.get("fuel_output", {}),
            "demand": previous.get("demand"),
            "wholesale_price": previous.get("wholesale_price"),
            "wholesale_period": previous.get("wholesale_period"),
            "interconnector_flows": previous.get("interconnector_flows", {}),
            "interconnector_updated": previous.get("interconnector_updated"),
            "source_status": previous.get("source_status", {}),
            "source_last_success": previous.get("source_last_success", {}),
            "imports": previous.get("imports", 0),
            "exports": previous.get("exports", 0),
            "net_flow": previous.get("net_flow", 0),
        }
        source_status = dict(data["source_status"])
        source_last_success = dict(data["source_last_success"])

        def failed(source: str, error: Exception) -> None:
            """Record a provider failure without discarding its last good values."""
            source_status[source] = "unavailable"
            _LOGGER.warning("UK Electricity Grid %s update failed: %s", source, error)

        def succeeded(source: str) -> None:
            """Record a successful provider update and its timestamp."""
            source_status[source] = "online"
            source_last_success[source] = now.isoformat()

        # NESO carbon intensity
        response = results["carbon"]
        if isinstance(response, Exception):
            failed("carbon_intensity", response)
        else:
            try:
                row = response["data"][0]
                intensity = row["intensity"]
                data.update(
                    carbon_intensity=intensity.get("forecast"),
                    carbon_actual=intensity.get("actual"),
                    carbon_index=intensity.get("index"),
                    carbon_updated=row.get("from"),
                )
                succeeded("carbon_intensity")
            except (KeyError, IndexError, TypeError) as err:
                failed("carbon_intensity", err)

        # NESO generation mix
        response = results["generation"]
        if isinstance(response, Exception):
            failed("generation_mix", response)
        else:
            try:
                generation = response["data"]
                data["generation_mix"] = {
                    row["fuel"].lower(): float(row["perc"])
                    for row in generation.get("generationmix", [])
                }
                data["generation_updated"] = generation.get("to")
                succeeded("generation_mix")
            except (KeyError, TypeError, ValueError) as err:
                failed("generation_mix", err)

        # Elexon current generation by fuel
        response = results["fuel_output"]
        if isinstance(response, Exception):
            failed("fuel_output", response)
        else:
            try:
                rows = _rows(response)
                data["fuel_output"] = {
                    label: float(next(
                        (
                            row.get("currentUsage", 0)
                            for row in rows
                            if row.get("fuelType") == fuel_code
                        ),
                        0,
                    ) or 0)
                    for label, fuel_code in FUEL_TYPES.items()
                }
                succeeded("fuel_output")
            except (TypeError, ValueError) as err:
                failed("fuel_output", err)

        # Elexon national demand
        response = results["demand"]
        if isinstance(response, Exception):
            failed("demand", response)
        else:
            try:
                rows = _rows(response)
                if rows and rows[-1].get("demand") is not None:
                    data["demand"] = float(rows[-1]["demand"])
                else:
                    raise ValueError("No demand readings returned")
                succeeded("demand")
            except (KeyError, TypeError, ValueError) as err:
                failed("demand", err)

        # Elexon APX wholesale price
        response = results["price"]
        if isinstance(response, Exception):
            failed("wholesale_price", response)
        else:
            try:
                rows = _rows(response)
                if not rows:
                    raise ValueError("No wholesale price periods returned")
                latest = max(rows, key=lambda row: row.get("startTime", ""))
                data["wholesale_price"] = latest.get("price")
                data["wholesale_period"] = latest.get("startTime")
                succeeded("wholesale_price")
            except (TypeError, ValueError) as err:
                failed("wholesale_price", err)

        # Elexon interconnector flows
        response = results["interconnectors"]
        if isinstance(response, Exception):
            failed("interconnectors", response)
        else:
            try:
                rows = _rows(response)
                latest_by_name = {}
                for row in sorted(rows, key=lambda item: item.get("startTime", "")):
                    latest_by_name[row.get("interconnectorName")] = row

                flows = {
                    label: float(latest_by_name[source]["generation"])
                    for label, source in INTERCONNECTORS.items()
                    if source in latest_by_name
                    and latest_by_name[source].get("generation") is not None
                }
                if not flows:
                    raise ValueError("No interconnector flow readings returned")
                data["interconnector_flows"] = flows
                data["interconnector_updated"] = max(
                    (row.get("publishTime", "") for row in rows),
                    default=None,
                )
                data["imports"] = sum(value for value in flows.values() if value > 0)
                data["exports"] = sum(abs(value) for value in flows.values() if value < 0)
                data["net_flow"] = sum(flows.values())
                succeeded("interconnectors")
            except (KeyError, TypeError, ValueError) as err:
                failed("interconnectors", err)

        data["source_status"] = source_status
        data["source_last_success"] = source_last_success

        if not any(status == "online" for status in source_status.values()):
            raise UpdateFailed("All UK Electricity Grid data sources are unavailable")

        return data
