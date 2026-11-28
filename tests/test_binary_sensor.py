"""Test the Technische Alternative CoE binary sensors."""

from unittest.mock import patch

import pytest
from homeassistant.const import STATE_UNKNOWN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import (
    MockConfigEntry,
    snapshot_platform,
)
from syrupy import SnapshotAssertion
from ta_cmi import CoEServerConfig

from custom_components.ta_coe import DOMAIN, CoEDataUpdateCoordinator
from tests import setup_single_platform
from tests.const import (
    COEAPI_PACKAGE,
    COE_CHECK_SERVER_VERSION_PACKAGE,
    COE_VERSION_CHECK_PACKAGE,
    DUMMY_DEVICE_API_DATA,
    DUMMY_DEVICE_API_DATA_NO_DIGITAL,
    OBSERVER_GET_ALL_STATES,
)


@pytest.mark.asyncio
async def test_binary_sensors(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test the creation and values of the binary sensors."""
    await setup_single_platform(hass, mock_config_entry, Platform.BINARY_SENSOR)
    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)


@pytest.mark.asyncio
async def test_binary_sensor_missing_channel_unknown(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that a vanished digital channel is unknown instead of raising."""
    server_config = CoEServerConfig(coe_version=1)
    with (
        patch(
            COEAPI_PACKAGE,
            side_effect=[DUMMY_DEVICE_API_DATA] * 2
            + [DUMMY_DEVICE_API_DATA_NO_DIGITAL] * 2,
        ),
        patch(OBSERVER_GET_ALL_STATES),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
    ):
        with patch("custom_components.ta_coe.PLATFORMS", [Platform.BINARY_SENSOR]):
            assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        coordinator: CoEDataUpdateCoordinator = hass.data[DOMAIN][
            mock_config_entry.entry_id
        ]["coordinator"]

        await coordinator.async_refresh()
        await hass.async_block_till_done()

    assert hass.states.get("binary_sensor.coe_digital_can1_1").state == STATE_UNKNOWN
