from datetime import timedelta
from typing import Any
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed
from ta_cmi import ApiError, CoEServerConfig

from custom_components.ta_coe import (
    CONF_ANALOG_ENTITIES,
    CONF_CAN_IDS,
    CONF_DIGITAL_ENTITIES,
    CONF_ENTITIES_TO_SEND,
    DOMAIN,
    FREE_SLOT_MARKER_ANALOG,
    FREE_SLOT_MARKER_DIGITAL,
    CoEDataUpdateCoordinator,
)
from tests.const import (
    COEAPI_PACKAGE,
    COE_CHECK_SERVER_VERSION_PACKAGE,
    COE_VERSION_CHECK_PACKAGE,
    DUMMY_DEVICE_API_DATA,
    OBSERVER_GET_ALL_STATES,
    REFRESH_TASK_START_PACKAGE,
)

server_config = CoEServerConfig(coe_version=2)

ENTRY_DATA: dict[str, Any] = {
    CONF_HOST: "http://192.168.2.101",
    CONF_CAN_IDS: [1, 20],
    CONF_ENTITIES_TO_SEND: {
        CONF_ANALOG_ENTITIES: [{"id": 2, "entity_id": "sensor.coe_analog_2"}],
        CONF_DIGITAL_ENTITIES: [{"id": 2, "entity_id": "binary_sensor.coe_digital_2"}],
    },
}


@pytest.mark.asyncio
async def test_config_migration_from1_1(hass: HomeAssistant) -> None:
    """Test the migration to a new configuration layout."""

    with (
        patch(COEAPI_PACKAGE, return_value=DUMMY_DEVICE_API_DATA),
        patch(OBSERVER_GET_ALL_STATES),
        patch(REFRESH_TASK_START_PACKAGE),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
    ):
        old_entry: dict[str, Any] = {
            CONF_HOST: "http://192.168.2.101",
            CONF_CAN_IDS: [1, 20],
            CONF_ENTITIES_TO_SEND: {
                1: FREE_SLOT_MARKER_ANALOG,
                2: FREE_SLOT_MARKER_DIGITAL,
                3: "sensor.coe_analog_2",
                4: "binary_sensor.coe_digital_2",
            },
        }

        conf_entry: MockConfigEntry = MockConfigEntry(
            domain=DOMAIN, title="CoE", data=old_entry, minor_version=1, version=1
        )

        conf_entry.add_to_hass(hass)

        await hass.config_entries.async_setup(conf_entry.entry_id)
        await hass.async_block_till_done()

        assert dict(conf_entry.data) == ENTRY_DATA
        assert conf_entry.state is ConfigEntryState.LOADED
        assert conf_entry.version == 1
        assert conf_entry.minor_version == 2


@pytest.mark.asyncio
async def test_config_migration_from1_1_no_send_config(hass: HomeAssistant) -> None:
    """Test the migration to a new configuration layout with no send config."""

    with (
        patch(COEAPI_PACKAGE, return_value=DUMMY_DEVICE_API_DATA),
        patch(OBSERVER_GET_ALL_STATES),
        patch(REFRESH_TASK_START_PACKAGE),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
    ):
        old_entry: dict[str, Any] = {
            CONF_HOST: "http://192.168.2.101",
            CONF_CAN_IDS: [1, 20],
        }

        conf_entry: MockConfigEntry = MockConfigEntry(
            domain=DOMAIN, title="CoE", data=old_entry, minor_version=1, version=1
        )

        conf_entry.add_to_hass(hass)

        await hass.config_entries.async_setup(conf_entry.entry_id)
        await hass.async_block_till_done()

        assert dict(conf_entry.data) == {
            **old_entry,
            CONF_ENTITIES_TO_SEND: {
                CONF_ANALOG_ENTITIES: [],
                CONF_DIGITAL_ENTITIES: [],
            },
        }
        assert conf_entry.state is ConfigEntryState.LOADED
        assert conf_entry.version == 1
        assert conf_entry.minor_version == 2


