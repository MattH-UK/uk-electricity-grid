# UK Electricity Grid

<p align="center">
  <img src="https://raw.githubusercontent.com/MattH-UK/uk-electricity-grid/main/custom_components/uk_electricity_grid/brand/icon.png" alt="UK Electricity Grid logo" width="180">
</p>

<p align="center">
  <strong>Live Great Britain electricity-grid data for Home Assistant.</strong><br>
  Monitor generation, demand, carbon intensity, wholesale prices and electricity flowing through interconnectors.
</p>

<p align="center">
  <a href="https://github.com/hacs/default"><img src="https://img.shields.io/badge/HACS-Default-41BDF5.svg" alt="HACS Default"></a>
  <a href="https://github.com/home-assistant/core"><img src="https://img.shields.io/badge/Home%20Assistant-Custom%20Integration-18BCF2.svg" alt="Home Assistant custom integration"></a>
  <a href="https://github.com/MattH-UK/uk-electricity-grid/releases"><img src="https://img.shields.io/github/v/release/MattH-UK/uk-electricity-grid?display_name=tag" alt="Latest release"></a>
  <a href="https://github.com/MattH-UK/uk-electricity-grid/blob/main/LICENSE"><img src="https://img.shields.io/github/license/MattH-UK/uk-electricity-grid" alt="License"></a>
</p>

---

## Overview

UK Electricity Grid is a Home Assistant custom integration that collects publicly available electricity-system data for Great Britain from the **National Energy System Operator (NESO)** and **Elexon**.

It creates sensors for the current generation mix and output, national electricity demand, carbon intensity, wholesale electricity prices and cross-border interconnector flows. Built-in diagnostic sensors also help you see whether each data source is online and how recently it last updated.

The integration is designed to make useful grid information available directly to Home Assistant dashboards, automations and energy-aware projects.

## Features

| Area | What you can monitor |
|---|---|
| Carbon intensity | Forecast and actual carbon intensity, rating and publication timestamp |
| Generation mix | Percentage contribution from each reported generation fuel |
| Generation output | Current output by fuel type, measured in MW |
| Renewable generation | Combined share of wind, solar, hydro and biomass |
| National demand | Great Britain electricity demand in MW and GW |
| Total generation | Combined generation output in MW and GW |
| Wholesale electricity price | APX Market Index price in £/MWh and the associated settlement-period timestamp |
| Interconnectors | Individual interconnector flows, total imports, total exports and net flow |
| Diagnostics | Independent source status, last successful update and data freshness for all six feeds |

## Installation

### HACS (recommended)

UK Electricity Grid is available through the **HACS Default** repository.

1. Open **HACS** in Home Assistant.
2. Select **Integrations**.
3. Search for **UK Electricity Grid**.
4. Open the integration and select **Download**.
5. Restart Home Assistant.
6. Go to **Settings → Devices & services → Add integration**.
7. Search for **UK Electricity Grid** and complete the setup.

### Manual installation

1. Download or clone this repository.
2. Copy the `custom_components/uk_electricity_grid` directory into the `custom_components` directory inside your Home Assistant configuration.
3. Confirm the integration manifest is at `custom_components/uk_electricity_grid/manifest.json`.
4. Restart Home Assistant.
5. Go to **Settings → Devices & services → Add integration**.
6. Search for **UK Electricity Grid** and complete the setup.

## Configuration

No API key, account or additional configuration is required.

The integration uses a config flow and creates one integration entry. Only one instance is supported.

After setup, Home Assistant creates the integration's sensor entities automatically. You can find them under **Settings → Devices & services → UK Electricity Grid**.

## Sensors

Entity IDs below are the default IDs generated from the entity names. If an entity has been renamed in Home Assistant, its ID may differ.

### Carbon intensity

| Entity | Description | Unit |
|---|---|---|
| `sensor.carbon_intensity` | Forecast carbon intensity | gCO₂/kWh |
| `sensor.carbon_intensity_actual` | Actual carbon intensity | gCO₂/kWh |
| `sensor.carbon_intensity_rating` | Carbon intensity rating | Text |
| `sensor.carbon_intensity_updated` | Timestamp of the carbon-intensity data | Date/time |

### Generation mix

The integration exposes a percentage sensor for each fuel category returned by NESO:

| Entity | Description |
|---|---|
| `sensor.generation_mix_gas` | Gas |
| `sensor.generation_mix_wind` | Wind |
| `sensor.generation_mix_solar` | Solar |
| `sensor.generation_mix_nuclear` | Nuclear |
| `sensor.generation_mix_biomass` | Biomass |
| `sensor.generation_mix_hydro` | Hydro |
| `sensor.generation_mix_imports` | Imports |
| `sensor.generation_mix_coal` | Coal |
| `sensor.generation_mix_other` | Other |

All generation-mix sensors report a percentage.

### Generation output

Current output is provided in MW for the following fuel types:

- CCGT
- OCGT
- Wind
- Nuclear
- Biomass
- Coal
- Hydro
- Pumped Storage
- Oil
- Other

The integration also provides total generation in MW and GW:

- `sensor.total_generation`
- `sensor.total_generation_gw`

### Renewable generation

| Entity | Description | Unit |
|---|---|---|
| `sensor.renewable_generation` | Combined wind, solar, hydro and biomass share | % |

### National demand

| Entity | Description | Unit |
|---|---|---|
| `sensor.national_demand` | National electricity demand | MW |
| `sensor.national_demand_gw` | National electricity demand | GW |

### Wholesale electricity price

