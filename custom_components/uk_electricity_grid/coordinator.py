"""Data update coordinator for UK Electricity Grid."""

from datetime import UTC, datetime, timedelta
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


class UkElectricityGridCoordinator(DataUpdateCoordinator[dict]):
    """Fetch and normalize data from NESO and Elexon."""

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
            async with self.session.get(url, timeout=aiohttp.ClientTimeout(total=20)) as response:
                response.raise_for_status()
                return await response.json()
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise UpdateFailed(f"Unable to fetch {url}: {err}") from err

    async def _async_update_data(self) -> dict:
        """Fetch all source data and normalize it for entities."""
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

        results = {}
        for key, url in urls.items():
            results[key] = await self._get_json(url)

        try:
            carbon_row = results["carbon"]["data"][0]
            generation = results["generation"]["data"]
            mix_rows = generation.get("generationmix", [])
            mix = {row["fuel"].lower(): float(row["perc"]) for row in mix_rows}

            fuel_rows = results["fuel_output"]
            fuel_output = {
                label: float(next(
                    (row.get("currentUsage", 0) for row in fuel_rows if row.get("fuelType") == fuel_code),
                    0,
                ) or 0)
                for label, fuel_code in FUEL_TYPES.items()
            }

            demand_response = results["demand"]
            # The summary endpoint may return either a bare list or a
            # metadata wrapper containing the rows under "data".
            demand_rows = (
                demand_response.get("data", [])
                if isinstance(demand_response, dict)
                else demand_response
            )
            demand = (
                float(demand_rows[-1]["demand"])
                if demand_rows and demand_rows[-1].get("demand") is not None
                else None
            )

            price_rows = results["price"].get("data", [])
            latest_price = price_rows[-1] if price_rows else {}

            interconnector_rows = results["interconnectors"].get("data", [])
            latest_by_name = {}
            for row in sorted(interconnector_rows, key=lambda item: item.get("startTime", "")):
                latest_by_name[row.get("interconnectorName")] = row

            flows = {
                label: float(latest_by_name[source]["generation"])
                for label, source in INTERCONNECTORS.items()
                if source in latest_by_name and latest_by_name[source].get("generation") is not None
            }
        except (KeyError, IndexError, TypeError, ValueError) as err:
            raise UpdateFailed(f"Unexpected response format from grid data API: {err}") from err

        imports = sum(value for value in flows.values() if value > 0)
        exports = sum(abs(value) for value in flows.values() if value < 0)

        return {
            "carbon_intensity": carbon_row["intensity"].get("forecast"),
            "carbon_actual": carbon_row["intensity"].get("actual"),
            "carbon_index": carbon_row["intensity"].get("index"),
            "carbon_updated": carbon_row.get("from"),
            "generation_mix": mix,
            "generation_updated": generation.get("to"),
            "fuel_output": fuel_output,
            "demand": demand,
            "wholesale_price": latest_price.get("price"),
            "wholesale_period": latest_price.get("startTime"),
            "interconnector_flows": flows,
            "interconnector_updated": max(
                (row.get("publishTime", "") for row in interconnector_rows),
                default=None,
            ),
            "imports": imports,
            "exports": exports,
            "net_flow": sum(flows.values()),
        }
