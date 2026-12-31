# -*- coding: utf-8 -*-
# Modified 2026-12-31 for v2.0.0, based on CubicPill v1.2.0. GPL-3.0, see NOTICE.md.
"""The China Southern Power Grid Statistics integration."""
from __future__ import annotations

import asyncio
import logging
import time
from contextlib import contextmanager

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
from homeassistant.helpers import entity_registry
from homeassistant.helpers.device_registry import DeviceEntry
from requests import RequestException

from .cache_data import clear_entry_cache, has_cached_data
from .const import (
    CONF_AUTH_TOKEN,
    CONF_ELE_ACCOUNTS,
    CONF_LOGIN_TYPE,
    CONF_UPDATED_AT,
    DOMAIN,
)
from .csg_client import (
    CSGAPIError,
    CSGClient,
    InvalidCredentials,
    NotLoggedIn,
)
PLATFORMS: list[Platform] = [Platform.SENSOR]
_LOGGER = logging.getLogger(__name__)
_STARTUP_NOT_BEFORE = f"{DOMAIN}_startup_not_before"
_STARTUP_DELAY_SECONDS = 15
_SERVICE_ERRORS = (RequestException, CSGAPIError, OSError, KeyError, TypeError, ValueError)


@contextmanager
def _closing_client(client: CSGClient):
    """Close a client used for a single operation in the executor."""
    try:
        yield client
    finally:
        if close := getattr(client, "close", None):
            close()


def _verify_session(auth_token: str) -> bool:
    """Verify a temporary session and release its connections."""
    with _closing_client(CSGClient.load({CONF_AUTH_TOKEN: auth_token})) as client:
        return client.verify_login()


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up China Southern Power Grid Statistics from a config entry."""
    domain_data = hass.data.setdefault(DOMAIN, {})
    auth_token = entry.data.get(CONF_AUTH_TOKEN)
    if not auth_token:
        raise ConfigEntryAuthFailed("South China Power Grid login is required")

    if not hass.is_running:
        now = hass.loop.time()
        not_before = hass.data.setdefault(
            _STARTUP_NOT_BEFORE, now + _STARTUP_DELAY_SECONDS
        )
        if now < not_before:
            await asyncio.sleep(not_before - now)

    try:
        logged_in = await hass.async_add_executor_job(_verify_session, auth_token)
    except (InvalidCredentials, NotLoggedIn):
        raise ConfigEntryAuthFailed(
            "South China Power Grid login has expired"
        ) from None
    except _SERVICE_ERRORS:
        if not await has_cached_data(hass, entry):
            raise ConfigEntryNotReady(
                "South China Power Grid is temporarily unavailable"
            ) from None
    else:
        if not logged_in:
            raise ConfigEntryAuthFailed("South China Power Grid login has expired")

    domain_data[entry.entry_id] = {}
    try:
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except (Exception, asyncio.CancelledError):
        domain_data.pop(entry.entry_id, None)
        raise

    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok


async def async_remove_config_entry_device(
    hass: HomeAssistant, config_entry: ConfigEntry, device_entry: DeviceEntry
) -> bool:
    """Remove device"""
    account_num = next(
        (identifier for domain, identifier in device_entry.identifiers if domain == DOMAIN),
        None,
    )
    accounts = dict(config_entry.data[CONF_ELE_ACCOUNTS])
    if account_num is None:
        return False

    # remove entities
    entity_reg = entity_registry.async_get(hass)
    for entity in entity_registry.async_entries_for_config_entry(
        entity_reg, config_entry.entry_id
    ):
        if entity.unique_id.startswith(f"{DOMAIN}.{account_num}."):
            entity_reg.async_remove(entity.entity_id)

    # update config entry
    accounts.pop(account_num, None)
    new_data = config_entry.data.copy()
    new_data[CONF_ELE_ACCOUNTS] = accounts
    new_data[CONF_UPDATED_AT] = str(int(time.time() * 1000))
    hass.config_entries.async_update_entry(
        config_entry,
        data=new_data,
    )
    await clear_entry_cache(hass, config_entry, account_num)
    return True


async def async_remove_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Handle removal of an entry."""
    await clear_entry_cache(hass, entry)
    auth_token = entry.data.get(CONF_AUTH_TOKEN)
    if not auth_token:
        return

    def client_logout() -> None:
        with _closing_client(CSGClient.load({CONF_AUTH_TOKEN: auth_token})) as client:
            if client.verify_login():
                client.logout(entry.data[CONF_LOGIN_TYPE])

    try:
        await hass.async_add_executor_job(client_logout)
    except (InvalidCredentials, NotLoggedIn):
        pass
    except _SERVICE_ERRORS:
        _LOGGER.debug("Could not close the South China Power Grid login remotely")
