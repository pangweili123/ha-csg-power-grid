# Using CSG Power Grid Plus

This guide covers v2.1.0 of `pangweili123/ha-csg-power-grid`, under the `csg_power_grid_plus` domain. For initial setup, migration, or adding a billing account, see the [installation guide](install.en.md). [Project home](../README.en.md)

## Find your devices and entities

After signing in to China Southern Power Grid, go to **Settings → Devices & services → Integrations**. Open the configuration options for **CSG Power Grid Plus** and choose **Add a linked billing account** (`添加已绑定的缴费号`). Each added billing account creates one device with 16 reading sensors and 5 diagnostic sensors. Devices and entities appear after you add or import a billing account.

Open a device from the integration page to see its entities. Go to **Developer tools → States** and look up an entity to find its `entity_id`, state, and attributes. Each billing account has its own sensors and cache. Choose entities from the same device when building a dashboard card for that account.

The suffixes in the tables below belong to the integration's internal `unique_id`. Home Assistant assigns a separate `entity_id` that you can rename in the entity settings. Use the actual `entity_id` from your Plus installation in dashboards and automations. After migrating, match the new entities to their billing accounts and update your references manually. Legacy history and snapshots stay with the old setup.

## 16 reading sensors

Energy is measured in kWh. Charges, balance, and arrears are measured in CNY (Chinese yuan). Usage and charges come from statistics and bills published by China Southern Power Grid. Daily data becomes available when the provider publishes it.

| `unique_id` suffix | Reading | Specific attributes |
| --- | --- | --- |
| `balance` | Account balance | — |
| `arrears` | Outstanding amount owed | — |
| `yesterday_kwh` | Usage for yesterday in China Standard Time | — |
| `latest_day_kwh` | Usage for the latest date with a reading | `latest_day_date` is the usage date |
| `latest_day_cost` | Charge for the same date as the latest daily usage | `latest_day_date` is the charge date |
| `this_month_total_usage` | Total usage so far this month | `this_month_by_day` contains this month's daily details |
| `this_month_total_cost` | Total charges so far this month | `this_month_by_day` contains this month's daily details |
| `last_month_total_usage` | Total usage for the previous month | `last_month_by_day` contains last month's daily details |
| `last_month_total_cost` | Total charges for the previous month | `last_month_by_day` contains last month's daily details |
| `this_year_total_usage` | Total billed usage so far this year | `this_year_by_month` contains this year's monthly details |
| `this_year_total_cost` | Total billed charges so far this year | — |
| `last_year_total_usage` | Total billed usage for the previous year | `last_year_by_month` contains last year's monthly details |
| `last_year_total_cost` | Total billed charges for the previous year | — |
| `current_ladder` | Number of the current pricing tier | `current_ladder_start_date` records the tier's start date and time when supplied by the provider |
| `current_ladder_remaining_kwh` | Usage remaining in the current tier, in kWh | — |
| `current_ladder_tariff` | Price per kWh in the current tier, interpreted as CNY/kWh. The entity displays CNY as its unit. | — |

### Dates and breakdowns

- `latest_day_date` uses `YYYY-MM-DD`. The latest daily reading may be earlier than yesterday. When the latest usage date moves forward, any charge for the older date is cleared until the provider returns a charge for the new date. Yesterday's usage normally comes from its own endpoint. The latest daily detail can fill in when its date is exactly yesterday.
- Each row in `this_month_by_day` and `last_month_by_day` has a `date` in `YYYY-MM-DD` format. Where provided, `kwh` is daily usage and `charge` is the daily cost. The integration matches the two fields by date. A row can lack either field, and the list can be empty.
- Each row in `this_year_by_month` and `last_year_by_month` has a `month` in `YYYY-MM` format, plus `kwh` and `charge` where provided. Some months may be absent, or the list may be empty.
- When the cost calendar has no total charge for last month, the integration can use the annual bill's entry for that exact month. It can also fill in a missing usage total from the same annual bill row. The monthly totals can be populated while the daily breakdown is still empty.

### Attributes on a valid reading

