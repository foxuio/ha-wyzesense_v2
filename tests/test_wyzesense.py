import asyncio
from datetime import timedelta
from unittest.mock import patch

import pytest

from homeassistant.core import State
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import (
    area_registry as ar,
    entity_registry as er,
    issue_registry as ir,
)
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util

from pytest_homeassistant_custom_component.common import (
    async_fire_time_changed,
    mock_restore_cache,
)

from custom_components.wyzesense import hub as hub_module
from custom_components.wyzesense.hub import DATA_HUB, async_find_device

from .conftest import DOOR, MOTION
from .fake_dongle import FakeDongle

DOOR_ID = "binary_sensor.wyzesense_777a4656"


async def wait_for(hass, condition):
    for _ in range(100):
        await hass.async_block_till_done()
        if condition():
            return
        await asyncio.sleep(0.05)
    raise AssertionError("Timeout")


def state(hass, entity_id):
    found = hass.states.get(entity_id)
    return found and found.state


async def test_events(hass, entry, dongle):
    assert state(hass, DOOR_ID) == "unknown"
    dongle.event(DOOR, on=True, battery=96, signal=61)
    await wait_for(hass, lambda: state(hass, DOOR_ID) == "on")
    attributes = hass.states.get(DOOR_ID).attributes
    assert attributes["device_class"] == "door"
    assert attributes["rssi"] == -61
    assert attributes["battery_level"] == 96
    assert state(hass, "sensor.wyzesense_777a4656_battery") == "75"

    dongle.event(DOOR, on=False, battery=82, event=0xA1)
    await wait_for(hass, lambda: state(hass, "sensor.wyzesense_777a4656_battery") == "20")
    assert state(hass, DOOR_ID) == "on"

    dongle.event("AA0000V2", kind=0x0E, battery=48, on=True)
    await wait_for(hass, lambda: state(hass, "binary_sensor.wyzesense_aa0000v2") == "on")
    assert state(hass, "sensor.wyzesense_aa0000v2_battery") == "86"

    dongle.event("\0" * 8, kind=0x02, on=True)
    await wait_for(hass, lambda: state(hass, "binary_sensor.wyzesense_0000000000000000") == "on")


async def test_scan_service(hass, entry, dongle):
    call = hass.async_create_task(
        hass.services.async_call("wyzesense", "scan", blocking=True)
    )
    await wait_for(hass_idle(hass), lambda: dongle.scanning)
    dongle.press_reset("NEW00001", kind=0x02)
    await call
    await hass.async_block_till_done()
    assert "NEW00001" in dongle.paired
    assert not dongle.scanning
    assert hass.states.get("binary_sensor.wyzesense_new00001").attributes["device_class"] == "motion"


def hass_idle(hass):
    class Idle:
        async def async_block_till_done(self):
            await asyncio.sleep(0)

    return Idle()


async def test_remove_service(hass, entry, dongle):
    await hass.services.async_call("wyzesense", "remove", {"mac": DOOR}, blocking=True)
    await hass.async_block_till_done()
    assert dongle.paired == [MOTION]
    assert hass.states.get(DOOR_ID) is None
    assert er.async_get(hass).async_get(DOOR_ID) is None

    with pytest.raises(HomeAssistantError):
        await hass.services.async_call("wyzesense", "remove", {"mac": DOOR}, blocking=True)

    dongle.fail_delete = True
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call("wyzesense", "remove", {"mac": MOTION}, blocking=True)
    await hass.services.async_call(
        "wyzesense", "remove", {"mac": MOTION, "force": True}, blocking=True
    )
    assert not hass.data[DATA_HUB].sensors


async def test_remove_sensor_the_dongle_does_not_have(hass, entry, dongle):
    dongle.paired.remove(DOOR)
    await hass.services.async_call("wyzesense", "remove", {"mac": DOOR}, blocking=True)
    assert DOOR not in hass.data[DATA_HUB].sensors


