import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))

from pytest_homeassistant_custom_component.common import MockConfigEntry

from .fake_dongle import FakeDongle

DOOR, MOTION = "777A4656", "77B00001"


@pytest.fixture(autouse=True)
def custom_integrations(enable_custom_integrations):
    pass


@pytest.fixture(autouse=True)
def without_frontend(hass):
    hass.config.components.add("frontend")


@pytest.fixture(autouse=True)
def short_retries(monkeypatch):
    monkeypatch.setattr("custom_components.wyzesense.hub.RETRY_MIN", 0.2)


@pytest.fixture
def dongle():
    dongle = FakeDongle([DOOR, MOTION])
    yield dongle
    dongle.unplug()


@pytest.fixture
async def entry(hass, hass_storage, dongle):
    entry = MockConfigEntry(domain="wyzesense", data={"device": dongle.path})
    entry.add_to_hass(hass)
    hass_storage["wyzesense"] = {"version": 1, "key": "wyzesense", "data": [DOOR, MOTION]}
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    yield entry
    if entry.state.recoverable:
        await hass.config_entries.async_unload(entry.entry_id)
