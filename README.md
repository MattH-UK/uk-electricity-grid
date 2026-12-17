# UK Electricity Grid for Home Assistant

A live Great Britain electricity-grid integration and dashboard for Home Assistant, using public data from NESO and Elexon.

## Project status

Early development — not yet ready for general installation. The custom integration scaffold is in place, but it still requires API validation, Home Assistant testing, documentation and a clean-install test before a first release.

The original working Home Assistant package remains in `packages/national_grid.yaml` as a development reference. It is not required by the custom integration.

## Data displayed

- Electricity generation mix by fuel
- Current generation output by fuel
- National electricity demand (MW and GW)
- Carbon intensity, actual/forecast values and rating
- APX wholesale market index price
- Renewable generation share
- Imports, exports and net interconnector flows
- Individual interconnector flows
- Source-data timestamps

## Data sources

- [NESO Carbon Intensity API](https://api.carbonintensity.org.uk/)
- [Elexon BMRS API](https://data.elexon.co.uk/bmrs/api/v1)

Wholesale price is the APX Market Index (£/MWh), not a household electricity tariff. Interconnector flow values use positive for imports into Great Britain and negative for exports.

## Development

The custom integration is located in `custom_components/uk_electricity_grid/`. It uses a Home Assistant data update coordinator and polls the public data sources every five minutes.

The current implementation is a development scaffold. Do not install it on a production Home Assistant system yet.

The original package in `packages/national_grid.yaml` is retained for reference while the integration is validated. Do not run both implementations together after migration, as that would create duplicate data requests and separate sets of entities.

## Installation

No supported installation or HACS release is available yet. Installation instructions will be added after testing and release preparation.

## Credits and licensing

This project is independently developed. It uses publicly accessible NESO and Elexon data APIs. It is not affiliated with or endorsed by NESO, Elexon, or the operators of the data services.
