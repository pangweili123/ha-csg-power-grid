# Modified 2026-12-31 for v2.0.0, based on CubicPill v1.2.0. GPL-3.0, see NOTICE.md.
"""Sensors for the China Southern Power Grid Statistics integration."""

from __future__ import annotations

import asyncio
import datetime
import logging
import time
import requests
from zoneinfo import ZoneInfo
from homeassistant.const import EntityCategory
from .cache_data import meter_store
from . import readings
from datetime import timedelta
from typing import Any


from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfEnergy
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import (
    CoordinatorEntity,
    DataUpdateCoordinator,
)

from . import CONF_UPDATED_AT
from .const import (
    CONF_AUTH_TOKEN,
    CONF_ELE_ACCOUNTS,
    CONF_SETTINGS,
    CONF_UPDATE_INTERVAL,
    DOMAIN,
    SUFFIX_ARR,
    SUFFIX_BAL,
    SUFFIX_CURRENT_LADDER,
    SUFFIX_CURRENT_LADDER_REMAINING_KWH,
    SUFFIX_CURRENT_LADDER_TARIFF,
    SUFFIX_LAST_MONTH_COST,
    SUFFIX_LAST_MONTH_KWH,
    SUFFIX_LAST_YEAR_COST,
    SUFFIX_LAST_YEAR_KWH,
    SUFFIX_LATEST_DAY_COST,
    SUFFIX_LATEST_DAY_KWH,
    SUFFIX_THIS_MONTH_COST,
    SUFFIX_THIS_MONTH_KWH,
    SUFFIX_THIS_YEAR_COST,
    SUFFIX_THIS_YEAR_KWH,
    SUFFIX_YESTERDAY_KWH,
)
from .csg_client import (
    JSON_KEY_METERING_POINT_NUMBER,
    CSGAPIError,
    CSGHTTPError,
    InvalidCredentials,
    CSGClient,
    CSGElectricityAccount,
    NotLoggedIn,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
):
    """Setup sensors from a config entry created in the integrations UI."""
    if not config_entry.data[CONF_ELE_ACCOUNTS]:
        _LOGGER.info("No ele accounts in config, exit entry setup")
        return
    coordinator = CSGCoordinator(hass, config_entry.entry_id)

    hass.data[DOMAIN][config_entry.entry_id]["coordinator"] = coordinator
    await coordinator.restore()
    all_sensors = []
    for ele_account_number, _ in config_entry.data[CONF_ELE_ACCOUNTS].items():
        sensors = [
            # balance
            CSGCostSensor(coordinator, ele_account_number, SUFFIX_BAL),
            # arrears
            CSGCostSensor(coordinator, ele_account_number, SUFFIX_ARR),
            # yesterday kwh
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_YESTERDAY_KWH,
            ),
            # latest day usage that is available, with extra attributes about the date
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_LATEST_DAY_KWH,
            ),
            # latest day cost that is available, with extra attributes about the date
            CSGCostSensor(
                coordinator,
                ele_account_number,
                SUFFIX_LATEST_DAY_COST,
            ),
            # this year's total energy, with extra attributes about monthly usage
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_THIS_YEAR_KWH,
            ),
            # this year's total cost
            CSGCostSensor(
                coordinator,
                ele_account_number,
                SUFFIX_THIS_YEAR_COST,
            ),
            # this month's total energy, with extra attributes about daily usage
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_THIS_MONTH_KWH,
            ),
            # this month's total cost, with extra attributes about daily usage
            CSGCostSensor(
                coordinator,
                ele_account_number,
                SUFFIX_THIS_MONTH_COST,
            ),
            # current ladder, with extra attributes about start date
            CSGLadderStageSensor(
                coordinator,
                ele_account_number,
                SUFFIX_CURRENT_LADDER,
            ),
            # current ladder remaining kwh
            CSGEnergySensor(
                coordinator, ele_account_number, SUFFIX_CURRENT_LADDER_REMAINING_KWH
            ),
            # current ladder tariff
            CSGCostSensor(
                coordinator, ele_account_number, SUFFIX_CURRENT_LADDER_TARIFF
            ),
            # last year's total energy, with extra attributes about monthly usage
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_LAST_YEAR_KWH,
            ),
            # last year's total cost
            CSGCostSensor(
                coordinator,
                ele_account_number,
                SUFFIX_LAST_YEAR_COST,
            ),
            # last month's total energy, with extra attributes about daily usage
            CSGEnergySensor(
                coordinator,
                ele_account_number,
                SUFFIX_LAST_MONTH_KWH,
            ),
            # last month's total cost, with extra attributes about daily usage
            CSGCostSensor(
                coordinator,
                ele_account_number,
                SUFFIX_LAST_MONTH_COST,
            ),
        ]

        all_sensors.extend(sensors)
        all_sensors.extend(
            DiagnosticSensor(coordinator, ele_account_number, key) for key in DIAGNOSTICS
        )

    async_add_entities(all_sensors)
    config_entry.async_create_task(
        hass, coordinator.async_refresh(), "csg_initial_read"
    )


