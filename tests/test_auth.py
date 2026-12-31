"""Exercise setup and authentication with synthetic HA and CSG clients."""
import sys
from pathlib import Path
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "custom_components"))
import unittest
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, patch

from requests import ConnectionError


def module(name, **attrs):
    result = ModuleType(name)
    result.__dict__.update(attrs)
    sys.modules[name] = result
    return result


class AuthFailed(Exception):
    pass


class NotReady(Exception):
    pass


class AbortFlow(Exception):
    pass


class FakeFlow:
    def __init_subclass__(cls, domain=None):
        super().__init_subclass__()

    def __init__(self):
        self.context = {}

    def async_show_menu(self, **kwargs):
        return {"type": "menu", **kwargs}

    def async_show_form(self, **kwargs):
        return {"type": "form", **kwargs}

    def async_abort(self, reason):
        return {"type": "abort", "reason": reason}

    async def async_set_unique_id(self, unique_id):
        self.context["unique_id"] = unique_id

    def _abort_if_unique_id_configured(self):
        if self.context["unique_id"] == self.hass.entry.unique_id:
            raise AbortFlow("already_configured")

    def async_create_entry(self, title, data):
        return {"type": "create_entry", "title": title, "data": data}

    def async_update_reload_and_abort(self, entry, *, data):
        self.hass.config_entries.updates.append((entry, data))
        return self.async_abort("reauth_successful")


def install_ha_stubs():
    config_entries = module(
        "homeassistant.config_entries", ConfigEntry=object, ConfigFlow=FakeFlow,
        ConfigFlowResult=dict, OptionsFlow=FakeFlow,
    )
    module("homeassistant", config_entries=config_entries)
    module("homeassistant.const", CONF_PASSWORD="password", CONF_USERNAME="username",
           Platform=SimpleNamespace(SENSOR="sensor"))
    module("homeassistant.core", HomeAssistant=object, callback=lambda fn: fn)
    module("homeassistant.exceptions", ConfigEntryAuthFailed=AuthFailed,
           ConfigEntryNotReady=NotReady)
    module("homeassistant.helpers", entity_registry=SimpleNamespace())
    module("homeassistant.helpers.device_registry", DeviceEntry=object)
    module("homeassistant.helpers.selector", TextSelector=lambda value: value,
           TextSelectorConfig=lambda **kwargs: kwargs,
           TextSelectorType=SimpleNamespace(PASSWORD="password"))
    module("voluptuous", Schema=lambda schema: schema, Required=lambda key, **_: key,
           All=lambda *args, **_: args, Length=lambda **kwargs: kwargs,
           Range=lambda **kwargs: kwargs)


install_ha_stubs()
has_cached_data = AsyncMock(return_value=False)
clear_entry_cache = AsyncMock()
module("china_southern_power_grid_stat.cache_data", has_cached_data=has_cached_data,
       clear_entry_cache=clear_entry_cache, meter_store=object)

import china_southern_power_grid_stat as integration
from china_southern_power_grid_stat import config_flow
from china_southern_power_grid_stat.csg_client import CSGAPIError, NotLoggedIn

ACCOUNT = "0" * 10 + "1"
OLD = uuid4().hex
NEW = uuid4().hex
DUMMY = uuid4().hex[:12]
OTHER_ACCOUNT = "0" * 10 + "2"


class FakeCSGClient:
    verify_result = True
    mobile = ACCOUNT
    qr_status = (True, NEW)
    sent_messages = []
    closed = 0

    @classmethod
    def load(cls, data):
        return cls()

    def verify_login(self):
        if isinstance(self.verify_result, Exception):
            raise self.verify_result
        return self.verify_result

    def close(self):
        type(self).closed += 1

    def api_send_login_sms(self, username):
        self.sent_messages.append(username)

    def api_login_with_sms_code(self, username, sms_code):
        return NEW

    def api_login_with_password_and_sms_code(self, username, password, sms_code):
        if password != DUMMY:
            raise AssertionError("password did not reach the test client")
        return NEW

    def api_create_login_qr_code(self, channel):
        return "synthetic-id", "https://example.invalid/qr"

    def api_get_qr_login_status(self, login_id):
        return self.qr_status

    def set_authentication_params(self, auth_token):
        self.auth_token = auth_token

    def api_get_user_info(self):
        return {"mobile": self.mobile}


