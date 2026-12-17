"""Sensor platform for UK Electricity Grid."""

from dataclasses import dataclass
from datetime import timedelta
from typing import Callable, Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import UkElectricityGridCoordinator


@dataclass(frozen=True, kw_only=True)
class GridSensorDescription(SensorEntityDescription):
    """Describe a grid sensor."""

    value_fn: Callable[[dict[str, Any]], Any]


def _timestamp(data: dict[str, Any], key: str):
    """Convert an API timestamp into the datetime required by HA."""
    value = data.get(key)
    return dt_util.parse_datetime(value) if isinstance(value, str) else None


def _freshness(data: dict[str, Any], source: str) -> str:
    """Return whether a source has succeeded within the last 15 minutes."""
    value = data.get("source_last_success", {}).get(source)
    timestamp = dt_util.parse_datetime(value) if isinstance(value, str) else None
    if timestamp is None:
        return "unknown"
    return "fresh" if dt_util.utcnow() - timestamp <= timedelta(minutes=15) else "stale"


SENSORS: list[GridSensorDescription] = [
    GridSensorDescription(
        key="freshness_carbon_intensity",
        name="Carbon Intensity Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "carbon_intensity"),
    ),
    GridSensorDescription(
        key="freshness_generation_mix",
        name="Generation Mix Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "generation_mix"),
    ),
    GridSensorDescription(
        key="freshness_fuel_output",
        name="Fuel Output Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "fuel_output"),
    ),
    GridSensorDescription(
        key="freshness_demand",
        name="National Demand Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "demand"),
    ),
    GridSensorDescription(
        key="freshness_wholesale_price",
        name="Wholesale Price Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "wholesale_price"),
    ),
    GridSensorDescription(
        key="freshness_interconnectors",
        name="Interconnector Data Freshness",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-check-outline",
        value_fn=lambda d: _freshness(d, "interconnectors"),
    ),
    GridSensorDescription(
        key="status_carbon_intensity",
        name="Carbon Intensity Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("carbon_intensity", "unknown"),
    ),
    GridSensorDescription(
        key="status_generation_mix",
        name="Generation Mix Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("generation_mix", "unknown"),
    ),
    GridSensorDescription(
        key="status_fuel_output",
        name="Fuel Output Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("fuel_output", "unknown"),
    ),
    GridSensorDescription(
        key="status_demand",
        name="National Demand Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("demand", "unknown"),
    ),
    GridSensorDescription(
        key="status_wholesale_price",
        name="Wholesale Price Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("wholesale_price", "unknown"),
    ),
    GridSensorDescription(
        key="status_interconnectors",
        name="Interconnector Source Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:cloud-check",
        value_fn=lambda d: d.get("source_status", {}).get("interconnectors", "unknown"),
    ),
    GridSensorDescription(
        key="last_success_carbon_intensity",
        name="Carbon Intensity Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("carbon_intensity")}, "timestamp"),
    ),
    GridSensorDescription(
        key="last_success_generation_mix",
        name="Generation Mix Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("generation_mix")}, "timestamp"),
    ),
    GridSensorDescription(
        key="last_success_fuel_output",
        name="Fuel Output Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("fuel_output")}, "timestamp"),
    ),
    GridSensorDescription(
        key="last_success_demand",
        name="National Demand Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("demand")}, "timestamp"),
    ),
    GridSensorDescription(
        key="last_success_wholesale_price",
        name="Wholesale Price Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("wholesale_price")}, "timestamp"),
    ),
    GridSensorDescription(
        key="last_success_interconnectors",
        name="Interconnector Last Successful Update",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _timestamp({"timestamp": d.get("source_last_success", {}).get("interconnectors")}, "timestamp"),
    ),
    GridSensorDescription(
        key="carbon_intensity",
        name="Carbon Intensity",
        native_unit_of_measurement="gCO2/kWh",
        icon="mdi:molecule-co2",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("carbon_intensity"),
    ),
    GridSensorDescription(
        key="carbon_actual",
        name="Carbon Intensity Actual",
        native_unit_of_measurement="gCO2/kWh",
        icon="mdi:molecule-co2",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("carbon_actual"),
    ),
    GridSensorDescription(
        key="carbon_index",
        name="Carbon Intensity Rating",
        icon="mdi:leaf",
        value_fn=lambda d: d.get("carbon_index"),
    ),
    GridSensorDescription(
        key="carbon_updated",
        name="Carbon Intensity Updated",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: _timestamp(d, "carbon_updated"),
    ),
    GridSensorDescription(
        key="generation_updated",
        name="Generation Mix Updated",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: _timestamp(d, "generation_updated"),
    ),
    GridSensorDescription(
        key="demand",
        name="National Demand",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("demand"),
    ),
    GridSensorDescription(
        key="demand_gw",
        name="National Demand GW",
        native_unit_of_measurement="GW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(d["demand"] / 1000, 2) if d.get("demand") is not None else None,
    ),
    GridSensorDescription(
        key="total_generation",
        name="Total Generation",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(sum(d["fuel_output"].values())),
    ),
    GridSensorDescription(
        key="total_generation_gw",
        name="Total Generation GW",
        native_unit_of_measurement="GW",
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(sum(d["fuel_output"].values()) / 1000, 2),
    ),
    GridSensorDescription(
        key="renewable_generation",
        name="Renewable Generation",
        native_unit_of_measurement=PERCENTAGE,
        icon="mdi:leaf",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(sum(d["generation_mix"].get(f, 0) for f in ("wind", "solar", "hydro", "biomass")), 1),
    ),
    GridSensorDescription(
        key="wholesale_price",
        name="Wholesale Price",
        native_unit_of_measurement="£/MWh",
        icon="mdi:currency-gbp",
        value_fn=lambda d: d.get("wholesale_price"),
    ),
    GridSensorDescription(
        key="wholesale_period",
        name="Wholesale Price Period",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: _timestamp(d, "wholesale_period"),
    ),
    GridSensorDescription(
        key="imports",
        name="Interconnector Imports",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(d["imports"]),
    ),
    GridSensorDescription(
        key="exports",
        name="Interconnector Exports",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(d["exports"]),
    ),
    GridSensorDescription(
        key="net_flow",
        name="Interconnector Net Flow",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class=SensorDeviceClass.POWER,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: round(d["net_flow"]),
    ),
    GridSensorDescription(
        key="interconnector_updated",
        name="Interconnector Data Published",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: _timestamp(d, "interconnector_updated"),
    ),
]

