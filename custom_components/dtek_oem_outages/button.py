"""Button platform for DTEK OEM Outages."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import DtekConfigEntry, DtekCoordinator
from .entity import DtekEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: DtekConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the refresh button."""
    async_add_entities([DtekRefreshButton(entry.runtime_data)])


class DtekRefreshButton(DtekEntity, ButtonEntity):
    """Button to trigger an immediate DTEK schedule and address refresh."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: DtekCoordinator) -> None:
        """Initialize the refresh button."""
        super().__init__(coordinator, "refresh")

    async def async_press(self) -> None:
        """Request a refresh, respecting the coordinator cooldown."""
        if self.coordinator.refresh_due(dt_util.utcnow()):
            await self.coordinator.async_refresh()
