# 版本记录 / Changelog

## v2.1.0

南方电网用电统计增强版 · CSG Power Grid Plus 使用独立的集成域和安装目录 `csg_power_grid_plus`。要求 Home Assistant 2026.2.3 或以上，继续提供每缴费号 16 个读数、5 个诊断实体及独立缓存。

- 本仓库 v2.0.0 与 CubicPill 原版均使用旧域 `china_southern_power_grid_stat`。迁移前先备份、暂停自动更新并停用旧条目。Plus 需要重新登录，符合条件时可主动导入仍绑定的缴费号和有效更新间隔。
- 旧凭据、设备、实体、缓存和历史留在旧版。根据 Plus 实际生成的实体 ID，手动调整引用并测试。保留原备份或精确旧版本以便回滚。
- 新增适用于 Home Assistant 2026.11 及以上的 Marketplace 从链接安装步骤。较早版本用 HACS 自定义存储库安装，也可以用发布资产 `csg_power_grid_plus-2.1.0.zip` 手动安装。

CSG Power Grid Plus introduces its own domain and installation folder, `csg_power_grid_plus`. It requires Home Assistant 2026.2.3 or later and retains 16 readings, 5 diagnostics, and a separate cache for each billing account.

- Both this repository's v2.0.0 and CubicPill's original integration use the legacy `china_southern_power_grid_stat` domain. Back up, pause automatic updates, and disable the old entry before migration. Plus requires a fresh sign-in. Eligible users can opt to import billing accounts still linked to the same login and a valid update interval.
- Legacy credentials, devices, entities, cache, and history stay with the previous integration. Verify the new entity IDs and update references manually. Keep your pre-migration backup or the exact legacy release for rollback.
- The installation guide covers Marketplace links in Home Assistant 2026.11 and later, HACS custom repositories in earlier versions, and manual installation from `csg_power_grid_plus-2.1.0.zip`.

## v2.0.0 · 2026-12-31

基于 [CubicPill v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0) 的独立改造版，保留原集成域及 16 个读数的唯一标识格式。

- 区分断网、服务端异常和登录失效。增加退避、限流处理和同账号重新认证。
- 按缴费号隔离缓存。区分零值和缺失值，并按日期和账期对齐各项数据。
- 新增数据状态、最近成功查询、最近尝试查询、南网异常原因和下次重试。
- 补充中英文登录提示、安装和回退说明、原生仪表盘示例及离线测试。

This independent adaptation of [CubicPill v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0) retains the upstream domain and the unique ID format for 16 readings.

- Distinguish temporary connectivity and service problems from expired sessions. Add retry backoff, rate-limit handling and same-account reauthentication.
- Keep snapshots separate for each billing account. Preserve true zeroes and align incomplete records by date and billing period.
- Add data status, last successful query, last attempt, error reason and next retry.
- Include translated sign-in messages, bilingual setup and rollback guides, native dashboard examples and offline tests.

[中文安装指南](docs/install.zh-Hans.md) · [English installation guide](docs/install.en.md) · [Attribution](custom_components/csg_power_grid_plus/NOTICE.md) · [v2.0.0 Attribution](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/custom_components/china_southern_power_grid_stat/NOTICE.md)