| Attribute | Meaning |
| --- | --- |
| `cached` | `false` means the reading was confirmed in the latest query. `true` means the entity is showing a previously confirmed value, including a reading restored on startup or from a historical period that was skipped this time. Before the entity receives its first valid value this flag is also `false`, so check the state and `source` as well. |
| `last_success` | When this field last received a valid value, including the time zone. This is the query time. Use `period` or `latest_day_date` for the date the reading covers. |
| `source` | Provider data source. Labels include `账户余额` (balance), `账户欠费` (arrears), `昨日用电` (yesterday's usage), `用电日历` (usage calendar), `用电明细` (usage detail), `电费日历` (charge calendar), `年度账单` (annual bill), and `年度账单月明细` (monthly detail from the annual bill). `暂无有效数据` means no valid reading yet. |
| `period` | Cache scope. Monthly totals and current tier values use `YYYY-MM`. Annual totals use `YYYY`. Yesterday's usage uses `YYYY-MM-DD`. Balance, arrears, and latest daily readings use `meter`. For the date of the latest daily readings, see `latest_day_date`. |

### Missing readings and date changes

If a query leaves some fields empty, the integration keeps applicable older values for the same billing account and billing period and marks them `cached: true`. A sensor without a valid value normally shows `unknown`. A zero appears when the provider supplies zero. The integration checks billing periods when it restores the cache and during polling. When the day, month, or year changes, yesterday, monthly, annual, and tier sensors use only readings that belong to their current period.

For example, balance can update while the latest day's electricity charge is still waiting to be published. Monthly usage can be present while the monthly cost and tier details are missing. Check the affected entity's `source`, `cached`, and `last_success`, then check the device diagnostics.

## 5 diagnostic sensors

Look for these entities in the device's diagnostics section. Home Assistant displays timestamp entities using the frontend's time zone settings. The provider's billing periods follow China Standard Time.

| `unique_id` suffix | Display label | Reading |
| --- | --- | --- |
| `data_status` | `南网数据状态` (CSG data status) | Summary of the latest result for this billing account. See the attributes below for details. |
| `last_success` | `最近成功查询` (last successful query) | Most recent query that updated any of balance, this year's usage, this month's usage, yesterday's usage, or the latest daily usage. Check the individual reading's `last_success` attribute to confirm that specific field. |
| `last_attempt` | `最近尝试查询` (last query attempt) | When the most recent query began, regardless of the result. |
| `last_error` | `南网异常原因` (last error) | Query groups and simplified reasons recorded during the latest attempt. Examples include `连接：DNS 解析失败` (connection, DNS resolution failed), `HTTP 429`, and `南网服务异常 (02)` (CSG service error). `无` means no error was recorded on that attempt. |
| `next_retry` | `下次重试` (next retry) | Estimated next query time when a retry is needed, the provider is rate limiting, or a fault was recorded. This is empty when reauthentication is required or there is no retry time to show. |

### What each data status means

| Status shown | When it appears |
| --- | --- |
| `等待查询` | Waiting for the first query. No applicable cache has been restored. |
| `缓存待核对` | Applicable cached readings were restored at startup. The first query is still pending. |
| `正常` | Some readings updated, no faults were recorded, and all 16 readings have values. The previous month or year can still use values already checked that day. |
| `部分数据未发布` | Some readings updated and no faults were recorded, but one or more readings lack a valid value. Check `missing` for the specific fields. |
| `部分接口异常` | Some readings updated and a fault was recorded, such as an API, network, or local cache issue. See the last-error sensor. |
| `查询失败，保留缓存` | The query returned no new valid reading, and applicable cached readings remain visible. |
| `查询失败` | The query returned no new valid reading and there is no applicable cache. |
| `需要重新登录` | The running integration detected an expired session, paused automatic queries, and requested reauthentication. If the session is found expired at startup, look for a reauthentication prompt under **Devices & services**. |

| `data_status` attribute | Meaning |
| --- | --- |
| `missing` | Reading suffixes that currently have no valid value. |
| `cached_fields` | Reading suffixes currently showing an older value. |
| `retry_level` | Retry level from 0 to 5. A positive number means that the retry backoff for query failures is active. |
| `update_interval_seconds` | The current calculated delay until the next query in seconds. Backoff, rate limits, and the date change in China Standard Time can affect this number. |
| `version` | Version of the running integration. |

## Refresh, upgrade, and sign in again

- **Automatic refresh** runs every four hours by default. In the integration's configuration options, choose **Settings** (`参数设置`) and change **Update interval in seconds** (`更新间隔（秒）`). The minimum is 60 seconds. A query that is already scheduled can still follow the previous timing. The integration also checks period changes after midnight in China Standard Time. Readings already checked that day for the previous month and year are usually reused.
- **Retries** can run sooner after certain connection failures, with increasing delays if failures continue. HTTP 429 means the provider is rate limiting requests. The next automatic query will wait at least one hour. Check **Next retry** (`下次重试`) and wait for that attempt.
- **To check once on demand**, go to **Developer tools → Actions**, select `homeassistant.update_entity`, and run it once for a reading sensor on the device. The sensor shares the query with the other billing accounts in the same integration entry. For an expired session, complete reauthentication first. After HTTP 429, wait for the automatic retry.
- **To upgrade Plus**, use the same Marketplace, HACS, or manual source as your current installation. Back up first, then restart and verify the devices and entities after updating. If you are coming from this repository's v2.0.0 or CubicPill's original integration, follow the [migration instructions](install.en.md#migrate-from-a-legacy-version) first.
- **To reauthenticate**, open the prompt for the existing integration in **Settings → Devices & services**. Sign in with the original China Southern Power Grid account. Available methods are SMS, SMS with a password, or QR sign-in via the CSG app, WeChat, or Alipay. After confirming the QR sign-in on your phone, submit the Home Assistant form. If the code expires, select the refresh checkbox and scan the new code. When the account is verified, the integration updates the session and reloads the existing entry, keeping the billing accounts and entity bindings.

## Add native Home Assistant dashboard cards

1. Open the target dashboard, choose **Edit dashboard**, then **Add card**.
2. Choose an **Entities** card. Start with balance, the latest daily usage and cost, and this month's usage and cost. Add a second Entities card for **CSG data status**, **Last successful query**, and **Next retry** so you can tell whether the figures are still updating.
3. Select the actual entities for the same device. Give rows short display names if needed. Save the cards, leave edit mode, and compare the displayed values with the device page.

You can also copy the [English dashboard example](../examples/dashboard.en.yaml) into the YAML editor under **Add card → Manual**. It is one vertical stack with four native Entities cards for usage and account, billing periods, the current pricing tier, and diagnostics. Replace every `sensor.csg_example_*` placeholder with the corresponding sensor's actual `entity_id`. Replace both occurrences when a placeholder appears more than once, such as the latest usage sensor and its date attribute row. After saving, check that the date and diagnostics show the expected values.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| You signed in but see no device | Add a billing account in the integration options. If the list is empty, check the billing account links in the CSG app and see whether that billing account is already added under another Plus entry in Home Assistant. |
| Old values appear after startup or the entities take time to load | Wait for Home Assistant to finish startup and the first query. During a temporary CSG outage, accounts with a local cache can show applicable saved values. For a fresh setup without a cache, Home Assistant waits to retry initialization. If a reauthentication prompt appears, follow it. |
| Yesterday's usage is missing but latest daily usage has a value | Check `latest_day_date`. If that date is earlier than yesterday, wait for the provider to publish yesterday's data. |
| Usage is visible while charges or tier readings are missing | Check `missing`, `cached_fields`, and the last-error sensor. Then check the matching billing account and date or period in the CSG app for charges or tier information. Daily usage, charges, and bills may be published at different times. |
| DNS failure, timeout, or CSG service error | Check **Last query attempt**, **Last successful query**, and **Next retry**. Confirm that the Home Assistant host can reach the internet and wait for the retry. If the CSG app also fails to load the data, wait for the provider to recover. |
| A dashboard card reports a missing entity | Copy the actual `entity_id` again from the device page or Developer tools. Check that every placeholder was replaced and the entity is enabled. |
| Reauthentication reports the wrong account | Confirm that the phone number matches the original CSG account, or that the app you use to scan is signed in to that CSG account. Then reopen the reauthentication flow. |

## Privacy and issue reports

Home Assistant's integration configuration contains the CSG session, phone number, and linked billing account details. Plus uses the password only during sign-in and stores the resulting session. Successful reauthentication updates the session in the Plus entry. The reading cache is kept per billing account and integration entry. It contains readings and timestamps and excludes login credentials. Home Assistant history and backups may also hold that data.

An issue report can include the integration version, Home Assistant version, `data_status`, a redacted `last_error`, `missing`, `cached_fields`, and an approximate time. Before sharing screenshots or YAML, mask phone numbers, billing account numbers, names, addresses, and any entity names or IDs that contain them. Remove usage and bill figures, login QR codes, verification codes, passwords, and session tokens. [Project issue tracker](https://github.com/pangweili123/ha-csg-power-grid/issues)
