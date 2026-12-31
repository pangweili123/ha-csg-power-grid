# Added 2026-12-31 for v2.0.0. GPL-3.0, see NOTICE.md.
"""Private, per-entry/per-meter snapshots of readings, never sessions."""
from __future__ import annotations

from hashlib import sha256
import logging

from homeassistant.helpers.storage import Store

from .const import CONF_ELE_ACCOUNTS, DOMAIN

_LOGGER = logging.getLogger(__name__)


def meter_store(hass, entry, number):
    slug = sha256(f"{entry.entry_id}:{number}".encode()).hexdigest()[:32]
    return Store(hass, 1, f"{DOMAIN}.cache.{slug}", private=True, atomic_writes=True)


async def has_cached_data(hass, entry):
    for number in entry.data.get(CONF_ELE_ACCOUNTS, {}):
        try:
            data = await meter_store(hass, entry, number).async_load()
            if isinstance(data, dict) and isinstance(data.get("values"), dict) and data["values"]:
                return True
        except Exception:
            _LOGGER.warning("Could not open prior CSG readings at startup")
    return False


async def clear_entry_cache(hass, entry, account_num=None):
    numbers = [account_num] if account_num is not None else entry.data.get(CONF_ELE_ACCOUNTS, {})
    for number in numbers:
        await meter_store(hass, entry, number).async_remove()
