# Home Assistant

Open-source local smart home hub. Single container, everything stored on your own server.

## Introduction

Home Assistant pulls every scattered device in your home into one web dashboard: Xiaomi, Tuya, HomeKit, MQTT, Modbus, ESPHome, Zigbee2MQTT, routers, NAS boxes, media players — the official integration list runs past a thousand entries. You can read every device state, switch lights, set temperatures, and write rules like "at 22:00, if the living room is still occupied, dim the lights" as automations triggered by time, sensor values or whether a phone is home.

It runs on your own machine: accounts, device history and recorder data live in the local `/config`, never in a vendor cloud, and LAN control keeps working when the internet is down. Dashboards are drag-and-drop, and the mobile app shares the same UI as the browser. The first visit shows an onboarding wizard — create an admin account, set your home location and timezone, and you are in.

- Unified integrations: Zigbee / Z-Wave / Wi-Fi / MQTT / HTTP devices (Bluetooth needs extra setup)
- Automations and scripts: time, state and template triggers, scenes and blueprints
- History and statistics: built-in SQLite recorder, swappable for MariaDB or InfluxDB
- Local first: no cloud dependency by default, remote access is opt-in

## Deployment notes

One container, image `homeassistant/home-assistant` (amd64 / arm64), listening on `8123` inside; installation asks only for a host port and a timezone. The first boot pulls dependencies and initialises the database, so the UI needs roughly 30–90 seconds before it answers.

All configuration lives in the mounted `./data` (container path `/config`). **Backing up that directory is backing up the whole system** — it holds `configuration.yaml`, `.storage/` and `home-assistant_v2.db`. The `data` directory next to the compose file is exactly that.

### Device discovery

By default this package uses the 1Panel `1panel-network` bridge, so devices must be added by IP. To let Home Assistant discover LAN devices automatically (mDNS, SSDP, DHCP probes — finding Xiaomi gateways, Chromecasts, printers on the same subnet), switch it to the host network: after installation remove the port mapping and network section from the compose file, add `network_mode: host`, recreate the container, and reach it at `http://<server-ip>:8123`.

### Versions

Upstream ships `dev` daily, `beta`/`rc` weekly and a stable release monthly. This package pins `2026.12.4`, so recreating the container does not silently upgrade. To track the newest release, retag the image to `stable` or add a newer version directory.

## Links

- Website: <https://www.home-assistant.io>
- Installation docs: <https://www.home-assistant.io/installation/>
- Source: <https://github.com/home-assistant/core>
