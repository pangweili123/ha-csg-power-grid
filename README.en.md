# CSG Power Grid Plus · 南方电网用电统计增强版

[简体中文](README.md) · [Installation, migration and rollback](docs/install.en.md) · [Sensors and dashboard setup](docs/usage.en.md) · [Get v2.1.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.1.0)

Track China Southern Power Grid (CSG) usage, charges, balance and tariff tiers in Home Assistant. Each billing account has 16 readings and 5 diagnostics. Data becomes available as CSG publishes it. Use your official bill to verify charges.

This independently maintained project builds on **[CubicPill's china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0)**. Thanks to the original author and contributors. This project has no official affiliation with China Southern Power Grid.

## Install v2.1.0

You need Home Assistant **2026.2.3 or later**, network access to CSG, and a CSG login with a linked billing account.

> **Already using this repository's v2.0.0 or CubicPill's original integration?** Back up, pause automatic updates, and disable the old Home Assistant entry. Keep the entry for rollback. v2.1.0 uses a separate `csg_power_grid_plus` domain and folder and requires a fresh sign-in. Eligible users can choose to import billing accounts and a valid update interval. Credentials, entity IDs, cache, and history stay with the old installation. Follow the [migration steps](docs/install.en.md#migrate-from-a-legacy-version) before installing.

1. Use one of the following methods to get **v2.1.0**. In the Marketplace or HACS, check that the repository is `pangweili123/ha-csg-power-grid`.
   - **Home Assistant 2026.11 and later**. Go to **Settings → Marketplace → Add from link**, paste the repository URL below, then open the repository page and install it. [Home Assistant Marketplace documentation](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
   - **Home Assistant 2026.2.3 through 2026.10**. Go to **HACS → ⋮ → Custom repositories**, paste the URL, and choose **Integration**. The repository appears as **南方电网用电统计增强版 · CSG Power Grid Plus**. [HACS custom repositories documentation](https://www.hacs.xyz/docs/faq/custom_repositories/)
   - **Manual installation**. Download and verify `csg_power_grid_plus-2.1.0.zip` from the release page. [Manual installation steps](docs/install.en.md#manual-installation)
2. Check that `custom_components/csg_power_grid_plus/manifest.json` is in place, then restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration** and look for **CSG Power Grid Plus (南方电网用电统计增强版)**. Sign in and add a device with **Configure → 添加已绑定的缴费号** (add a linked billing account), or follow the import prompt if shown. On the device, check **南网数据状态** (data status) and **最近成功查询** (last successful query).

```text
https://github.com/pangweili123/ha-csg-power-grid
```

[Open the repository in the Marketplace or HACS](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration) · [Dashboard example](examples/dashboard.en.yaml)

## Polling and diagnostics

| Situation | How the integration handles it |
| --- | --- |
| Connectivity failure, DNS error, or rate limiting | Temporary connectivity failures and expired sessions are handled separately. Retry delays increase after failures. After HTTP 429, the next automatic poll waits at least one hour. |
| Balance is available while a charge is missing | Fields update independently. Usable previous values are marked `cached`. Fields without a usable value stay unknown. |
| A new day or billing period starts, or a bill arrives late | Billing periods follow China Standard Time. Daily usage and charges are matched by date. |
| Restart or duplicate refresh | Each billing account has its own snapshot. Concurrent refreshes for the same configuration entry share one query. |
| A login expires | Reauthenticate with the original CSG account. The integration verifies the account before updating its session. The password is used only during sign-in. |

The default polling interval is four hours. If an endpoint returns `02`, check the [diagnostics guide](docs/usage.en.md). Sign-in supports English and Chinese. Some options, QR instructions, and diagnostics still appear in Chinese.

## Privacy and support

Sign in directly in your own Home Assistant. Session credentials and account information are stored in its local configuration. Device names, entity IDs, and history may include billing identifiers. Protect your configuration and backups. Keep `.storage`, login QR codes, HTTP traffic, and unedited logs private.

When reporting an issue, share the versions, installation method, a redacted error category, and steps to reproduce it. Remove phone numbers, names, addresses, billing identifiers, readings, and credentials. [Report an issue](https://github.com/pangweili123/ha-csg-power-grid/issues)

[Changelog](CHANGELOG.md) · [Credits and modified files](custom_components/csg_power_grid_plus/NOTICE.md) · [GNU GPL v3](LICENSE)
