"""Test the Technische Alternative CoE sensor."""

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
from custom_components.ta_coe.const import TYPE_SENSOR
from tests import setup_single_platform
from tests.const import (
    COEAPI_PACKAGE,
    COE_CHECK_SERVER_VERSION_PACKAGE,
    COE_VERSION_CHECK_PACKAGE,
    DUMMY_DEVICE_API_DATA,
    DUMMY_DEVICE_API_DATA_UNITLESS,
    DUMMY_DEVICE_API_DATA_ZERO,
    OBSERVER_GET_ALL_STATES,
)


@pytest.mark.asyncio
async def test_sensors(
    hass: HomeAssistant,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test the creation and values of the sensors."""

    await setup_single_platform(hass, mock_config_entry, Platform.SENSOR)
    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)


@pytest.mark.asyncio
async def test_sensor_unitless_channel_zero(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that a unit-less channel driven to 0 is reported as 0."""
    server_config = CoEServerConfig(coe_version=1)
    with (
        patch(
            COEAPI_PACKAGE,
            side_effect=[DUMMY_DEVICE_API_DATA] * 2
            + [DUMMY_DEVICE_API_DATA_UNITLESS] * 2
            + [DUMMY_DEVICE_API_DATA_ZERO] * 2,
        ),
        patch(OBSERVER_GET_ALL_STATES),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
    ):
        with patch("custom_components.ta_coe.PLATFORMS", [Platform.SENSOR]):
            assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        coordinator: CoEDataUpdateCoordinator = hass.data[DOMAIN][
            mock_config_entry.entry_id
        ]["coordinator"]

        await coordinator.async_refresh()
        await hass.async_block_till_done()
        assert hass.states.get("sensor.coe_analog_can1_1").state == "56.0"

        await coordinator.async_refresh()
        await hass.async_block_till_done()

    assert hass.states.get("sensor.coe_analog_can1_1").state == "0.0"


@pytest.mark.asyncio
async def test_sensor_missing_channel_unknown(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
) -> None:
    """Test that a vanished channel is reported as unknown instead of raising."""
    await setup_single_platform(hass, mock_config_entry, Platform.SENSOR)

    coordinator: CoEDataUpdateCoordinator = hass.data[DOMAIN][
        mock_config_entry.entry_id
    ]["coordinator"]

    coordinator.data[1][TYPE_SENSOR].pop(1)
    coordinator.async_set_updated_data(coordinator.data)
    await hass.async_block_till_done()

    assert hass.states.get("sensor.coe_analog_can1_1").state == STATE_UNKNOWN
