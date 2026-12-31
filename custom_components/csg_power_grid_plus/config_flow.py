# -*- coding: utf-8 -*-
# Modified 2026-12-31 for v2.0.0, based on CubicPill v1.2.0. GPL-3.0, see NOTICE.md.
"""Config flow for China Southern Power Grid Statistics integration."""
from __future__ import annotations

import time
from collections.abc import Mapping
from html import escape
from typing import Any

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_USERNAME
from homeassistant.core import callback
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from . import _SERVICE_ERRORS, _closing_client
from .const import (
    ABORT_ALL_ADDED,
    ABORT_NO_ACCOUNT,
    CONF_ACCOUNT_NUMBER,
    CONF_ACTION,
    CONF_AUTH_TOKEN,
    CONF_ELE_ACCOUNTS,
    CONF_GENERAL_ERROR,
    CONF_LOGIN_TYPE,
    CONF_REFRESH_QR_CODE,
    CONF_SETTINGS,
    CONF_SMS_CODE,
    CONF_UPDATE_INTERVAL,
    CONF_UPDATED_AT,
    DEFAULT_UPDATE_INTERVAL,
    DOMAIN,
    ERROR_CANNOT_CONNECT,
    ERROR_INVALID_AUTH,
    ERROR_QR_NOT_SCANNED,
    LOGIN_TYPE_TO_QR_APP_NAME,
    STEP_ADD_ACCOUNT,
    STEP_ALI_QR_LOGIN,
    STEP_CSG_QR_LOGIN,
    STEP_INIT,
    STEP_QR_LOGIN,
    STEP_SETTINGS,
    STEP_SMS_LOGIN,
    STEP_SMS_PWD_LOGIN,
    STEP_USER,
    STEP_VALIDATE_SMS_CODE,
    STEP_WX_QR_LOGIN,
)
from .csg_client import (
    LOGIN_TYPE_TO_QR_CODE_TYPE,
    CSGClient,
    CSGElectricityAccount,
    InvalidCredentials,
    LoginType,
    NotLoggedIn,
    QrCodeExpired,
)

FlowResult = config_entries.ConfigFlowResult
_LEGACY_DOMAIN = "china_southern_power_grid_stat"
_IMPORT_LEGACY = "import_legacy"
_ERROR_WRONG_ACCOUNT = "wrong_account"
_QR_SCHEMA = vol.Schema({vol.Required(CONF_REFRESH_QR_CODE, default=False): bool})
_PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD))


class CSGConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for China Southern Power Grid Statistics."""

    VERSION = 1
    _reauth_entry: config_entries.ConfigEntry | None = None

    def __init__(self) -> None:
        """Keep login credentials in the flow instance only."""
        super().__init__()
        self._login_data: dict[str, Any] = {}
        self._pending_entry: dict[str, Any] | None = None
        self._legacy_selection: tuple[str, frozenset[str], int] | None = None

    @staticmethod
    @callback
    def async_get_options_flow(
        config_entry: config_entries.ConfigEntry,
    ) -> config_entries.OptionsFlow:
        """Create the options flow."""
        return CSGOptionsFlowHandler()

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """
        Handle the initial step.
        Let user choose the login method.
        """
        self._login_data.clear()
        self._pending_entry = self._legacy_selection = None
        return self.async_show_menu(
            step_id=STEP_USER,
            menu_options=[
                STEP_SMS_LOGIN,
                STEP_SMS_PWD_LOGIN,
                STEP_CSG_QR_LOGIN,
                STEP_WX_QR_LOGIN,
                STEP_ALI_QR_LOGIN,
            ],
        )

    async def async_step_sms_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle SMS login step."""
        return await self._async_step_send_sms(
            STEP_SMS_LOGIN, LoginType.LOGIN_TYPE_SMS, user_input
        )

    async def async_step_sms_pwd_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle SMS and password login step."""
        return await self._async_step_send_sms(
            STEP_SMS_PWD_LOGIN, LoginType.LOGIN_TYPE_PWD_AND_SMS, user_input
        )

    def _is_expected_account(self, username: str) -> bool:
        """Check the existing account before accepting a replacement session."""
        entry = self._reauth_entry
        return entry is None or (
            entry.data.get(CONF_USERNAME) == username
            and entry.unique_id in (None, f"CSG-{username}")
        )

    async def _async_step_send_sms(
        self, step_id: str, login_type: LoginType, user_input: dict[str, Any] | None
    ) -> FlowResult:
        fields: dict[vol.Marker, Any] = {vol.Required(CONF_USERNAME): str}
        with_password = login_type == LoginType.LOGIN_TYPE_PWD_AND_SMS
        if with_password:
            fields[vol.Required(CONF_PASSWORD)] = _PASSWORD_SELECTOR
        errors = {}
        if user_input is not None:
            username = user_input[CONF_USERNAME]
            password = user_input.get(CONF_PASSWORD, "")
            if len(username) != 11 or not username.isascii() or not username.isdecimal():
                errors[CONF_USERNAME] = "invalid_phone"
            elif not self._is_expected_account(username):
                errors[CONF_USERNAME] = _ERROR_WRONG_ACCOUNT
            elif with_password and not 8 <= len(password) <= 16:
                errors[CONF_PASSWORD] = "invalid_password_length"
            else:
                if self._reauth_entry is None:
                    await self._async_require_new_account(username)
                try:
                    await self.hass.async_add_executor_job(self._send_sms, username)
                except _SERVICE_ERRORS:
                    errors[CONF_GENERAL_ERROR] = ERROR_CANNOT_CONNECT
                else:
                    self._login_data.update(
                        {CONF_USERNAME: username, CONF_LOGIN_TYPE: login_type}
                    )
                    if with_password:
                        self._login_data[CONF_PASSWORD] = password
                    return await self.async_step_validate_sms_code()

        return self.async_show_form(
            step_id=step_id, data_schema=vol.Schema(fields), errors=errors
        )

    @staticmethod
    def _send_sms(username: str) -> None:
        with _closing_client(CSGClient()) as client:
            client.api_send_login_sms(username)

    @staticmethod
    def _login_with_sms(
        username: str,
        password: str,
        sms_code: str,
        login_type: LoginType,
        verify_account: bool,
    ) -> tuple[str, str]:
        with _closing_client(CSGClient()) as client:
            if login_type == LoginType.LOGIN_TYPE_PWD_AND_SMS:
                auth_token = client.api_login_with_password_and_sms_code(
                    username, password, sms_code
                )
            else:
                auth_token = client.api_login_with_sms_code(username, sms_code)
            if verify_account:
                client.set_authentication_params(auth_token)
                username = client.api_get_user_info()["mobile"]
            return auth_token, username

    async def async_step_validate_sms_code(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle SMS code validation step, for both SMS and SMS+password login."""
        schema = vol.Schema(
            {
                vol.Required(CONF_SMS_CODE): vol.All(
                    str, vol.Length(min=6, max=6), msg="请输入6位短信验证码"
                ),
            }
        )
        errors = {}
        if user_input is not None:
            login_type = self._login_data[CONF_LOGIN_TYPE]
            try:
                auth_token, username = await self.hass.async_add_executor_job(
                    self._login_with_sms,
                    self._login_data[CONF_USERNAME],
                    self._login_data.get(CONF_PASSWORD, ""),
                    user_input[CONF_SMS_CODE],
                    login_type,
                    self._reauth_entry is not None,
                )
            except (InvalidCredentials, NotLoggedIn):
                errors[CONF_GENERAL_ERROR] = ERROR_INVALID_AUTH
            except _SERVICE_ERRORS:
                errors[CONF_GENERAL_ERROR] = ERROR_CANNOT_CONNECT
            else:
                return await self._async_finish_login(
                    auth_token, login_type, username
                )
        return self.async_show_form(
            step_id=STEP_VALIDATE_SMS_CODE,
            data_schema=schema,
            errors=errors,
        )

    async def async_step_csg_qr_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """CSG APP QR Login"""
        self._login_data[CONF_LOGIN_TYPE] = LoginType.LOGIN_TYPE_CSG_QR
        return await self.async_step_qr_login()

    async def async_step_wx_qr_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """WeChat QR Login"""
        self._login_data[CONF_LOGIN_TYPE] = LoginType.LOGIN_TYPE_WX_QR
        return await self.async_step_qr_login()

    async def async_step_ali_qr_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """AliPay QR Login"""
        self._login_data[CONF_LOGIN_TYPE] = LoginType.LOGIN_TYPE_ALI_QR
        return await self.async_step_qr_login()

    async def async_step_qr_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Handle QR code login step."""
        if (
            user_input is not None
            and not user_input[CONF_REFRESH_QR_CODE]
            and "login_id" in self._login_data
        ):
            return await self.async_step_validate_qr_login()

        self._login_data.pop("login_id", None)
        self._login_data.pop("image_link", None)
        login_type = self._login_data[CONF_LOGIN_TYPE]
        try:
            login_id, image_link = await self.hass.async_add_executor_job(
                self._create_qr_code, login_type
            )
        except _SERVICE_ERRORS:
            return self._show_qr_form(ERROR_CANNOT_CONNECT)
        self._login_data.update({"login_id": login_id, "image_link": image_link})
        return self._show_qr_form()

    @staticmethod
    def _create_qr_code(login_type: LoginType) -> tuple[str, str]:
        with _closing_client(CSGClient()) as client:
            login_id, image_link = client.api_create_login_qr_code(
                LOGIN_TYPE_TO_QR_CODE_TYPE[login_type]
            )
            if not isinstance(image_link, str) or not image_link:
                raise ValueError("Unexpected QR code response")
            return login_id, image_link

    @staticmethod
    def _get_qr_login(login_id: str) -> tuple[str, str] | None:
        with _closing_client(CSGClient()) as client:
            ok, auth_token = client.api_get_qr_login_status(login_id)
            if not ok:
                return None
            client.set_authentication_params(auth_token)
            return auth_token, client.api_get_user_info()["mobile"]

    def _show_qr_form(self, error: str | None = None) -> FlowResult:
        login_type = self._login_data[CONF_LOGIN_TYPE]
        description = ""
        if image_link := self._login_data.get("image_link"):
            description = (
                f"<p>使用{LOGIN_TYPE_TO_QR_APP_NAME[login_type]}扫码登录。登录完成后，点击下一步。</p>"
                f'<img src="{escape(image_link, quote=True)}" alt="QR code" style="width: 200px;"/>'
            )
        return self.async_show_form(
            step_id=STEP_QR_LOGIN,
            data_schema=_QR_SCHEMA,
            errors={CONF_GENERAL_ERROR: error} if error else {},
            description_placeholders={"description": description},
        )

    async def async_step_validate_qr_login(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Get QR scan status after user has scanned the code"""
        try:
            login = await self.hass.async_add_executor_job(
                self._get_qr_login, self._login_data["login_id"]
            )
        except QrCodeExpired:
            self._login_data.pop("login_id", None)
            self._login_data.pop("image_link", None)
            return self._show_qr_form("qr_expired")
        except (InvalidCredentials, NotLoggedIn):
            return self._show_qr_form(ERROR_INVALID_AUTH)
        except _SERVICE_ERRORS:
            return self._show_qr_form(ERROR_CANNOT_CONNECT)
        if login is None:
            return self._show_qr_form(ERROR_QR_NOT_SCANNED)
        auth_token, username = login
        return await self._async_finish_login(
            auth_token, self._login_data[CONF_LOGIN_TYPE], username
        )

    async def _async_require_new_account(self, username: str) -> None:
        """Reserve the existing account identifier format for a new entry."""
        await self.async_set_unique_id(f"CSG-{username}")
        self._abort_if_unique_id_configured()

    async def _async_finish_login(
        self, auth_token: str, login_type: LoginType, username: str
    ) -> FlowResult:
        """Create or refresh the entry that belongs to the authenticated account."""
        self._login_data.clear()
        if not auth_token or not isinstance(username, str) or not username:
            return self.async_abort(reason="identity_unavailable")
        if not self._is_expected_account(username):
            return self.async_abort(reason=_ERROR_WRONG_ACCOUNT)

        updated_at = str(int(time.time() * 1000))
        if self._reauth_entry is not None:
            entry = self.hass.config_entries.async_get_entry(self._reauth_entry.entry_id)
            if entry is not self._reauth_entry:
                return self.async_abort(reason="reauth_entry_missing")
            data = dict(entry.data)
            data.pop(CONF_PASSWORD, None)
            data.update(
                {
                    CONF_LOGIN_TYPE: login_type,
                    CONF_AUTH_TOKEN: auth_token,
                    CONF_UPDATED_AT: updated_at,
                }
            )
            return self.async_update_reload_and_abort(entry, data=data)

        await self._async_require_new_account(username)
        data = {
            CONF_USERNAME: username,
            CONF_LOGIN_TYPE: login_type,
            CONF_AUTH_TOKEN: auth_token,
            CONF_ELE_ACCOUNTS: {},
            CONF_SETTINGS: {
                CONF_UPDATE_INTERVAL: DEFAULT_UPDATE_INTERVAL,
            },
            CONF_UPDATED_AT: updated_at,
        }
        selection = self._legacy_for(username)
        if selection is not None:
            self._pending_entry = data
            self._legacy_selection = selection
            return await self.async_step_migrate()
        return self._create_plus_entry(data)

    def _legacy_for(self, username: str) -> tuple[str, frozenset[str], int] | None:
        """Read only billing references and interval from one disabled matching entry."""
        matches = [
            entry for entry in self.hass.config_entries.async_entries(_LEGACY_DOMAIN)
            if getattr(entry, "disabled_by", None) is not None
            and entry.data.get(CONF_USERNAME) == username
            and entry.unique_id in (None, f"CSG-{username}")
        ]
        if len(matches) != 1:
            return None
        entry = matches[0]
        accounts = entry.data.get(CONF_ELE_ACCOUNTS)
        if not isinstance(accounts, Mapping) or not accounts or any(
            not isinstance(key, str) or not key.strip() for key in accounts
        ):
            return None
        settings = entry.data.get(CONF_SETTINGS)
        seconds = settings.get(CONF_UPDATE_INTERVAL) if isinstance(settings, Mapping) else None
        if type(seconds) is not int or not 60 <= seconds <= 86400 * 365:
            seconds = DEFAULT_UPDATE_INTERVAL
        return entry.entry_id, frozenset(accounts), seconds

    def _create_plus_entry(self, data: dict[str, Any]) -> FlowResult:
        self._pending_entry = self._legacy_selection = None
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=f"CSG Plus · ••••{data[CONF_USERNAME][-4:]}",
            data=data,
        )

    async def async_step_migrate(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Require fresh authorization and active consent. Never write to the old entry."""
        data, selection = self._pending_entry, self._legacy_selection
        if data is None or selection is None:
            return self.async_abort(reason="identity_unavailable")
        errors = {}
        if user_input is not None:
            if user_input.get(_IMPORT_LEGACY) is not True:
                return self._create_plus_entry(data)
            username = data[CONF_USERNAME]
            if self._legacy_for(username) != selection:
                errors[CONF_GENERAL_ERROR] = "legacy_changed"
            else:
                try:
                    # Never trust old bindings or transfer old account objects.
                    linked = await self.hass.async_add_executor_job(
                        CSGOptionsFlowHandler._get_linked_accounts, data[CONF_AUTH_TOKEN]
                    )
                except (NotLoggedIn, InvalidCredentials, ConfigEntryAuthFailed):
                    self._pending_entry = self._legacy_selection = None
                    return self.async_abort(reason="identity_unavailable")
                except _SERVICE_ERRORS:
                    errors[CONF_GENERAL_ERROR] = ERROR_CANNOT_CONNECT
                else:
                    _, wanted, interval = selection
                    existing = {
                        number
                        for entry in self.hass.config_entries.async_entries(DOMAIN)
                        for number in entry.data.get(CONF_ELE_ACCOUNTS, {})
                    }
                    current = [item for item in linked if item.account_number in wanted]
                    if (
                        self._legacy_for(username) != selection
                        or not existing.isdisjoint(wanted)
                        or len(current) != len(wanted)
                        or {item.account_number for item in current} != wanted
                    ):
                        errors[CONF_GENERAL_ERROR] = "legacy_changed"
                    else:
                        data[CONF_ELE_ACCOUNTS] = {
                            item.account_number: item.dump() for item in current
                        }
                        data[CONF_SETTINGS] = {CONF_UPDATE_INTERVAL: interval}
                        return self._create_plus_entry(data)
        return self.async_show_form(
            step_id="migrate",
            data_schema=vol.Schema({vol.Required(_IMPORT_LEGACY, default=False): bool}),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict[str, Any]) -> FlowResult:
        """Perform reauth upon an API authentication error."""
        self._reauth_entry = self.hass.config_entries.async_get_entry(
            self.context["entry_id"]
        )
        if self._reauth_entry is None:
            return self.async_abort(reason="reauth_entry_missing")
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Dialog that informs the user that reauth is required."""
        if user_input is None:
            return self.async_show_form(
                step_id="reauth_confirm",
                data_schema=vol.Schema({}),
            )
        return await self.async_step_user()


class CSGOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for China Southern Power Grid Statistics."""

    def __init__(self) -> None:
        """Initialize options flow."""
        self.all_electricity_accounts: list[CSGElectricityAccount] = []

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Manage the options."""

        schema = vol.Schema(
            {
                vol.Required(CONF_ACTION, default=STEP_ADD_ACCOUNT): vol.In(
                    {
                        STEP_ADD_ACCOUNT: "添加已绑定的缴费号",
                        STEP_SETTINGS: "参数设置",
                    }
                ),
            }
        )
        if user_input:
            if user_input[CONF_ACTION] == STEP_ADD_ACCOUNT:
                return await self.async_step_add_account()
            if user_input[CONF_ACTION] == STEP_SETTINGS:
                return await self.async_step_settings()
        return self.async_show_form(step_id=STEP_INIT, data_schema=schema)

    async def async_step_add_account(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Select one of the electricity accounts from current account"""
        all_account_numbers = self._get_configured_account_numbers()
        if user_input:
            account_num_to_add = user_input[CONF_ACCOUNT_NUMBER]
            if account_num_to_add in all_account_numbers:
                return self.async_abort(reason="account_already_added")
            for account in self.all_electricity_accounts:
                if account.account_number == account_num_to_add:
                    # store the account config in main entry instead of creating new entries
                    new_data = self.config_entry.data.copy()
                    accounts = dict(new_data[CONF_ELE_ACCOUNTS])
                    accounts[account_num_to_add] = account.dump()
                    new_data[CONF_ELE_ACCOUNTS] = accounts
                    # this must be set or update won't be detected
                    new_data[CONF_UPDATED_AT] = str(int(time.time() * 1000))
                    self.hass.config_entries.async_update_entry(
                        self.config_entry,
                        data=new_data,
                    )
                    await self.hass.config_entries.async_reload(
                        self.config_entry.entry_id
                    )
                    return self.async_create_entry(
                        title="",
                        data={},
                    )
        # end of handling add account

        # start of getting all unbound accounts
        try:
            accounts = await self.hass.async_add_executor_job(
                self._get_linked_accounts, self.config_entry.data.get(CONF_AUTH_TOKEN)
            )
        except (InvalidCredentials, NotLoggedIn, ConfigEntryAuthFailed):
            self.config_entry.async_start_reauth(self.hass)
            return self.async_abort(reason="reauth_required")
        except _SERVICE_ERRORS:
            return self.async_abort(reason=ERROR_CANNOT_CONNECT)
        self.all_electricity_accounts = accounts
        if not accounts:
            return self.async_abort(reason=ABORT_NO_ACCOUNT)
        all_account_numbers = self._get_configured_account_numbers()
        selections = {}
        for account in accounts:
            if account.account_number not in all_account_numbers:
                # avoid adding one ele account twice
                selections[account.account_number] = (
                    f"{account.account_number} ({account.user_name} {account.address})"
                )
        if not selections:
            return self.async_abort(reason=ABORT_ALL_ADDED)

        schema = vol.Schema(
            {
                vol.Required(CONF_ACCOUNT_NUMBER): vol.In(selections),
            }
        )
        return self.async_show_form(
            step_id=STEP_ADD_ACCOUNT,
            data_schema=schema,
        )

    def _get_configured_account_numbers(self) -> set[str]:
        return {
            account_num
            for config_entry in self.hass.config_entries.async_entries(DOMAIN)
            for account_num in config_entry.data[CONF_ELE_ACCOUNTS]
        }

    @staticmethod
    def _get_linked_accounts(auth_token: str | None) -> list[CSGElectricityAccount]:
        if not auth_token:
            raise ConfigEntryAuthFailed("South China Power Grid login is required")
        with _closing_client(CSGClient.load({CONF_AUTH_TOKEN: auth_token})) as client:
            if not client.verify_login():
                raise ConfigEntryAuthFailed("South China Power Grid login has expired")
            client.initialize()
            return client.get_all_electricity_accounts()

    async def async_step_settings(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Settings of parameters"""
        update_interval = self.config_entry.data[CONF_SETTINGS][CONF_UPDATE_INTERVAL]
        schema = vol.Schema(
            {
                vol.Required(CONF_UPDATE_INTERVAL, default=update_interval): vol.All(
                    int, vol.Range(min=60), msg="刷新间隔不能低于60秒"
                ),
            }
        )
        if user_input is None:
            return self.async_show_form(step_id=STEP_SETTINGS, data_schema=schema)

        new_data = self.config_entry.data.copy()
        new_data[CONF_SETTINGS] = {
            **new_data[CONF_SETTINGS],
            CONF_UPDATE_INTERVAL: user_input[CONF_UPDATE_INTERVAL],
        }
        new_data[CONF_UPDATED_AT] = str(int(time.time() * 1000))
        self.hass.config_entries.async_update_entry(
            self.config_entry,
            data=new_data,
        )
        return self.async_create_entry(
            title="",
            data={},
        )
