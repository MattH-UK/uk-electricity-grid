"""Sensor platform for UK Electricity Grid."""

from dataclasses import dataclass
from typing import Callable

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE, UnitOfPower
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import UkElectricityGridCoordinator
from .const import DOMAIN


@dataclass(frozen=True, kw_only=True)
class GridSensorDescription(SensorEntityDescription):
    """Describe a grid sensor."""

    value_fn: Callable[[dict], object]


SENSORS = [
    GridSensorDescription(key="carbon_intensity", name="Carbon Intensity", native_unit_of_measurement="gCO2/kWh", icon="mdi:molecule-co2", value_fn=lambda d: d["carbon_intensity"]),
    GridSensorDescription(key="carbon_index", name="Carbon Intensity Rating", icon="mdi:leaf", value_fn=lambda d: d["carbon_index"]),
    GridSensorDescription(key="generation_updated", name="Generation Mix Updated", device_class="timestamp", entity_category=None, value_fn=lambda d: d["generation_updated"]),
    GridSensorDescription(key="demand", name="National Demand", native_unit_of_measurement=UnitOfPower.MEGA_WATT, device_class="power", state_class=SensorStateClass.MEASUREMENT, value_fn=lambda d: d["demand"]),
    GridSensorDescription(key="wholesale_price", name="Wholesale Price", native_unit_of_measurement="£/MWh", icon="mdi:currency-gbp", value_fn=lambda d: d["wholesale_price"]),
    GridSensorDescription(key="wholesale_period", name="Wholesale Price Period", device_class="timestamp", value_fn=lambda d: d["wholesale_period"]),
    GridSensorDescription(key="imports", name="Interconnector Imports", native_unit_of_measurement=UnitOfPower.MEGA_WATT, device_class="power", state_class=SensorStateClass.MEASUREMENT, value_fn=lambda d: d["imports"]),
    GridSensorDescription(key="exports", name="Interconnector Exports", native_unit_of_measurement=UnitOfPower.MEGA_WATT, device_class="power", state_class=SensorStateClass.MEASUREMENT, value_fn=lambda d: d["exports"]),
    GridSensorDescription(key="net_flow", name="Interconnector Net Flow", native_unit_of_measurement=UnitOfPower.MEGA_WATT, device_class="power", state_class=SensorStateClass.MEASUREMENT, value_fn=lambda d: d["net_flow"]),
    GridSensorDescription(key="interconnector_updated", name="Interconnector Data Published", device_class="timestamp", value_fn=lambda d: d["interconnector_updated"]),
]

for fuel in ("gas", "wind", "solar", "nuclear", "biomass", "hydro", "imports", "coal", "other"):
    SENSORS.append(GridSensorDescription(
        key=f"mix_{fuel}",
        name=f"Generation Mix {fuel.replace('_', ' ').title()}",
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data, fuel=fuel: data["generation_mix"].get(fuel, 0),
    ))

for fuel in ("CCGT", "OCGT", "Wind", "Nuclear", "Biomass", "Coal", "Hydro", "Pumped Storage", "Oil", "Other"):
    SENSORS.append(GridSensorDescription(
        key=f"output_{fuel.lower().replace(' ', '_')}",
        name=f"Generation Output {fuel}",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data, fuel=fuel: data["fuel_output"].get(fuel, 0),
    ))

for connector in ("Eleclink", "Ireland East West", "France IFA", "Greenlink", "France IFA2", "Moyle", "BritNed", "Nemo", "North Sea Link", "Viking Link"):
    SENSORS.append(GridSensorDescription(
        key=f"flow_{connector.lower().replace(' ', '_')}",
        name=f"Interconnector {connector}",
        native_unit_of_measurement=UnitOfPower.MEGA_WATT,
        device_class="power",
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda data, connector=connector: data["interconnector_flows"].get(connector),
    ))


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up grid sensors."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        UkElectricityGridSensor(coordinator, description)
        for description in SENSORS
    )


class UkElectricityGridSensor(CoordinatorEntity, SensorEntity):
    """Represent a grid measurement."""

    entity_description: GridSensorDescription

    def __init__(self, coordinator, description: GridSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"uk_electricity_grid_{description.key}"

    @property
    def native_value(self):
        """Return the latest normalized value."""
        return self.entity_description.value_fn(self.coordinator.data)
