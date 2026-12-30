"""Constants for the Samsara Vehicle Tracker integration."""

DOMAIN = "samsara_tracker"

CONF_API_TOKEN = "api_token"

API_BASE_URL = "https://api.samsara.com"
STATS_ENDPOINT = "/fleet/vehicles/stats"
STATS_TYPES = "gps,engineStates"

# Seconds between polls. The user can change it in the integration's options.
DEFAULT_SCAN_INTERVAL = 60
MIN_SCAN_INTERVAL = 15
MAX_SCAN_INTERVAL = 3600

CARD_FILE = "samsara-tracker-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILE}"