async def test_panel_api(hass, entry, dongle, hass_ws_client):
    client = await hass_ws_client(hass)

    await client.send_json_auto_id({"type": "wyzesense/subscribe"})
    assert (await client.receive_json())["success"]
    data = (await client.receive_json())["event"]
    assert data["connected"] and data["device"] == dongle.path
    assert [s["mac"] for s in data["sensors"]] == [DOOR, MOTION]
    assert data["sensors"][0]["entity_id"] == DOOR_ID

    async def command(**msg):
        request = await client.send_json_auto_id(msg)
        events = []
        while True:
            answer = await client.receive_json()
            if answer["type"] == "result":
                return answer, events
            events.append(answer["event"])

    answer, _ = await command(type="wyzesense/sensor/update", mac=DOOR, device_class="window")
    assert answer["success"]
    await hass.async_block_till_done()
    assert hass.states.get(DOOR_ID).attributes["device_class"] == "window"

    answer, _ = await command(type="wyzesense/sensor/update", mac=DOOR, device_class="nonsense")
    assert not answer["success"]

    assert (await command(type="wyzesense/scan/start"))[0]["success"]
    answer, _ = await command(type="wyzesense/sensor/remove", mac=DOOR)
    assert answer["error"]["code"] == "scan_in_progress"
    await wait_for(hass, lambda: dongle.scanning)
    assert (await command(type="wyzesense/scan/stop"))[0]["success"]
    hub = hass.data[DATA_HUB]
    await wait_for(hass, lambda: not hub.scan["active"])
    assert hub.scan["result"] == {"status": "not_found"}

    assert (await command(type="wyzesense/reconnect"))[0]["success"]
    assert hub.connected
    dongle.event(DOOR, on=True)
    await wait_for(hass, lambda: state(hass, DOOR_ID) == "on")

    assert (await command(type="wyzesense/sensor/remove", mac=DOOR))[0]["success"]
    assert dongle.paired == [MOTION]


async def test_panel_api_is_for_admins(hass, entry, hass_ws_client, hass_admin_user):
    hass_admin_user.groups = []
    client = await hass_ws_client(hass)
    for command in ("subscribe", "scan/start", "reconnect"):
        await client.send_json_auto_id({"type": f"wyzesense/{command}"})
        assert (await client.receive_json())["error"]["code"] == "unauthorized"


async def test_unplug_and_reconnect(hass, entry, dongle):
    dongle.event(DOOR, on=True)
    await wait_for(hass, lambda: state(hass, DOOR_ID) == "on")
    dongle.unplug()
    bridge = "binary_sensor.wyzesense_bridge_connectivity"
    await wait_for(hass, lambda: state(hass, bridge) == "off")
    assert state(hass, DOOR_ID) == "on"
    with pytest.raises(HomeAssistantError):
        await hass.services.async_call("wyzesense", "scan", blocking=True)

    again = FakeDongle([DOOR, MOTION])
    hass.config_entries.async_update_entry(entry, data={"device": again.path})
    await wait_for(hass, lambda: state(hass, bridge) == "on")
    again.event(DOOR, on=False)
    await wait_for(hass, lambda: state(hass, DOOR_ID) == "off")
    await hass.config_entries.async_unload(entry.entry_id)
    again.unplug()


async def test_starts_without_dongle(hass, entry, dongle):
    dongle.event(DOOR, on=True)
    await wait_for(hass, lambda: state(hass, DOOR_ID) == "on")
    hass.config_entries.async_update_entry(entry, data={"device": "/dev/nothing"})
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    hub = hass.data[DATA_HUB]
    assert not hub.connected and "/dev/nothing" in hub.error
    assert hub.sensors[DOOR].is_on
    assert state(hass, DOOR_ID) == "on"


async def test_delete_device_from_interface(hass, entry, dongle, hass_ws_client):
    assert await async_setup_component(hass, "config", {})
    client = await hass_ws_client(hass)

    async def remove(device_id):
        try:
            return await client.remove_device(device_id, entry.entry_id)
        except TypeError:
            return await client.remove_device(device_id)

    for mac, works in ((DOOR, True), (entry.entry_id, False)):
        device = async_find_device(hass, entry, ("wyzesense", mac))
        answer = await remove(device.id)
        assert answer["success"] is works
    assert dongle.paired == [MOTION]


