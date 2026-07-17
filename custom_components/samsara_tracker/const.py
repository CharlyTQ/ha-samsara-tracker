"""Constants for the Samsara Vehicle Tracker integration."""

DOMAIN = "samsara_tracker"

CONF_API_TOKEN = "api_token"

API_BASE_URL = "https://api.samsara.com"
STATS_ENDPOINT = "/fleet/vehicles/stats"
STATS_TYPES = "gps,engineStates"

DEFAULT_SCAN_INTERVAL = 15  # seconds between polls