class FakeHass:
    def __init__(self):
        self.data = {}
        self.is_running = True
        self.loop = SimpleNamespace(time=lambda: 7)
        self.entry = SimpleNamespace(
            entry_id="synthetic-entry",
            unique_id=f"CSG-{ACCOUNT}",
            data={
                "username": ACCOUNT,
                "password": DUMMY,
                "auth_token": OLD,
                "accounts": {"synthetic-meter": {}},
                "settings": {"update_interval": 300},
                "other_setting": "preserve-me",
            },
        )
        self.config_entries = SimpleNamespace(
            async_get_entry=lambda entry_id: self.entry,
            async_forward_entry_setups=AsyncMock(),
            async_unload_platforms=AsyncMock(return_value=True),
            async_entries=lambda domain: [self.entry],
            async_update_entry=self.async_update_entry,
            updates=[],
        )

    def async_update_entry(self, entry, *, data):
        self.config_entries.updates.append((entry, data))

    async def async_add_executor_job(self, callback, *args):
        return callback(*args)


class AuthenticationTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.hass = FakeHass()
        self.entry = self.hass.entry
        self.flow = config_flow.CSGConfigFlow()
        self.flow.hass = self.hass
        self.flow.context["entry_id"] = self.entry.entry_id
        FakeCSGClient.verify_result = True
        FakeCSGClient.mobile = ACCOUNT
        FakeCSGClient.closed = 0
        FakeCSGClient.sent_messages.clear()
        has_cached_data.reset_mock()
        has_cached_data.return_value = False
        stack = self.enterContext
        stack(patch.object(integration, "CSGClient", FakeCSGClient))
        stack(patch.object(config_flow, "CSGClient", FakeCSGClient))

    async def test_network_fault_retries_without_reauthentication(self):
        for error in (ConnectionError("synthetic DNS"), CSGAPIError("synthetic")):
            FakeCSGClient.verify_result = error
            with self.assertRaises(NotReady):
                await integration.async_setup_entry(self.hass, self.entry)
        self.hass.config_entries.async_forward_entry_setups.assert_not_awaited()
        self.assertEqual(FakeCSGClient.closed, 2)
        self.assertEqual(self.hass.config_entries.updates, [])
        self.assertIn("password", self.entry.data)

    async def test_network_fault_with_cache_sets_up(self):
        FakeCSGClient.verify_result = ConnectionError("synthetic DNS")
        has_cached_data.return_value = True
        self.assertTrue(await integration.async_setup_entry(self.hass, self.entry))
        self.hass.config_entries.async_forward_entry_setups.assert_awaited_once()

    async def test_expired_session_uses_ha_reauth_even_if_cached(self):
        has_cached_data.return_value = True
        for result in (False, NotLoggedIn("synthetic")):
            FakeCSGClient.verify_result = result
            with self.assertRaises(AuthFailed):
                await integration.async_setup_entry(self.hass, self.entry)
        self.hass.config_entries.async_forward_entry_setups.assert_not_awaited()
        has_cached_data.assert_not_awaited()

    async def test_cold_start_delay_is_shared_and_reload_skips_it(self):
        self.hass.is_running = False
        with patch.object(integration.asyncio, "sleep", new_callable=AsyncMock) as delay:
            await integration.async_setup_entry(self.hass, self.entry)
            delay.assert_awaited_once_with(15)
            self.hass.loop.time = lambda: 17
            await integration.async_setup_entry(self.hass, self.entry)
            self.assertEqual(delay.await_args.args, (5,))
            self.hass.is_running = True
            await integration.async_setup_entry(self.hass, self.entry)
            self.assertEqual(delay.await_count, 2)

    async def start_reauth(self):
        await self.flow.async_step_reauth(self.entry.data)
        return await self.flow.async_step_reauth_confirm({})

    async def test_reauth_qr_replaces_only_session_data(self):
        menu = await self.start_reauth()
        self.assertEqual(len(menu["menu_options"]), 5)
        await self.flow.async_step_csg_qr_login()
        result = await self.flow.async_step_qr_login({"refresh_qr_code": False})
        self.assertEqual(result["reason"], "reauth_successful")
        entry, data = self.hass.config_entries.updates[0]
        self.assertIs(entry, self.entry)
        self.assertEqual(data["accounts"], entry.data["accounts"])
        self.assertEqual(data["settings"], entry.data["settings"])
        self.assertEqual(data["other_setting"], entry.data["other_setting"])
        self.assertEqual(data["auth_token"], NEW)
        self.assertNotIn("password", data)
        self.assertEqual(entry.unique_id, f"CSG-{ACCOUNT}")
        self.assertFalse(self.flow._login_data)

    async def test_reauth_wrong_qr_account_cannot_change_existing_entry(self):
        await self.start_reauth()
        FakeCSGClient.mobile = OTHER_ACCOUNT
        await self.flow.async_step_wx_qr_login()
        result = await self.flow.async_step_qr_login({"refresh_qr_code": False})
        self.assertEqual(result["reason"], "wrong_account")
        self.assertEqual(self.hass.config_entries.updates, [])

    async def test_reauth_wrong_sms_input_sends_no_message(self):
        await self.start_reauth()
        result = await self.flow.async_step_sms_login({"username": OTHER_ACCOUNT})
        self.assertEqual(result["errors"], {"username": "wrong_account"})
        self.assertEqual(FakeCSGClient.sent_messages, [])

    async def test_reauth_checks_sms_server_identity(self):
        await self.start_reauth()
        await self.flow.async_step_sms_login({"username": ACCOUNT})
        FakeCSGClient.mobile = OTHER_ACCOUNT
        result = await self.flow.async_step_validate_sms_code({"sms_code": "0" * 6})
        self.assertEqual(result["reason"], "wrong_account")
        self.assertEqual(self.hass.config_entries.updates, [])

    async def test_new_password_login_does_not_store_secret(self):
        await self.flow.async_step_user()
        await self.flow.async_step_sms_pwd_login(
            {"username": OTHER_ACCOUNT, "password": DUMMY}
        )
        result = await self.flow.async_step_validate_sms_code({"sms_code": "0" * 6})
        self.assertEqual(result["type"], "create_entry")
        self.assertEqual(result["title"], f"CSG-{OTHER_ACCOUNT}")
        self.assertNotIn("password", result["data"])
        self.assertNotIn("user_data", self.flow.context)
        self.assertFalse(self.flow._login_data)

    async def test_new_login_still_rejects_duplicate_before_sending_sms(self):
        await self.flow.async_step_user()
        with self.assertRaisesRegex(AbortFlow, "already_configured"):
            await self.flow.async_step_sms_login({"username": ACCOUNT})
        self.assertEqual(FakeCSGClient.sent_messages, [])

    async def test_options_reject_a_recently_added_account(self):
        options = config_flow.CSGOptionsFlowHandler()
        options.hass = self.hass
        options.config_entry = self.entry
        result = await options.async_step_add_account({"account_number": "synthetic-meter"})
        self.assertEqual(result["reason"], "account_already_added")
        self.assertEqual(self.hass.config_entries.updates, [])

    async def test_options_copy_settings_before_update(self):
        options = config_flow.CSGOptionsFlowHandler()
        options.hass = self.hass
        options.config_entry = self.entry
        result = await options.async_step_settings({"update_interval": 600})
        self.assertEqual(result["type"], "create_entry")
        _, data = self.hass.config_entries.updates[0]
        self.assertEqual(data["settings"]["update_interval"], 600)
        self.assertEqual(self.entry.data["settings"]["update_interval"], 300)


if __name__ == "__main__":
    unittest.main()