for fuel in ("gas", "wind", "solar", "nuclear", "biomass", "hydro", "imports", "coal", "other"):
    SENSORS.append(
        GridSensorDescription(
            key=f"mix_{fuel}",
            name=f"Generation Mix {fuel.replace('_', ' ').title()}",
            native_unit_of_measurement=PERCENTAGE,
            state_class=SensorStateClass.MEASUREMENT,
            value_fn=lambda data, fuel=fuel: data["generation_mix"].get(fuel, 0),
        )
    )

for fuel in ("CCGT", "OCGT", "Wind", "Nuclear", "Biomass", "Coal", "Hydro", "Pumped Storage", "Oil", "Other"):
    SENSORS.append(
        GridSensorDescription(
            key=f"output_{fuel.lower().replace(' ', '_')}",
            name=f"Generation Output {fuel}",
            native_unit_of_measurement=UnitOfPower.MEGA_WATT,
            device_class=SensorDeviceClass.POWER,
            state_class=SensorStateClass.MEASUREMENT,
            value_fn=lambda data, fuel=fuel: data["fuel_output"].get(fuel, 0),
        )
    )

for connector in (
    "Eleclink", "Ireland East West", "France IFA", "Greenlink", "France IFA2",
    "Moyle", "BritNed", "Nemo", "North Sea Link", "Viking Link",
):
    SENSORS.append(
        GridSensorDescription(
            key=f"flow_{connector.lower().replace(' ', '_')}",
            name=f"Interconnector {connector}",
            native_unit_of_measurement=UnitOfPower.MEGA_WATT,
            device_class=SensorDeviceClass.POWER,
            state_class=SensorStateClass.MEASUREMENT,
            value_fn=lambda data, connector=connector: data["interconnector_flows"].get(connector),
        )
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up grid sensors."""
    coordinator: UkElectricityGridCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        UkElectricityGridSensor(coordinator, description)
        for description in SENSORS
    )


class UkElectricityGridSensor(CoordinatorEntity[UkElectricityGridCoordinator], SensorEntity):
    """Represent a grid measurement."""

    entity_description: GridSensorDescription

    def __init__(
        self,
        coordinator: UkElectricityGridCoordinator,
        description: GridSensorDescription,
    ) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"uk_electricity_grid_{description.key}"

    @property
    def native_value(self):
        """Return the latest normalized value."""
        return self.entity_description.value_fn(self.coordinator.data)
