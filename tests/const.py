from typing import Any

from homeassistant.const import CONF_HOST

from custom_components.ta_coe import (
    CONF_ANALOG_ENTITIES,
    CONF_CAN_IDS,
    CONF_DIGITAL_ENTITIES,
    CONF_ENTITIES_TO_SEND,
)

COEAPI_PACKAGE = "ta_cmi.coe_api.CoEAPI.get_coe_data"
COE_SEND_ANALOG_VALUES_PACKAGE = "ta_cmi.coe.CoE.send_analog_values"
COE_SEND_DIGITAL_VALUES_PACKAGE = "ta_cmi.coe.CoE.send_digital_values"
COE_SEND_ANALOG_VALUES_V2_PACKAGE = "ta_cmi.coe.CoE.send_analog_values_v2"
COE_SEND_DIGITAL_VALUES_V2_PACKAGE = "ta_cmi.coe.CoE.send_digital_values_v2"
COEAPI_RAW_REQUEST_PACKAGE = "ta_cmi.coe_api.CoEAPI._make_request_get"
COE_VERSION_CHECK_PACKAGE = "ta_cmi.coe.CoEAPI.get_coe_version"
COE_CHECK_SERVER_VERSION_PACKAGE = "ta_cmi.coe.CoE.get_server_config"
SETUP_ENTRY_PACKAGE = "custom_components.ta_coe.async_setup_entry"
STATE_AVAILABLE_PACKAGE = "homeassistant.core.StateMachine.get"
STATE_SENDER_UPDATE_DIGITAL_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender.StateSender.update_digital_manuel"
)
STATE_SENDER_UPDATE_ANALOG_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender.StateSender.update_analog_manuel"
)
STATE_SENDER_STUB_UPDATE_DIGITAL_PACKAGE = "tests.common.StubStateSender.update_digital"
STATE_SENDER_STUB_UPDATE_ANALOG_PACKAGE = "tests.common.StubStateSender.update_analog"
STATE_SENDER_STUB_UPDATE = "tests.common.StubStateSender.update"
STATE_SENDER_V1_UPDATE_DIGITAL_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v1.StateSenderV1.update_digital_manuel"
)
STATE_SENDER_V1_UPDATE_ANALOG_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v1.StateSenderV1.update_analog_manuel"
)
STATE_SENDER_V1_UPDATE_DIGITAL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v1.StateSenderV1.update_digital"
)
STATE_SENDER_V1_UPDATE_ANALOG_PACKAGE = (
    "custom_components.ta_coe.state_sender_v1.StateSenderV1.update_analog"
)
STATE_SENDER_V1_UPDATE = "custom_components.ta_coe.state_sender_v1.StateSenderV1.update"
STATE_SENDER_V2_UPDATE_DIGITAL_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v2.StateSenderV2.update_digital_manuel"
)
STATE_SENDER_V2_UPDATE_ANALOG_MANUEL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v2.StateSenderV2.update_analog_manuel"
)
STATE_SENDER_V2_UPDATE_DIGITAL_PACKAGE = (
    "custom_components.ta_coe.state_sender_v2.StateSenderV2.update_digital"
)
STATE_SENDER_V2_UPDATE_ANALOG_PACKAGE = (
    "custom_components.ta_coe.state_sender_v2.StateSenderV2.update_analog"
)
STATE_SENDER_V2_UPDATE = "custom_components.ta_coe.state_sender_v2.StateSenderV2.update"
OBSERVER_GET_ALL_STATES = (
    "custom_components.ta_coe.state_observer.StateObserver.get_all_states"
)
REFRESH_TASK_START_PACKAGE = "custom_components.ta_coe.refresh_task.RefreshTask.start"

DUMMY_DEVICE_API_DATA: dict[str, Any] = {
    "digital": [{"value": True, "unit": 43}],
    "analog": [
        {"value": 34.4, "unit": 1},
        {"value": 50, "unit": 11},
        {"value": 60, "unit": 12},
        {"value": 60, "unit": 19},
    ],
    "last_update_unix": 1680410064.03764,
    "last_update": "2023-04-01T12:00:00",
}

DUMMY_CONFIG_ENTRY: dict[str, Any] = {
    CONF_HOST: "http://192.168.2.101",
    CONF_CAN_IDS: [1, 20],
    CONF_ENTITIES_TO_SEND: {
        CONF_ANALOG_ENTITIES: [{"id": 1, "entity_id": "sensor.coe_analog"}],
        CONF_DIGITAL_ENTITIES: [{"id": 1, "entity_id": "binary_sensor.coe_digital"}],
    },
}

DUMMY_DEVICE_API_DATA_UNITLESS: dict[str, Any] = {
    "digital": [{"value": True, "unit": 43}],
    "analog": [
        {"value": 56.0, "unit": 0},
        {"value": 50, "unit": 11},
        {"value": 60, "unit": 12},
        {"value": 60, "unit": 19},
    ],
    "last_update_unix": 1680410064.03764 + 100,
    "last_update": "2023-04-01T12:01:40",
}

DUMMY_DEVICE_API_DATA_ZERO: dict[str, Any] = {
    "digital": [{"value": True, "unit": 43}],
    "analog": [
        {"value": 0, "unit": 0},
        {"value": 50, "unit": 11},
        {"value": 60, "unit": 12},
        {"value": 60, "unit": 19},
    ],
    "last_update_unix": 1680410064.03764 + 200,
    "last_update": "2023-04-01T12:03:20",
}

DUMMY_DEVICE_API_DATA_NO_DIGITAL: dict[str, Any] = {
    "digital": [],
    "analog": [
        {"value": 34.4, "unit": 1},
        {"value": 50, "unit": 11},
        {"value": 60, "unit": 12},
        {"value": 60, "unit": 19},
    ],
    "last_update_unix": 1680410064.03764 + 300,
    "last_update": "2023-04-01T12:05:00",
}