async def test_migration_from_yaml(hass, hass_storage, dongle):
    hass_storage["wyzesense"] = {"version": 1, "key": "wyzesense", "data": ["0LD00001"]}
    area = ar.async_get(hass).async_create("Entrada")
    entities = er.async_get(hass)
    entities.async_get_or_create(
        "binary_sensor", "wyzesense", DOOR, suggested_object_id="puerta_principal"
    )
    old_id = "binary_sensor.puerta_principal"
    entities.async_update_entity(old_id, name="Puerta principal", area_id=area.id)
    mock_restore_cache(hass, [State(old_id, "on", {"device_class": "door"})])

    assert await async_setup_component(
        hass,
        "binary_sensor",
        {"binary_sensor": {"platform": "wyzesense", "device": dongle.path}},
    )
    await wait_for(hass, lambda: state(hass, old_id) == "on")

    assert ir.async_get(hass).async_get_issue("wyzesense", "deprecated_yaml")
    (entry,) = hass.config_entries.async_entries("wyzesense")
    assert entry.data == {"device": dongle.path}
    assert set(hass.data[DATA_HUB].sensors) == {"0LD00001", DOOR}
    current = hass.states.get(old_id)
    assert current.name == "Puerta principal"
    assert current.attributes["device_class"] == "door"
    device = async_find_device(hass, entry, ("wyzesense", DOOR))
    assert (device.name_by_user, device.area_id) == ("Puerta principal", area.id)
    await hass.config_entries.async_unload(entry.entry_id)


async def test_config_flow(hass, dongle):
    flow = hass.config_entries.flow
    result = await flow.async_init("wyzesense", context={"source": "user"})
    assert result["type"] is FlowResultType.FORM

    result = await flow.async_configure(result["flow_id"], {"device": "auto"})
    assert result["errors"] == {"base": "not_found"}

    with patch.object(hub_module.driver, "FindDongles", return_value=[dongle.path]):
        result = await flow.async_configure(result["flow_id"], {"device": "auto"})
        assert result["type"] is FlowResultType.CREATE_ENTRY
        await hass.async_block_till_done()
    assert hass.data[DATA_HUB].connected
    entry = result["result"]

    result = await flow.async_init(
        "wyzesense", context={"source": "reconfigure", "entry_id": entry.entry_id}
    )
    result = await flow.async_configure(result["flow_id"], {"device": "/dev/nothing"})
    assert result["errors"] == {"base": "not_found"}
    result = await flow.async_configure(result["flow_id"], {"device": dongle.path})
    assert result["reason"] == "reconfigure_successful"
    await hass.async_block_till_done()
    assert hass.data[DATA_HUB].connected

    assert await hass.config_entries.async_remove(entry.entry_id)
    assert DATA_HUB not in hass.data


async def test_issue_1_sensors_without_mac(hass, entry, dongle):
    for mac, entity_id in (
        ("\0" * 8, "binary_sensor.wyzesense_0000000000000000"),
        ("\xff" * 8, "binary_sensor.wyzesense_ffffffffffffffff"),
        ("        ", None),
    ):
        dongle.event(mac, on=True)
        await wait_for(hass, lambda: mac in hass.data[DATA_HUB].sensors)
        await hass.async_block_till_done()
        entity_id = entity_id or er.async_get(hass).async_get_entity_id(
            "binary_sensor", "wyzesense", mac
        )
        assert state(hass, entity_id) == "on"
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert state(hass, entity_id) == "on"

    hub = hass.data[DATA_HUB]
    await hass.services.async_call(
        "wyzesense", "remove", {"mac": "00" * 8, "force": True}, blocking=True
    )
    assert "\0" * 8 not in hub.sensors
    task = hub.async_start_scan()
    await wait_for(hass_idle(hass), lambda: dongle.scanning)
    dongle.press_reset("\0" * 8)
    await task
    assert hub.scan["result"]["mac"] == "\0" * 8


async def test_issue_2_state_is_kept(hass, entry, dongle):
    dongle.event(DOOR, on=False)
    dongle.event("AA0000V2", kind=0x0E, on=True)
    new_id = "binary_sensor.wyzesense_aa0000v2"
    await wait_for(hass, lambda: state(hass, new_id) == "on")

    for hours in range(1, 13):
        async_fire_time_changed(hass, dt_util.utcnow() + timedelta(hours=hours))
        await hass.async_block_till_done()
    dongle.event("AA0000V2", kind=0x0E, event=0xA1)
    await hass.async_block_till_done()
    assert (state(hass, DOOR_ID), state(hass, new_id)) == ("off", "on")

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert (state(hass, DOOR_ID), state(hass, new_id)) == ("off", "on")


async def test_startup_only_sends_the_known_sequence(hass, entry, dongle):
    assert dongle.commands == [0x27, 0x14]


async def test_diagnostics(hass, entry):
    from custom_components.wyzesense.diagnostics import (
        async_get_config_entry_diagnostics,
    )

    assert DOOR not in str(await async_get_config_entry_diagnostics(hass, entry))
