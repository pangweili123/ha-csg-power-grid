# China Southern Power Grid Statistics 2.0

[简体中文](README.md) · [Installation, migration and rollback](docs/install.en.md) · [All 21 sensors and dashboard setup](docs/usage.en.md) · [Get v2.0.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.0.0)

This independently maintained project builds on **[CubicPill's china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0)**. Thanks to the original author and contributors. Version 2.0.0 belongs to this project. This integration has no official affiliation with China Southern Power Grid (CSG).

Track energy use, charges, balance and tariff tiers in Home Assistant. Each billing account has 16 readings and 5 diagnostics. Values depend on the CSG cloud and its reporting schedule. Use your official bill for payment decisions.

> **Back up before switching from the original integration.** Both projects share the `china_southern_power_grid_stat` domain and folder. Keep the existing configuration entry, choose one update source and follow the [migration guide](docs/install.en.md). Uninstalling one source after copying the other may erase the shared files.

## First installation

You need Home Assistant **2026.2.3 or later**, network access to CSG and a CSG login with a linked electricity billing account.

1. Open **HACS → ⋮ → Custom repositories**. Paste the URL below, choose **Integration** and add the repository.
2. Search for `CSG Power Grid`, check that the owner is `pangweili123` and download `v2.0.0`. Restart Home Assistant.
3. Go to **Settings → Devices & services → Add integration** and search for `China Southern Power Grid Statistics`. Sign in by SMS, password plus SMS, or a QR code with the CSG app, WeChat or Alipay. Available methods depend on the provider.
4. Open **Configure → 添加已绑定的缴费号** (add a linked billing account). Repeat for each account. Check **南网数据状态** (data status) and **最近成功查询** (last successful query) on the device.

```text
https://github.com/pangweili123/ha-csg-power-grid
```

[Open the repository in HACS via My Home Assistant](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration) · [Manual installation, HA OS and Container](docs/install.en.md) · [Dashboard example](examples/dashboard.en.yaml)

## Changes in 2.0

| Situation | Behavior |
|---|---|
| Connectivity or DNS failure | Transient failures and expired sessions are handled separately. Backoff increases between retries. HTTP 429 delays the next poll by at least an hour. |
| Balance is available while a fee is missing | Fields update independently. The integration marks usable previous values as `cached` and leaves missing readings unknown. |
| A new day or billing period begins | The integration checks periods in China Standard Time and joins usage and cost by date so a new day's usage cannot inherit an earlier charge. |
| Restart or duplicate refresh | Each meter has its own local snapshot. Concurrent refreshes for the same entry are coalesced. |
| A login expires | Reauthenticate with the original account. The integration checks identity before replacing the session. New entries omit the password and successful reauthentication clears a legacy password field. |

The default polling interval is four hours. If an endpoint returns `02`, other readings may still be available. See the [diagnostics guide](docs/usage.en.md) before signing in again. The sign-in flow includes English and Chinese translations. Some options, QR instructions and status values remain in Chinese.

## Privacy and support

Sign in directly in your own Home Assistant. No packet capture or manual token entry is needed. Home Assistant stores session credentials and account information locally. Device names, entity IDs and history may include billing identifiers. Protect your configuration and backups. Keep `.storage`, login QR codes, HTTP traffic and unedited logs private.

When [reporting a problem](https://github.com/pangweili123/ha-csg-power-grid/issues), share versions, installation method, a redacted error category and reproduction steps. Remove phone numbers, names, addresses, meter identifiers, readings and credentials.

[Changes](CHANGELOG.md) · [Credits and modified files](custom_components/china_southern_power_grid_stat/NOTICE.md) · [GNU GPL v3](LICENSE)