async def test_config_migration_downgrade(
    hass: HomeAssistant,
) -> None:
    """Test the migration to an old version."""

    conf_entry: MockConfigEntry = MockConfigEntry(
        domain=DOMAIN, title="CoE", data=ENTRY_DATA, version=2
    )

    conf_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(conf_entry.entry_id)
    await hass.async_block_till_done()

    assert dict(conf_entry.data) == ENTRY_DATA
    assert conf_entry.state is ConfigEntryState.MIGRATION_ERROR


async def test_setup_retries_when_server_unreachable(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test that setup is retried when the CoE server is not reachable."""
    with (
        patch(
            COEAPI_PACKAGE,
            side_effect=ApiError("Could not connect"),
        ),
        patch(
            COE_CHECK_SERVER_VERSION_PACKAGE,
            side_effect=ApiError("Could not connect"),
        ),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_retries_when_server_config_unreachable(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test that a failing CoE server config request leads to a retry."""
    with (
        patch(COEAPI_PACKAGE, return_value=DUMMY_DEVICE_API_DATA),
        patch(
            COE_CHECK_SERVER_VERSION_PACKAGE,
            side_effect=ApiError("Could not connect"),
        ),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_setup_recovers_when_server_becomes_available(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test that the entry recovers on its own once the server is reachable."""
    server_config = CoEServerConfig(coe_version=1)

    with (
        patch(COEAPI_PACKAGE, side_effect=ApiError("Could not connect")),
        patch(
            COE_CHECK_SERVER_VERSION_PACKAGE,
            side_effect=ApiError("Could not connect"),
        ),
        patch(OBSERVER_GET_ALL_STATES),
        patch(REFRESH_TASK_START_PACKAGE),
    ):
        await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY

        with (
            patch(COEAPI_PACKAGE, return_value=DUMMY_DEVICE_API_DATA),
            patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
            patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        ):
            # Simulate the add-on finishing its start
            async_fire_time_changed(hass, dt_util.utcnow() + timedelta(seconds=11))
            await hass.async_block_till_done(wait_background_tasks=True)

        await hass.async_block_till_done(wait_background_tasks=True)

    assert mock_config_entry.state is ConfigEntryState.LOADED
    assert hass.states.get("sensor.coe_analog_can1_1").state == "34.4"
    assert hass.states.get("binary_sensor.coe_digital_can1_1").state == "on"


async def test_entities_added_when_channels_appear_later(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test that entities are added once the CoE server reports channels."""
    server_config = CoEServerConfig(coe_version=1)

    with (
        patch(COEAPI_PACKAGE, return_value=None),
        patch(COE_CHECK_SERVER_VERSION_PACKAGE, return_value=server_config),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
        patch(OBSERVER_GET_ALL_STATES),
        patch(REFRESH_TASK_START_PACKAGE),
    ):
        with patch("custom_components.ta_coe.PLATFORMS", [Platform.SENSOR]):
            assert await hass.config_entries.async_setup(mock_config_entry.entry_id)
        await hass.async_block_till_done()

        assert mock_config_entry.state is ConfigEntryState.LOADED
        # The CoE server has no data yet, so no entities exist
        assert hass.states.get("sensor.coe_analog_can1_1") is None

        coordinator: CoEDataUpdateCoordinator = hass.data[DOMAIN][
            mock_config_entry.entry_id
        ]["coordinator"]

    with (
        patch(COEAPI_PACKAGE, return_value=DUMMY_DEVICE_API_DATA),
        patch(COE_VERSION_CHECK_PACKAGE, return_value=None),
    ):
        await coordinator.async_refresh()
        await hass.async_block_till_done()

    assert hass.states.get("sensor.coe_analog_can1_1").state == "34.4"
    assert hass.states.get("sensor.coe_analog_can20_1").state == "34.4"
