# Samsara Vehicle Tracker for Home Assistant

A custom Home Assistant integration that connects to the [Samsara](https://www.samsara.com/) fleet tracking API to monitor vehicle engine state and GPS location.

## Features

- **Engine on/off status** per vehicle, as a `binary_sensor`
- **Live GPS location** per vehicle, as a `device_tracker` — shows up automatically on Home Assistant's built-in Map
- Polls Samsara every 60 seconds
- Configured entirely through the UI (no YAML editing required)

## Prerequisites

- A Samsara account with API access
- A Samsara API token with read access to vehicle stats (Settings → API Tokens in your Samsara dashboard)

## Installation via HACS

1. In HACS, go to **Integrations** → the three-dot menu (top right) → **Custom repositories**
2. Add this repository URL: `https://github.com/CharlyTQ/ha-samsara-tracker`
3. Category: **Integration**
4. Find "Samsara Vehicle Tracker" in HACS and click **Download**
5. Restart Home Assistant
6. Go to **Settings → Devices & Services → Add Integration**, search for "Samsara Vehicle Tracker"
7. Paste in your Samsara API token when prompted

## Entities created

For each vehicle in your Samsara fleet, this creates:
- `binary_sensor.<vehicle_name>_engine` — engine running state
- `device_tracker.<vehicle_name>` — GPS location

## Disclaimer

This is an independent, community-built integration and is not affiliated with or officially supported by Samsara.
