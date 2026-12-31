## 南方电网用电统计 2.0.0

本版本基于 [CubicPill 的 v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0) 独立改造。保留原有 16 个读数，增加 5 个诊断实体、按缴费号缓存、网络错误重试和同账号重新认证。感谢原作者和贡献者。

需要 Home Assistant 2026.2.3 或以上。原版和本版共用集成目录，请先备份并保留原有配置条目，只用一个来源更新。

- **HACS**　将 `https://github.com/pangweili123/ha-csg-power-grid` 添加为自定义存储库，类别选「集成」。下载后重启 Home Assistant。
- **手动安装**　下载下面的 `china_southern_power_grid_stat-2.0.0.zip`，用 `SHA256SUMS.txt` 核对后解压，复制集成目录。首次登录后请在「配置」中添加缴费号。
- [中文安装、升级和回退](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/docs/install.zh-Hans.md) · [诊断与仪表盘](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/docs/usage.zh-Hans.md)

## China Southern Power Grid Statistics 2.0.0

An independent adaptation of [CubicPill v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0). Thanks to the original contributors. This release keeps 16 readings and adds 5 diagnostics, per-meter snapshots, network retries and same-account reauthentication.

Requires Home Assistant 2026.2.3 or later. Both projects share one integration directory. Back up first, keep the existing entry and use a single update source.

- **HACS** · Add `https://github.com/pangweili123/ha-csg-power-grid` as a custom repository of type **Integration**. Download and restart Home Assistant.
- **Manual** · Check `china_southern_power_grid_stat-2.0.0.zip` against `SHA256SUMS.txt`, extract and copy the integration directory. On first use, add a billing account under Configure after signing in.
- [Install, migrate and roll back](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/docs/install.en.md) · [Diagnostics and dashboard](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/docs/usage.en.md)

[GPL v3](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/LICENSE) · [来源与改动 / Attribution](https://github.com/pangweili123/ha-csg-power-grid/blob/v2.0.0/custom_components/china_southern_power_grid_stat/NOTICE.md)