| Entity | Description | Unit |
|---|---|---|
| `sensor.wholesale_price` | APX Market Index wholesale price | £/MWh |
| `sensor.wholesale_price_period` | Start timestamp of the reported price period | Date/time |

**Note:** This is a wholesale market indicator, not a domestic electricity tariff. It does not represent the unit rate charged by a household energy supplier.

### Interconnector flows

Individual flow sensors are provided for:

- Eleclink
- Ireland East West
- France IFA
- Greenlink
- France IFA2
- Moyle
- BritNed
- Nemo
- North Sea Link
- Viking Link

Each individual flow is measured in MW. The integration also provides:

| Entity | Description | Unit |
|---|---|---|
| `sensor.interconnector_imports` | Combined imports into Great Britain | MW |
| `sensor.interconnector_exports` | Combined exports from Great Britain | MW |
| `sensor.interconnector_net_flow` | Net interconnector flow | MW |
| `sensor.interconnector_data_published` | Publication timestamp for interconnector data | Date/time |

**Flow direction:** positive individual flow values represent imports into Great Britain; negative values represent exports from Great Britain. The net-flow sensor is the signed sum of the individual flows.

### Data-source diagnostics

Each of the six feeds has three diagnostic entities:

- Source status — `online` or `unavailable`.
- Data freshness — `fresh`, `stale` or `unknown`.
- Last successful update — timestamp of the most recent successful retrieval.

| Feed | Status | Freshness | Last successful update |
|---|---|---|---|
| Carbon intensity | `sensor.carbon_intensity_source_status` | `sensor.carbon_intensity_data_freshness` | `sensor.carbon_intensity_last_successful_update` |
| Generation mix | `sensor.generation_mix_source_status` | `sensor.generation_mix_data_freshness` | `sensor.generation_mix_last_successful_update` |
| Fuel output | `sensor.fuel_output_source_status` | `sensor.fuel_output_data_freshness` | `sensor.fuel_output_last_successful_update` |
| National demand | `sensor.national_demand_source_status` | `sensor.national_demand_data_freshness` | `sensor.national_demand_last_successful_update` |
| Wholesale price | `sensor.wholesale_price_source_status` | `sensor.wholesale_price_data_freshness` | `sensor.wholesale_price_last_successful_update` |
| Interconnectors | `sensor.interconnector_source_status` | `sensor.interconnector_data_freshness` | `sensor.interconnector_last_successful_update` |

Freshness is calculated against the last successful retrieval:

- **fresh** — updated within the last 15 minutes.
- **stale** — no successful update in the last 15 minutes.
- **unknown** — no successful update timestamp is available yet.

## Data sources and update behaviour

The integration uses the following public APIs:

| Provider | API | Data |
|---|---|---|
| NESO | [Carbon Intensity API](https://api.carbonintensity.org.uk/) | Carbon intensity and generation mix |
| Elexon | [BMRS API](https://data.elexon.co.uk/bmrs/api/v1) | Fuel output, national demand, APX Market Index prices and interconnector flows |

The coordinator polls every **5 minutes**. Requests to the six feeds are made independently, so a problem with one endpoint does not prevent successful feeds from updating.

When a feed fails, its last successfully retrieved values are retained and its diagnostic status changes to `unavailable`. Other feeds can continue to refresh normally. The coordinator reports an update failure only when none of the feeds is available.

Data publication frequency and availability are controlled by the upstream providers. The integration's polling interval does not guarantee that every upstream dataset will contain a new reading every five minutes.

## Dashboard example

An example Home Assistant dashboard view is included:

[`dashboards/national-grid.yaml`](dashboards/national-grid.yaml)

The example brings together generation mix, generation output, carbon intensity, wholesale price, national demand, renewable generation, interconnector flows and data-source diagnostics.

The complete example uses these additional Lovelace cards:

- [ApexCharts Card](https://github.com/RomRider/apexcharts-card)
- [card-mod](https://github.com/thomasloven/lovelace-card-mod)
- [Expander Card](https://github.com/iantrich/expander-card)

These cards are separate from the integration and must be installed independently through HACS if you want to use the complete dashboard example. Review entity IDs and adapt them to your own installation before adding the view.

The integration itself does not install, replace or modify dashboard views.

## Troubleshooting

### Integration does not appear after installation

- Confirm the integration files are in `custom_components/uk_electricity_grid`.
- Restart Home Assistant after downloading or copying the integration.
- Check the Home Assistant logs for setup or import errors.

### One or more sensors show unavailable

- Check the relevant source-status and data-freshness diagnostic entities.
- Check the Home Assistant logs for messages from **UK Electricity Grid**.
- Remember that NESO and Elexon control their own API availability and publication schedules.

### Some values have not changed

The integration polls every five minutes, but the upstream provider may not have published a newer reading. Check the last-successful-update timestamp and freshness sensor before treating an unchanged value as an integration fault.

## Development and support

Bug reports, feature requests and contributions are welcome.

- [Report a bug or request a feature](https://github.com/MattH-UK/uk-electricity-grid/issues)
- [View the source code](https://github.com/MattH-UK/uk-electricity-grid)
- [View releases](https://github.com/MattH-UK/uk-electricity-grid/releases)

When reporting an issue, include your Home Assistant version, integration version, relevant log messages and the affected diagnostic entities. Please remove personal information and credentials from logs before sharing them.

## Disclaimer

UK Electricity Grid is an independent community project. It is not affiliated with, endorsed by or officially supported by NESO or Elexon.

The integration uses publicly accessible data and provides it on an **as-is** basis. Data may be delayed, revised, incomplete or temporarily unavailable. It should not be used as the sole source for operational, safety-critical or financial decisions.
