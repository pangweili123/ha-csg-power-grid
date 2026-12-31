# 南方电网用电统计增强版 · CSG Power Grid Plus

[English](README.en.md) · [安装、迁移与回滚](docs/install.zh-Hans.md) · [传感器与仪表盘](docs/usage.zh-Hans.md) · [下载 v2.1.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.1.0)

在 Home Assistant 查看南方电网的用电量、电费、余额和阶梯电价。每个缴费号提供 16 个读数和 5 个诊断实体。数据按南网发布进度更新，金额以正式账单为准。

本项目基于 **[CubicPill 的 china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0)** 改造，由本仓库独立维护。感谢原作者和贡献者。本项目与南方电网没有官方隶属关系。

## 安装 v2.1.0

需要 Home Assistant **2026.2.3 或更高**、可访问南网服务的网络，以及已绑定缴费号的南网账号。

> **已安装本仓库 v2.0.0 或 CubicPill 原版？** 先备份、暂停自动更新，并在 Home Assistant 停用旧条目，保留配置以便回滚。v2.1.0 使用独立的 `csg_power_grid_plus` 目录和集成域，需要重新登录。仅在满足条件并主动确认后，才会导入缴费号和有效的更新间隔。凭据、实体 ID、缓存和历史记录各自保留在原处。请先阅读[迁移步骤](docs/install.zh-Hans.md#从旧版迁移)。

1. 使用以下一种方式下载 **v2.1.0**。通过 Marketplace 或 HACS 安装时，核对仓库为 `pangweili123/ha-csg-power-grid`。
   - **Home Assistant 2026.11 或更新版本**，打开 **设置 → Marketplace → 从链接添加**，粘贴下方仓库地址，打开仓库页面并安装。 [Home Assistant Marketplace 文档](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
   - **Home Assistant 2026.2.3 至 2026.10**，打开 **HACS → ⋮ → 自定义存储库**，粘贴仓库地址，类型选 **集成**。仓库显示名为 **南方电网用电统计增强版 · CSG Power Grid Plus**。 [HACS 自定义存储库文档](https://www.hacs.xyz/docs/faq/custom_repositories/)
   - **手动安装**，从发布页下载 `csg_power_grid_plus-2.1.0.zip` 并校验。 [手动安装步骤](docs/install.zh-Hans.md#手动安装)
2. 确认 `custom_components/csg_power_grid_plus/manifest.json` 已就位，再重启 Home Assistant。
3. 在 **设置 → 设备与服务 → 添加集成** 搜索 **CSG Power Grid Plus (南方电网用电统计增强版)**。登录后在 **配置 → 添加已绑定的缴费号** 添加设备，或按迁移提示导入。查看设备中的 **南网数据状态** 和 **最近成功查询**。

```text
https://github.com/pangweili123/ha-csg-power-grid
```

[在 Marketplace 或 HACS 打开仓库](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration) · [中文仪表盘示例](examples/dashboard.zh-Hans.yaml)

## 查询和诊断

| 遇到的情况 | 集成如何处理 |
| --- | --- |
| 短暂断网、域名解析失败或被限流 | 区分连接异常和会话失效。逐步延长重试间隔，HTTP 429 时下次自动查询至少等待一小时。 |
| 有余额但暂时查不到电费 | 各字段独立更新。可用的旧值标记为 `cached`，没有有效值时留空。 |
| 跨日、跨月或账单迟发 | 按北京时间核对账期，按日期匹配用电量和费用。 |
| 重启或重复刷新 | 每个缴费号独立保存读数，同一配置条目的并发查询合并处理。 |
| 登录失效 | 使用原账号重新认证。校验通过后更新会话。新登录只在当次登录流程使用密码。 |

自动查询默认每 4 小时一次。遇到部分接口返回 `02` 时，先查看[诊断说明](docs/usage.zh-Hans.md)。登录支持中英文，部分选项、扫码提示和诊断仍显示中文。

## 隐私与反馈

请直接在自己的 Home Assistant 中登录。会话凭据和账户资料保存在本机配置里。缴费号可能出现在设备名、实体 ID 和历史记录中。请保护配置目录及备份，切勿公开 `.storage`、二维码、请求报文或完整日志。

反馈时提供版本、安装方式、已脱敏的错误类型和复现步骤。提交前去掉手机号、姓名、住址、缴费号、用电明细和任何凭据。 [反馈问题](https://github.com/pangweili123/ha-csg-power-grid/issues)

[版本记录](CHANGELOG.md) · [原作与改动说明](custom_components/csg_power_grid_plus/NOTICE.md) · [GNU GPL v3](LICENSE)
