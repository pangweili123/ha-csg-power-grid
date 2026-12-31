"""Isolated opt-in migration checks. All identities are synthetic."""
from copy import deepcopy
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch
from uuid import uuid4

from test_auth import ACCOUNT, OTHER_ACCOUNT, FakeHass, config_flow as flow


def linked(number):
    return NS(account_number=number, dump=lambda: {"account_number": number, "current": True})


class MigrationTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.flow = flow.CSGConfigFlow()
        self.flow.hass = FakeHass()
        self.old = self.flow.hass.entry
        self.old.disabled_by = "user"
        self.old.data["accounts"] = {"first": {"stale": True}, "second": {}}
        self.legacy = [self.old]
        self.current = []
        self.flow.hass.entry = NS(unique_id=None)
        self.flow.hass.config_entries.async_entries = (
            lambda domain: self.legacy if domain == "china_southern_power_grid_stat" else self.current
        )
        self.session = uuid4().hex
        self.load = self.enterContext(patch.object(
            flow.CSGOptionsFlowHandler, "_get_linked_accounts",
            return_value=[linked("first"), linked("second"), linked("unselected")],
        ))

    async def start(self, account=ACCOUNT):
        return await self.flow._async_finish_login(self.session, "11", account)

    async def submit(self, accept=True):
        return await self.flow.async_step_migrate({"import_legacy": accept})

    async def test_only_new_session_and_current_bindings(self):
        old = deepcopy(self.old.data)
        self.assertEqual((await self.start())["step_id"], "migrate")
        self.load.assert_not_called()
        result = await self.submit()
        self.load.assert_called_once_with(self.session)
        self.assertEqual(self.old.data, old)
        self.assertEqual(result["data"]["auth_token"], self.session)
        self.assertEqual(set(result["data"]["accounts"]), {"first", "second"})
        self.assertTrue(result["data"]["accounts"]["first"]["current"])
        self.assertEqual(result["data"]["settings"], {"update_interval": 300})
        self.assertNotIn("password", result["data"])
        self.assertNotIn("other_setting", result["data"])
        self.assertNotIn(ACCOUNT, result["title"])
        self.assertIsNone(self.flow._pending_entry)
        self.assertEqual((await self.submit())["type"], "abort")

    async def test_skip_no_network(self):
        await self.start()
        self.assertEqual((await self.submit(False))["data"]["accounts"], {})
        self.load.assert_not_called()

    async def test_other_or_active_or_multiple_sources(self):
        self.assertEqual((await self.start(OTHER_ACCOUNT))["type"], "create_entry")
        self.old.disabled_by = None
        self.assertEqual((await self.start())["type"], "create_entry")
        self.old.disabled_by = "user"
        self.legacy.append(deepcopy(self.old))
        self.assertEqual((await self.start())["type"], "create_entry")
        self.load.assert_not_called()

    async def test_missing_or_duplicate_account_is_not_silently_migrated(self):
        await self.start()
        for entries in ([linked("first")], [linked("first"), linked("first")]):
            self.load.return_value = entries
            self.assertEqual((await self.submit())["errors"]["base"], "legacy_changed")
        self.assertEqual((await self.submit(False))["data"]["accounts"], {})

    async def test_account_already_added_in_plus(self):
        await self.start()
        self.current.append(NS(data={"accounts": {"second": {}}}))
        self.assertEqual((await self.submit())["errors"]["base"], "legacy_changed")

    async def test_disappearing_source(self):
        await self.start()
        self.legacy.clear()
        self.assertEqual((await self.submit())["errors"]["base"], "legacy_changed")
        self.load.assert_not_called()

    async def test_source_changed_during_request(self):
        await self.start()
        def change(_):
            self.old.disabled_by = None
            return [linked("first"), linked("second")]
        self.load.side_effect = change
        self.assertEqual((await self.submit())["errors"]["base"], "legacy_changed")

    async def test_bad_interval_falls_back(self):
        self.old.data["settings"]["update_interval"] = -1
        await self.start()
        self.assertEqual((await self.submit())["data"]["settings"]["update_interval"],
                         flow.DEFAULT_UPDATE_INTERVAL)

    async def test_fresh_login_expiry_discards_pending_entry(self):
        await self.start()
        self.load.side_effect = flow.ConfigEntryAuthFailed()
        self.assertEqual((await self.submit())["type"], "abort")
        self.assertIsNone(self.flow._pending_entry)

    async def test_network_error_allows_retry(self):
        await self.start()
        self.load.side_effect = OSError()
        self.assertEqual((await self.submit())["errors"]["base"], "cannot_connect")
        self.load.side_effect = None
        self.assertEqual(len((await self.submit())["data"]["accounts"]), 2)
