# UK Electricity Grid

<p align="center">
  <img src="images/logo.webp" alt="UK Electricity Grid logo" width="180">
</p>

A Home Assistant custom integration that brings live Great Britain electricity-grid data into Home Assistant using public data from NESO and Elexon.

<p align="center">
  <img src="images/dashboard-preview.webp" alt="UK Electricity Grid Home Assistant dashboard" width="100%">
</p>

It provides sensors for electricity generation, demand, carbon intensity, wholesale market prices and interconnector flows, plus diagnostic entities that show whether each data source is updating successfully.

## Features

- **Generation mix** — percentage share by fuel, including gas, wind, solar, nuclear, biomass, hydro, imports, coal and other.
- **Generation output** — current output in MW by fuel type.
- **National demand** — electricity demand in MW and GW.
- **Total generation** — calculated total generation in MW and GW from the Elexon fuel-output readings.
- **Carbon intensity** — forecast and actual carbon intensity in gCO2/kWh, with the NESO rating and update time.
- **Renewable generation** — combined percentage for wind, solar, hydro and biomass.
- **Wholesale price** — APX Market Index price in £/MWh and its period timestamp.
- **Interconnectors** — individual flows, total imports, total exports and net flow in MW.
- **Data diagnostics** — source status, last successful update and freshness for each of the six data feeds.

## Data sources

The integration retrieves data from these public APIs:

- [NESO Carbon Intensity API](https://api.carbonintensity.org.uk/) — carbon intensity and generation mix.
- [Elexon BMRS API](https://data.elexon.co.uk/bmrs/api/v1) — generation output, national demand, APX Market Index prices and interconnector flows.

No API key or account credentials are required.

**Important notes**

- The wholesale price sensor reports the APX Market Index in **£/MWh**. It is a wholesale market indicator, not a household electricity tariff or the price paid under a domestic energy contract.
- Interconnector flow values use positive values for imports into Great Britain and negative values for exports.
- Data availability and publication times are controlled by NESO and Elexon. Some feeds may update at different times.

## Installation

### HACS (recommended)

1. Open **HACS** in Home Assistant.
2. Open the three-dot menu and select **Custom repositories**.
3. Add `MattH-UK/uk-electricity-grid` as a repository with the category **Integration**.
4. Select **Add**.
5. Find **UK Electricity Grid** in HACS and download it.
6. Restart Home Assistant.
7. Go to **Settings → Devices & services → Add integration**.
8. Search for **UK Electricity Grid** and add it.

The integration does not require any configuration options or API credentials. It supports one config entry.

### Manual installation

1. Download this repository.
2. Copy the `custom_components/uk_electricity_grid` directory into the `custom_components` directory in your Home Assistant configuration.
3. Check that the resulting path is `custom_components/uk_electricity_grid/manifest.json`.
4. Restart Home Assistant.
5. Go to **Settings → Devices & services → Add integration**.
6. Search for **UK Electricity Grid** and add it.

## Legacy YAML package

The `packages/national_grid.yaml` file is the original standalone Home Assistant YAML-package implementation. It is retained in this repository for reference and for existing users who may still rely on it, but it is **not** the current recommended installation method.

For new installations, use the **UK Electricity Grid** custom integration described above. Do not load the YAML package and the custom integration at the same time: both implementations may create overlapping or conflicting entities.

## Updating

When an update is available, update the integration through HACS and restart Home Assistant when prompted.

## Update interval and reliability

The integration polls its data sources every **5 minutes**.

The six data feeds are requested independently. If one feed fails, the integration logs the problem and retains that feed's last successful readings while allowing the other feeds to update. The integration only reports an overall update failure when all six sources are unavailable.

Diagnostic entities are provided for each source:

| Data feed | Status entity | Freshness entity |
|---|---|---|
| Carbon intensity | `sensor.carbon_intensity_source_status` | `sensor.carbon_intensity_data_freshness` |
| Generation mix | `sensor.generation_mix_source_status` | `sensor.generation_mix_data_freshness` |
| Fuel output | `sensor.fuel_output_source_status` | `sensor.fuel_output_data_freshness` |
| National demand | `sensor.national_demand_source_status` | `sensor.national_demand_data_freshness` |
| Wholesale price | `sensor.wholesale_price_source_status` | `sensor.wholesale_price_data_freshness` |
| Interconnectors | `sensor.interconnector_source_status` | `sensor.interconnector_data_freshness` |

Each source also has a **Last Successful Update** timestamp entity. Freshness is reported as:

- `fresh` — the source has updated successfully within the last 15 minutes.
- `stale` — the last successful update was more than 15 minutes ago.
- `unknown` — no successful update timestamp is available yet.

## Dashboard use

All entities are available to use in Home Assistant dashboards and automations. The integration does not install or modify dashboard views automatically.

Entity IDs are generated by Home Assistant and may differ if an entity has previously been renamed. Check **Settings → Devices & services → Entities** for the entity IDs in your installation.

### Example National Grid dashboard

An example Sections dashboard view is available at [`dashboards/national-grid.yaml`](dashboards/national-grid.yaml). It includes generation mix, generation output, carbon intensity, wholesale price, national demand, interconnector flows and data-source freshness.

The example uses the [ApexCharts Card](https://github.com/RomRider/apexcharts-card), [card-mod](https://github.com/thomasloven/lovelace-card-mod) and [Expander Card](https://github.com/iantrich/expander-card) custom cards in addition to the built-in Home Assistant cards. Install these separately through HACS before using the complete example. The interconnector tiles use conditional background styling to show flow direction: green for exports from Great Britain, red for imports into Great Britain, and grey for zero or neutral flow. This is dashboard presentation only; the integration supplies the signed flow readings. Review the entity IDs and adapt them to your installation before adding the view.

## Project status

This integration has been installed and tested in a live Home Assistant environment, including a migration from an earlier YAML-package implementation. The six data sources were confirmed reporting fresh data after the old package was disabled and Home Assistant restarted.

It is an independently maintained project. Compatibility and data availability may be affected by future Home Assistant, NESO or Elexon API changes. Please report issues through the [GitHub issue tracker](https://github.com/MattH-UK/uk-electricity-grid/issues).

## Credits and disclaimer

This project is independently developed and is not affiliated with, endorsed by, or officially supported by NESO or Elexon. It uses their publicly accessible data services. Data is provided as-is and may be delayed, revised or temporarily unavailable.
