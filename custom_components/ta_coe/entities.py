"""Helpers to add entities for CoE channels."""

from __future__ import annotations

from collections.abc import Callable

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import CoEDataUpdateCoordinator


def async_setup_channel_entities(
    entry: ConfigEntry,
    coordinator: CoEDataUpdateCoordinator,
    entity_type: str,
    factory: Callable[[CoEDataUpdateCoordinator, int, int], CoordinatorEntity],
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Add entities for all known channels and track newly appearing ones.

    A CoE server starts without channel data after a restart and is only
    populated once the C.M.I. pushes new values. Channels that appear in a
    later coordinator update must therefore also become entities, otherwise
    they stay unavailable until the config entry is reloaded.
    """
    known: set[tuple[int, int]] = set()

    @callback
    def _async_add_new_entities() -> None:
        """Add entities for channels that have no entity yet."""
        new_entities: list[CoordinatorEntity] = []

        for can_id, data in coordinator.data.items():
            for index in data[entity_type]:
                if (can_id, index) in known:
                    continue
                known.add((can_id, index))
                new_entities.append(factory(coordinator, can_id, index))

        if new_entities:
            async_add_entities(new_entities)

    _async_add_new_entities()
    entry.async_on_unload(coordinator.async_add_listener(_async_add_new_entities))