class CSGBaseSensor(
    CoordinatorEntity,
    SensorEntity,
):
    """Base CSG sensor"""

    def __init__(
        self,
        coordinator: DataUpdateCoordinator,
        account_number: str,
        entity_suffix: str,
    ) -> None:
        SensorEntity.__init__(self)
        CoordinatorEntity.__init__(self, coordinator)
        self._coordinator = coordinator
        self._account_number = account_number

        self._entity_suffix = entity_suffix

    @property
    def unique_id(self) -> str | None:
        return f"{DOMAIN}.{self._account_number}.{self._entity_suffix}"

    @property
    def name(self) -> str | None:
        return f"{self._account_number}-{self._entity_suffix}"

    @property
    def should_poll(self) -> bool:
        return False

    @property
    def device_info(self) -> DeviceInfo:
        """Return the device info."""
        return DeviceInfo(
            identifiers={(DOMAIN, self._account_number)},
            name=f"CSG Plus · ••••{str(self._account_number)[-4:]}",
            manufacturer="CSG",
            model="CSG Virtual Electricity Meter",
        )

    @property
    def available(self):
        # Keep old readings visible with explicit freshness, even during reauth.
        return True

    @property
    def native_value(self):
        return self._coordinator.snapshot(self._account_number, self._entity_suffix).get("value")

    @property
    def extra_state_attributes(self):
        record = self._coordinator.snapshot(self._account_number, self._entity_suffix)
        if not record:
            return {"cached": False, "source": "暂无有效数据"}
        return {
            **record["attrs"],
            "cached": self._entity_suffix not in self._coordinator.fresh.get(self._account_number, ()),
            "last_success": record["time"],
            "source": record["source"],
            "period": record["period"],
        }


class CSGEnergySensor(CSGBaseSensor):
    """Representation of a CSG Energy Sensor."""

    _attr_native_unit_of_measurement = UnitOfEnergy.KILO_WATT_HOUR
    _attr_device_class = SensorDeviceClass.ENERGY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_icon = "mdi:lightning-bolt"


class CSGCostSensor(CSGBaseSensor):
    """Representation of a CSG Cost Sensor."""

    _attr_native_unit_of_measurement = "CNY"
    _attr_device_class = SensorDeviceClass.MONETARY
    _attr_state_class = SensorStateClass.TOTAL
    _attr_icon = "mdi:currency-cny"


class CSGLadderStageSensor(CSGBaseSensor):
    """Representation of a CSG Ladder Stage Sensor."""

    _attr_icon = "mdi:stairs"



DIAGNOSTICS = {
    "data_status": "南网数据状态",
    "last_success": "最近成功查询",
    "last_attempt": "最近尝试查询",
    "last_error": "南网异常原因",
    "next_retry": "下次重试",
}
CN = ZoneInfo("Asia/Shanghai")
BACKOFF = (60, 300, 900, 1800, 3600)
LABEL = {
    "balance": "余额", "yesterday": "昨日用电", "year": "年度账单",
    "prior_year": "上年账单", "current_usage": "本月用电",
    "current_cost": "本月电费日历", "previous_usage": "上月用电",
    "previous_cost": "上月电费日历", "meter": "计量点",
    "session": "连接", "storage": "本地缓存", "account": "电户",
}


