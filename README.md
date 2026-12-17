# UK Electricity Grid for Home Assistant

A live Great Britain electricity-grid dashboard using public data from NESO and Elexon.

## Project status

Early development. The first release is not yet ready for general installation. The sensor package below is the working configuration used to develop the dashboard; the project is being prepared for clean installation and HACS distribution.

## Data displayed

- Electricity generation mix by fuel
- Current generation output by fuel
- National electricity demand
- Carbon intensity and rating
- APX wholesale market index price
- Renewable generation share
- Imports, exports and net interconnector flows
- Individual interconnector flows
- Source-data freshness indicators

## Data sources

- [NESO Carbon Intensity API](https://api.carbonintensity.org.uk/)
- [Elexon BMRS API](https://bmrs.elexon.co.uk/)

Wholesale price is the APX Market Index (£/MWh), not a household electricity tariff. Interconnector flow values use positive for imports into Great Britain and negative for exports.

## Development

The original working Home Assistant package is in `packages/national_grid.yaml`. It is provided as a development reference while the project is converted into a self-contained Home Assistant integration.

The final installation method, dashboard import, dependencies, supported Home Assistant versions and HACS metadata will be documented before the first release.

## Credits and licensing

This project is independently developed. It uses publicly accessible NESO and Elexon data APIs. It is not affiliated with or endorsed by NESO, Elexon, or the operators of the data services.
