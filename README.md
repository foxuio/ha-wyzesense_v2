# 🧠 WyzeSense V2 for Home Assistant

This is a revived and fully functional version of the original [kevinvincent/ha-wyzesense](https://github.com/kevinvincent/ha-wyzesense), with its own administration panel. It needs **Home Assistant 2025.5 or newer**.

> 🛠️ Designed for WyzeSense V1 USB bridges and motion/contact sensors.

---

## ✨ Features

- 🖥️ **Administration panel** in the sidebar, in English and Spanish
- ⚙️ Set up from the interface, without editing YAML
- 🚪 Door/window, motion and leak sensors, V1 and V2
- 🔋 Battery, signal and last report of every sensor
- 🔌 Reconnects on its own when the bridge is unplugged
- 🔄 It also works with V1 sensors that lost their MAC address due to battery failure

### The panel

- State of the USB bridge, with the reason when it cannot connect
- **Add sensor**: guided pairing, then name it and choose its area
- Rename sensors, change their area and what they detect (door, window, garage…)
- **Remove** sensors, unpairing them from the bridge
- Find the ones that need attention: low battery or not reporting
- Recent activity

Only administrators can see it.

---

## 📦 Installation

Option 1: manually

1. Copy `custom_components/wyzesense` to `<config>/custom_components/wyzesense`.

2. Restart Home Assistant.

---

Option 2:
🧩 HACS Installation (Custom Repository)
If you want to install this integration via HACS, follow these steps:

📦 Step-by-step:
In Home Assistant, go to HACS → Integrations.

Click the three-dot menu (⋮) in the top right.

Select "Custom repositories".

In the Repository URL, enter:

https://github.com/foxuio/ha-wyzesense_v2

In Category, select:
Integration

Click "Add".

Now, search for WyzeSense V2 in HACS and install it.

## ⚙️ Configuration

1. Plug in the WyzeSense USB bridge.
2. Go to **Settings → Devices & services → Add integration** and choose **WyzeSense V2**.
3. Keep **Detect automatically**, or choose the port (for example `/dev/hidraw0`).
4. Open **WyzeSense** in the sidebar.

To change the port later, use **Reconfigure** in the menu (⋮) of the integration.

### ⬆️ Updating from 2.0.x

Your YAML configuration, sensors, entity ids and names are imported automatically the first time Home Assistant starts with this version. Then delete this block from `configuration.yaml` and restart:

```yaml
binary_sensor:
  - platform: wyzesense
    device: auto
```

The `battery_level` attribute is still the raw value sent by the sensor. Use the new battery entity for a percentage, which is estimated from the voltage.

---

## 🔍 Adding and removing sensors

Use the panel, or these actions in your automations:

| Action | What it does |
| --- | --- |
| `wyzesense.scan` | Lets a new sensor pair during the next 60 seconds |
| `wyzesense.remove` | Unpairs and deletes the sensor with the given `mac`. With `force: true`, it is deleted from Home Assistant even if the bridge cannot unpair it |

---

## 🧪 Development

The tests run the integration against a simulated bridge. They need Linux (or WSL):

```bash
pip install pytest-homeassistant-custom-component
pytest
```

👥 Credits
Original author: kevinvincent

Revival & HA 2025+ compatibility: foxuio (Chris) 🎉

💡 Notes

Tested with Home Assistant 2025.5 and 2026.10.

If something fails, download the diagnostics from the menu (⋮) of the integration and attach them to your issue. MAC addresses and names are removed from them.

---

## ☕ Support This Project

If you found this integration useful and want to say thanks...

[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-ffdd00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://www.buymeacoffee.com/foxuio)


Or just star ⭐ the repo and share it with others who still use WyzeSense!

---
