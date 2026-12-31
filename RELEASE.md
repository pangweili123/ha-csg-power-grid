## 南方电网用电统计增强版 · CSG Power Grid Plus v2.1.0

此版本使用独立集成域 `csg_power_grid_plus`，保留每个缴费号的 16 个读数、5 个诊断实体和按缴费号缓存。由本仓库在 [CubicPill v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0) 基础上独立维护，感谢原作者和贡献者。要求 Home Assistant **2026.2.3 或更高**。

- **首次安装**使用 Home Assistant 2026.11 及以上的 **设置 → Marketplace → 从链接添加**。此前版本使用 HACS **自定义存储库**，类型选 **集成**。仓库为 `https://github.com/pangweili123/ha-csg-power-grid`。也可下载发布资产 `csg_power_grid_plus-2.1.0.zip`，用 `SHA256SUMS.txt` 核对后，将包内的 `custom_components/csg_power_grid_plus` 安装到对应路径。
- **已有本仓库 v2.0.0 或 CubicPill 原版**请先备份并暂停自动更新，在 Home Assistant 停用旧条目并保留配置，把旧 `china_southern_power_grid_stat` 目录留在 `custom_components` 之外。若同一仓库已由 HACS 或 Marketplace 管理旧版，优先使用手动 ZIP 安装到干净的新目录。确认新路径后再重启。
- **重新登录和迁移**需要在增强版完成一次新登录。符合条件时可主动导入仍与同一账号绑定的缴费号和有效更新间隔。旧凭据、设备、实体、缓存和历史留在旧版。请核对新实体 ID，再手动调整仪表盘、自动化和能源配置中的引用。回滚可使用安装前的备份，或恢复到先前使用的确切版本。
- [中文安装、迁移与回滚](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/docs/install.zh-Hans.md) · [传感器与仪表盘](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/docs/usage.zh-Hans.md)

## CSG Power Grid Plus v2.1.0

This release introduces the separate integration domain `csg_power_grid_plus`. Each billing account still has 16 readings, 5 diagnostic entities, and its own local cache. It is an independently maintained adaptation of [CubicPill v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0). Thanks to the original author and contributors. Requires Home Assistant **2026.2.3 or later**.

- **First installation**. On Home Assistant 2026.11 and later, use **Settings → Marketplace → Add from link**. On earlier versions, add a HACS **Custom repository** of type **Integration**. Use `https://github.com/pangweili123/ha-csg-power-grid`. For manual installation, download `csg_power_grid_plus-2.1.0.zip` from the release assets, verify it against `SHA256SUMS.txt`, and install the enclosed `custom_components/csg_power_grid_plus` folder in the corresponding location.
- **Coming from this repository's v2.0.0 or CubicPill's original integration**. Back up and pause automatic updates. Disable the old Home Assistant entry, keep its configuration, and keep the old `china_southern_power_grid_stat` folder outside `custom_components`. If HACS or the Marketplace already tracks the old release from this repository, prefer the manual ZIP in a clean new folder. Verify the new location before restarting.
- **Sign-in and migration**. Sign in again in Plus. If eligible, you can choose to import billing accounts still linked to the same CSG account and a valid update interval. Old credentials, devices, entities, cache, and history stay with the legacy setup. Check the new entity IDs and update dashboards, automations, and Energy configuration manually. To roll back, restore the pre-installation backup or the exact release you used before.
- [Installation, migration and rollback](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/docs/install.en.md) · [Sensors and dashboards](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/docs/usage.en.md)

[GNU GPL v3](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/LICENSE) · [来源与改动 / Attribution](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.1.0/custom_components/csg_power_grid_plus/NOTICE.md)
