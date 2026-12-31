# Added 2026-12-31 for v2.0.0. GPL-3.0, see NOTICE.md.
"""Build independent, period-bound readings from official data only."""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta

from . import const as c

KEYS = frozenset(v for k, v in vars(c).items() if k.startswith("SUFFIX_"))
LADDER = (c.SUFFIX_CURRENT_LADDER, c.SUFFIX_CURRENT_LADDER_REMAINING_KWH,
          c.SUFFIX_CURRENT_LADDER_TARIFF)


def number(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        return float(value) if math.isfinite(float(value)) else None
    except (ValueError, TypeError, OverflowError):
        return None


def calendar_key(value, monthly=False):
    text = str(value).strip().replace("/", "-")
    for pattern in (("%Y-%m", "%Y%m") if monthly else ("%Y-%m-%d", "%Y%m%d")):
        try:
            parsed = datetime.strptime(text, pattern).date()
            return parsed.isoformat()[:7 if monthly else 10]
        except ValueError:
            continue
    return None


def periods(today: date):
    last = today.replace(day=1) - timedelta(days=1)
    return {
        "current": today.isoformat()[:7], "previous": last.isoformat()[:7],
        "year": str(today.year), "prior_year": str(today.year-1),
        "yesterday": (today-timedelta(days=1)).isoformat(),
    }


def scope(key, today):
    p = periods(today)
    if key in (c.SUFFIX_THIS_MONTH_COST, c.SUFFIX_THIS_MONTH_KWH, *LADDER):
        return p["current"]
    if key in (c.SUFFIX_LAST_MONTH_COST, c.SUFFIX_LAST_MONTH_KWH):
        return p["previous"]
    if key in (c.SUFFIX_THIS_YEAR_COST, c.SUFFIX_THIS_YEAR_KWH):
        return p["year"]
    if key in (c.SUFFIX_LAST_YEAR_COST, c.SUFFIX_LAST_YEAR_KWH):
        return p["prior_year"]
    if key == c.SUFFIX_YESTERDAY_KWH:
        return p["yesterday"]
    return "meter"


def valid_time(value):
    try:
        return isinstance(value, str) and datetime.fromisoformat(value).tzinfo is not None
    except ValueError:
        return False


def applicable(values, today):
    if not isinstance(values, dict):
        return {}
    return {key: row for key, row in values.items()
            if key in KEYS and isinstance(row, dict)
            and row.get("period") == scope(key, today)
            and number(row.get("value")) is not None
            and valid_time(row.get("time"))
            and isinstance(row.get("attrs"), dict)
            and isinstance(row.get("source"), str)}


def merge_rows(rows, period, monthly=False):
    """A missing date in one response must not shift the cost to another day."""
    key = "month" if monthly else "date"
    result = {}
    for batch in rows:
        if not isinstance(batch, (list, tuple)):
            continue
        for row in batch:
            if not isinstance(row, dict):
                continue
            when = calendar_key(row.get(key), monthly)
            if when is None or not when.startswith(period + "-"):
                continue
            for field in ("charge", "kwh"):
                value = number(row.get(field))
                if value is not None:
                    result.setdefault(when, {key: when}).setdefault(field, value)
    return [result[k] for k in sorted(result)]


def parts(value, size):
    if isinstance(value, (list, tuple)) and len(value) == size:
        return value
    return (None,) * size


def build(today, stamp, answers, prior):
    """Return period-valid values and the set confirmed during this query."""
    p = periods(today)
    values = applicable(prior, today)
    updated = set()

    def put(key, value, source, attrs=None):
        val = number(value)
        if val is None:
            return
        if key == c.SUFFIX_CURRENT_LADDER:
            if not val.is_integer():
                return
            val = int(val)
        values[key] = {"value": val, "time": stamp, "source": source,
                       "attrs": attrs or {}, "period": scope(key, today)}
        updated.add(key)

    bal, debt = parts(answers.get("balance"), 2)
    put(c.SUFFIX_BAL, bal, "账户余额")
    put(c.SUFFIX_ARR, debt, "账户欠费")
    put(c.SUFFIX_YESTERDAY_KWH, answers.get("yesterday"), "昨日用电")
    bills = {}
    for group, usage_key, cost_key, attr in (
        ("year", c.SUFFIX_THIS_YEAR_KWH, c.SUFFIX_THIS_YEAR_COST, c.ATTR_KEY_THIS_YEAR_BY_MONTH),
        ("prior_year", c.SUFFIX_LAST_YEAR_KWH, c.SUFFIX_LAST_YEAR_COST, c.ATTR_KEY_LAST_YEAR_BY_MONTH),
    ):
        cost, usage, months = parts(answers.get(group), 3)
        details = merge_rows([months], p[group], monthly=True)
        put(usage_key, usage, "年度账单", {attr: details})
        put(cost_key, cost, "年度账单")
        for month in details:
            bills[month["month"]] = month

    daily = []
    for group, usage_key, cost_key, attr in (
        ("current", c.SUFFIX_THIS_MONTH_KWH, c.SUFFIX_THIS_MONTH_COST, c.ATTR_KEY_THIS_MONTH_BY_DAY),
        ("previous", c.SUFFIX_LAST_MONTH_KWH, c.SUFFIX_LAST_MONTH_COST, c.ATTR_KEY_LAST_MONTH_BY_DAY),
    ):
        month = p[group]
        if (group == "previous" and usage_key in values and cost_key in values
                and "previous_usage" not in answers and "previous_cost" not in answers):
            # The scheduler skipped this closed period or both requests failed.
            # Its annual total must not replace the day series with an empty list.
            continue
        use, use_rows = parts(answers.get(group+"_usage"), 2)
        cost, alt_use, ladder, fee_rows = parts(answers.get(group+"_cost"), 4)
        days = merge_rows([use_rows, fee_rows], month)
        daily.extend([r for r in days if r["date"] <= today.isoformat()])
        old_days = values.get(usage_key, {}).get("attrs", {}).get(attr, [])
        # Missing historical dates may be filled only within the same billing month.
        if group == "previous" and old_days:
            days = merge_rows([days, old_days], month)
        detail = {attr: days}
        total = number(use)
        put(usage_key, total if total is not None else alt_use,
            "用电日历" if total is not None else "电费日历", detail)
        if number(cost) is not None:
            put(cost_key, cost, "电费日历", detail)
        elif group == "previous" and month in bills:
            # Only a closed billing month with an exact match is safe.
            put(cost_key, bills[month].get("charge"), "年度账单月明细", detail)
            if usage_key not in updated:
                put(usage_key, bills[month].get("kwh"), "年度账单月明细", detail)

        if group == "current" and isinstance(ladder, dict):
            start = ladder.get("start_date")
            attrs = {c.ATTR_KEY_CURRENT_LADDER_START_DATE: start.isoformat()} if isinstance(start, datetime) else {}
            for key, field in zip(LADDER, ("ladder", "remaining_kwh", "tariff")):
                put(key, ladder.get(field), "电费日历", attrs if field == "ladder" else {})

    latest = c.SUFFIX_LATEST_DAY_KWH
    latest_cost = c.SUFFIX_LATEST_DAY_COST
    last_date = c.ATTR_KEY_LATEST_DAY_DATE
    old_date = values.get(latest, {}).get("attrs", {}).get(last_date, "")
    candidates = [r for r in daily if "kwh" in r and r["date"] >= (old_date or "")]
    if candidates:
        row = max(candidates, key=lambda r: r["date"])
        newer = {last_date: row["date"]}
        put(latest, row["kwh"], "用电明细", newer)
        if values.get(latest_cost, {}).get("attrs", {}).get(last_date) != row["date"]:
            values.pop(latest_cost, None)
        put(latest_cost, row.get("charge"), "电费日历", newer)
        if c.SUFFIX_YESTERDAY_KWH not in updated and row["date"] == p["yesterday"]:
            put(c.SUFFIX_YESTERDAY_KWH, row["kwh"], "用电日历")
    return values, updated