class DiagnosticSensor(CSGBaseSensor):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator, number, key):
        super().__init__(coordinator, number, key)
        if key in ("last_success", "last_attempt", "next_retry"):
            self._attr_device_class = SensorDeviceClass.TIMESTAMP

    @property
    def name(self):
        return f"{self._account_number}-{DIAGNOSTICS[self._entity_suffix]}"

    @property
    def native_value(self):
        return self._coordinator.health.get(self._account_number, {}).get(self._entity_suffix)

    @property
    def extra_state_attributes(self):
        if self._entity_suffix != "data_status":
            return {}
        return self._coordinator.health.get(self._account_number, {}).get("details", {})


def failure_reason(err):
    if isinstance(err, CSGHTTPError):
        return f"HTTP {err.status_code}"
    if isinstance(err, CSGAPIError):
        return "南网服务异常 (02)" if str(err.sta) == "02" else "南网接口异常"
    if isinstance(err, (asyncio.TimeoutError, requests.Timeout)):
        return "请求超时"
    if isinstance(err, requests.ConnectionError) and (
        "NameResolutionError" in str(err) or "Failed to resolve" in str(err)
    ):
        return "DNS 解析失败"
    if isinstance(err, (requests.RequestException, OSError)):
        return "网络连接失败"
    return "返回数据异常"


def is_transient(err):
    return (isinstance(err, (requests.ConnectionError, requests.Timeout, TimeoutError))
            and not isinstance(err, requests.exceptions.SSLError)) or (
        isinstance(err, CSGHTTPError) and err.status_code in (502, 503, 504)
    )


def next_interval(now, normal, failures, limited=False):
    """Retry connectivity failures quickly, but never hammer a throttled service."""
    delay = normal
    if failures:
        delay = min(normal, BACKOFF[min(failures, len(BACKOFF))-1])
    midnight = datetime.datetime.combine(now.date()+timedelta(days=1), datetime.time(0, 0, 20), CN)
    delay = min(delay, max(30, int((midnight-now).total_seconds())))
    if limited:
        delay = max(3600, delay)
    return delay


