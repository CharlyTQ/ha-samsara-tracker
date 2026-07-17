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

This repository provides both the integration and the dashboard card. Add it twice — once per category:

**1. Integration:**
- HACS → Integrations → ⋮ → Custom repositories
- Add `https://github.com/CharlyTQ/ha-samsara-tracker`, category **Integration**
- Find "Samsara Vehicle Tracker" → Download → restart Home Assistant
- Settings → Add Integration → search "Samsara Vehicle Tracker" → enter your Samsara API token

**2. Dashboard card:**
- HACS → Frontend → ⋮ → Custom repositories
- Add the same URL, category **Plugin**
- Find "Samsara Vehicle Tracker" → Download
- Add the card to a dashboard manually:
```yaml
type: custom:samsara-tracker-card
title: Vehicle Fleet
entities:
  - binary_sensor.your_vehicle_engine
```

## Entities created

For each vehicle in your Samsara fleet, this creates:
- `binary_sensor.<vehicle_name>_engine` — engine running state
- `device_tracker.<vehicle_name>` — GPS location

## Disclaimer

This is an independent, community-built integration and is not affiliated with or officially supported by Samsara.
