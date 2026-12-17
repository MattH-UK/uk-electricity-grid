"""Constants for the UK Electricity Grid integration."""

from datetime import timedelta

DOMAIN = "uk_electricity_grid"
NAME = "UK Electricity Grid"
SCAN_INTERVAL = timedelta(minutes=5)

NESO_BASE_URL = "https://api.carbonintensity.org.uk"
ELEXON_BASE_URL = "https://data.elexon.co.uk/bmrs/api/v1"