class CSGCoordinator(DataUpdateCoordinator):
    """Use one polling loop per HA entry, with independent results per meter."""

    def __init__(self, hass: HomeAssistant, config_entry_id: str) -> None:
        entry = hass.config_entries.async_get_entry(config_entry_id)
        super().__init__(
            hass, _LOGGER, name="南方电网", config_entry=entry,
            update_interval=timedelta(seconds=entry.data[CONF_SETTINGS][CONF_UPDATE_INTERVAL])
        )
        self._entry = entry
        self._stores = {n: meter_store(hass, entry, n) for n in entry.data[CONF_ELE_ACCOUNTS]}
        self.values = {n: {} for n in self._stores}
        self.fresh = {n: set() for n in self._stores}
        self.health = {n: {"data_status": "等待查询"} for n in self._stores}
        self._failures = 0
        self._poll_lock = asyncio.Lock()
        self._direct_refresh = asyncio.Lock()
        self._client = None
        self._expired = False
        self._loaded = set()

    async def restore(self):
        today = datetime.datetime.now(CN).date()
        for n, store in self._stores.items():
            try:
                data = await store.async_load() or {}
                self.values[n] = readings.applicable(data.get("values"), today)
                if self.values[n]:
                    self.health[n]["data_status"] = "缓存待核对"
                    if readings.valid_time(data.get("last_success")):
                        self.health[n]["last_success"] = datetime.datetime.fromisoformat(data["last_success"])
            except Exception:
                _LOGGER.warning("南网历史读数暂时无法加载，继续查询实时数据")

    def snapshot(self, n, key):
        return self.values.get(n, {}).get(key, {})

    async def _call(self, fn, *args):
        """Read-only calls only. Invalid credentials and provider errors never loop."""
        for attempt in range(2):
            try:
                async with asyncio.timeout(24):
                    return await self.hass.async_add_executor_job(fn, *args)
            except (NotLoggedIn, InvalidCredentials):
                raise
            except Exception as exc:
                if attempt or not is_transient(exc) or type(exc) is TimeoutError:
                    raise
                await asyncio.sleep(2)

    async def _read(self, client, group, fn, args, answers, errors):
        try:
            answers[group] = await self._call(getattr(client, fn), *args)
        except (NotLoggedIn, InvalidCredentials):
            self._expired = True
            errors[group] = "登录失效"
        except Exception as err:
            errors[group] = failure_reason(err)

    async def _query_meter(self, n, account, today, errors):
        previous = today.replace(day=1)-timedelta(days=1)
        this_ym = (today.year, today.month)
        last_ym = (previous.year, previous.month)
        jobs = [
            ("balance", "get_balance_and_arrears", (account,)),
            ("current_usage", "get_month_daily_usage_detail", (account, this_ym)),
            ("year", "get_year_month_stats", (account, today.year)),
            ("yesterday", "get_yesterday_kwh", (account,)),
            ("current_cost", "get_month_daily_cost_detail", (account, this_ym)),
        ]
        prior = readings.applicable(self.values[n], today)
        def due(key):
            record = prior.get(key)
            return not record or datetime.datetime.fromisoformat(record["time"]).astimezone(CN).date() < today
        # A completed billing period only needs a daily check. Never mix two meters.
        if due(SUFFIX_LAST_YEAR_COST) or due(SUFFIX_LAST_YEAR_KWH):
            jobs.append(("prior_year", "get_year_month_stats", (account, today.year-1)))
        history = prior.get(SUFFIX_LAST_MONTH_KWH, {}).get("attrs", {}).get("last_month_by_day")
        if (due(SUFFIX_LAST_MONTH_KWH) or due(SUFFIX_LAST_MONTH_COST)
                or (not history and n not in self._loaded)):
            jobs.extend([
                ("previous_usage", "get_month_daily_usage_detail", (account, last_ym)),
                ("previous_cost", "get_month_daily_cost_detail", (account, last_ym)),
            ])
        todo = iter(jobs)
        answers = {}

        async def worker():
            reader = self._client.reader() if hasattr(self._client, "reader") else self._client
            try:
                for group, fn, args in todo:
                    if self._expired or "HTTP 429" in errors.values():
                        break
                    await self._read(reader, group, fn, args, answers, errors)
            finally:
                if reader is not self._client:
                    await self.hass.async_add_executor_job(reader.close)

        await asyncio.gather(worker(), worker(), worker())
        if answers:
            self._loaded.add(n)
        return answers

    async def _read_all(self, today, issues):
        data = self._entry.data
        self._client = CSGClient.load({CONF_AUTH_TOKEN: data[CONF_AUTH_TOKEN]})
        if not await self._call(self._client.verify_login):
            raise ConfigEntryAuthFailed("南网登录已过期，请在设备与服务中重新认证")
        await self._call(self._client.initialize)
        discovered = {}
        result = {}
        for n, meter in data[CONF_ELE_ACCOUNTS].items():
            if n not in self._stores or self._expired:
                continue
            try:
                account = CSGElectricityAccount.load(meter)
                if str(account.account_number) != str(n):
                    raise ValueError("Unexpected meter binding")
                if not account.metering_point_number:
                    points = {}
                    await self._read(self._client, "meter", "api_get_metering_point",
                                     (account.area_code, account.ele_customer_id), points, issues[n])
                    for point in points.get("meter") or ():
                        if (isinstance(point, dict) and str(point.get("eleCustNumber")) == str(n)
                                and point.get(JSON_KEY_METERING_POINT_NUMBER)):
                            account.metering_point_number = point[JSON_KEY_METERING_POINT_NUMBER]
                            discovered[n] = account.dump()
                            break
                result[n] = await self._query_meter(n, account, today, issues[n])
            except Exception as err:
                issues[n]["account"] = failure_reason(err)
        if discovered and data is self._entry.data:
            changed = dict(data)
            changed[CONF_ELE_ACCOUNTS] = {**data[CONF_ELE_ACCOUNTS], **discovered}
            changed[CONF_UPDATED_AT] = str(int(time.time() * 1000))
            self.hass.config_entries.async_update_entry(self._entry, data=changed)
        return result

    async def async_refresh(self):
        """HA serializes explicit refreshes. Coalesce repeated calls before its queue."""
        if self._expired:
            return
        if self._direct_refresh.locked():
            async with self._direct_refresh:
                return
        async with self._direct_refresh:
            if self._poll_lock.locked():
                async with self._poll_lock:
                    return
            await super().async_refresh()

    async def async_request_refresh(self):
        """Ignore duplicate entity updates during an in-flight poll or reauth."""
        if not self._expired and not self._poll_lock.locked():
            await super().async_request_refresh()

    async def _async_update_data(self):
        async with self._poll_lock:
            if self._expired:
                raise ConfigEntryAuthFailed("南网登录已失效，请打开设备与服务重新认证")
            return await self._poll()

    async def _poll(self):
        now = datetime.datetime.now(CN)
        today = now.date()
        issues = {n: {} for n in self._stores}
        answers = {}
        try:
            answers = await self._read_all(today, issues)
        except (NotLoggedIn, InvalidCredentials, ConfigEntryAuthFailed):
            self._expired = True
        except Exception as exc:
            for faults in issues.values():
                faults["session"] = failure_reason(exc)
        finally:
            if self._client is not None:
                await self.hass.async_add_executor_job(self._client.close)
                self._client = None

        finished = datetime.datetime.now(CN)
        stamp = finished.isoformat(timespec="seconds")
        for n, store in self._stores.items():
            faults = issues[n]
            if self._expired:
                faults["session"] = "登录失效，请重新认证"
            try:
                values, fresh = readings.build(today, stamp, answers.get(n, {}), self.values[n])
            except (TypeError, ValueError, KeyError, AttributeError, OverflowError):
                values, fresh = readings.applicable(self.values[n], today), set()
                faults["account"] = "数据格式异常"
            if today != finished.date():
                values = readings.applicable(values, finished.date())
                fresh.intersection_update(values)
                faults["account"] = "跨日，等待重查"
            self.values[n] = values
            self.fresh[n] = fresh
            if SUFFIX_BAL not in fresh and not faults:
                faults["balance"] = "未返回有效余额"
            if fresh.intersection((SUFFIX_BAL, SUFFIX_THIS_YEAR_KWH, SUFFIX_THIS_MONTH_KWH,
                                   SUFFIX_YESTERDAY_KWH, SUFFIX_LATEST_DAY_KWH)):
                self.health[n]["last_success"] = finished
            if fresh:
                last = self.health[n].get("last_success")
                try:
                    await store.async_save({"values": values,
                                            "last_success": last.isoformat() if last else None})
                except Exception:
                    faults["storage"] = "保存失败"

        limited = any("HTTP 429" in v.values() for v in issues.values())
        retry = not self._expired and any(
            SUFFIX_BAL not in self.fresh[n] or not self.fresh[n] or
            ("网络连接失败" in problems.values() or "DNS 解析失败" in problems.values()
             or "请求超时" in problems.values() or "跨日，等待重查" in problems.values())
            for n, problems in issues.items()
        )
        self._failures = min(len(BACKOFF), self._failures+1) if retry else 0
        interval = next_interval(finished, self._entry.data[CONF_SETTINGS][CONF_UPDATE_INTERVAL],
                                 self._failures, limited)
        self.update_interval = timedelta(seconds=interval)
        for n, faults in issues.items():
            values = self.values[n]
            fresh = self.fresh[n]
            missing = sorted(readings.KEYS - values.keys())
            cached = sorted(values.keys() - fresh)
            if self._expired:
                status = "需要重新登录"
            elif not fresh:
                status = "查询失败，保留缓存" if values else "查询失败"
            elif faults:
                status = "部分接口异常"
            elif missing:
                status = "部分数据未发布"
            else:
                status = "正常"
            reason = "，".join(f"{LABEL[k]}：{v}" for k, v in faults.items())[:230] or "无"
            self.health[n].update({
                "data_status": status, "last_attempt": now,
                "next_retry": finished + self.update_interval if (retry or limited or faults) and not self._expired else None,
                "last_error": reason,
                "details": {"missing": missing, "cached_fields": cached, "retry_level": self._failures,
                            "update_interval_seconds": interval, "version": "2.1.0"},
            })
        if self._expired:
            raise ConfigEntryAuthFailed("南网登录已失效，请打开设备与服务重新认证")
        return self.values
