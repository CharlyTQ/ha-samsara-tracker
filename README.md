# Samsara Vehicle Tracker for Home Assistant

A custom Home Assistant integration that connects to the [Samsara](https://www.samsara.com/) fleet tracking API to monitor vehicle engine state and GPS location.

## Features

- **Engine running** per vehicle, as a `binary_sensor`. It is on while the engine runs, also when idling
- **Engine state** per vehicle, as a `sensor` with Samsara's own state: on, idle or off
- **Live GPS location** per vehicle, as a `device_tracker` that you can show on a map
- A dashboard card, included with the integration
- New vehicles appear on their own, and data that Samsara does not send shows as unknown
- Asks for a new token when Samsara rejects the saved one, and keeps your vehicles and settings
- Polls Samsara every 60 seconds. You can change this in the integration's options

## Prerequisites

- Home Assistant 2025.8 or later
- A Samsara API token (Settings > API Tokens in your Samsara dashboard). Give it only the **Read Vehicle Statistics** permission

## Installation

One download installs both the integration and the card.

1. Open the Marketplace in Home Assistant, or HACS on versions before 2026.11
2. Add `https://github.com/CharlyTQ/ha-samsara-tracker` as a custom repository, type **Integration**
3. Download "Samsara Vehicle Tracker" and restart Home Assistant
4. Go to Settings > Devices & services > Add integration, search for "Samsara Vehicle Tracker" and enter your token

### Upgrading from 1.1.0

The card is now part of the integration. If you installed it separately as a dashboard plugin, remove that download.

## Dashboard card

Add "Samsara Vehicle Tracker" from the card picker, or use YAML:

```yaml
type: custom:samsara-tracker-card
title: Vehicle Fleet
entities:
  - binary_sensor.your_vehicle_engine
```

## Entities created

For each vehicle in your Samsara fleet, this creates:
- `binary_sensor.<vehicle_name>_engine`: whether the engine is running
- `sensor.<vehicle_name>_engine_state`: on, idle or off
- `device_tracker.<vehicle_name>`: GPS location

## Development

The tests use a fake Samsara server and need no token.

```
pip install -r requirements_test.txt
python -m pytest tests
```

## Disclaimer

This is an independent, community-built integration and is not affiliated with or officially supported by Samsara.
