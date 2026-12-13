from __future__ import annotations

from homeassistant.const import Platform

DOMAIN = "wyzesense"
PLATFORMS = [Platform.BINARY_SENSOR, Platform.SENSOR]

DEVICE_AUTO = "auto"
SCAN_TIMEOUT = 60

ATTR_MAC = "mac"
ATTR_FORCE = "force"

SERVICE_SCAN = "scan"
SERVICE_REMOVE = "remove"

SIGNAL_UPDATE = f"{DOMAIN}_update"
SIGNAL_NEW_SENSOR = f"{DOMAIN}_new_sensor"

DEVICE_CLASSES = [
    "door",
    "window",
    "garage_door",
    "opening",
    "lock",
    "motion",
    "occupancy",
    "moisture",
    "vibration",
]
