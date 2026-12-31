# 南方电网用电统计 2.0

[English](README.en.md) · [安装、迁移与回退](docs/install.zh-Hans.md) · [21 个传感器与仪表盘](docs/usage.zh-Hans.md) · [下载 v2.0.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.0.0)

本项目在 **[CubicPill 的 china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0)** 基础上改造，由本仓库独立维护。感谢原作者和贡献者。2.0.0 是本仓库的版本号。本项目与南方电网没有官方隶属关系。

在 Home Assistant 里查看缴费号的用电量、电费、余额和阶梯电价。每个缴费号有 16 个读数和 5 个诊断实体。数据来自南网云端，发布时间由服务方决定。电费核对请以正式账单为准。

> **已安装原版的用户请先备份。** 两个版本共用 `china_southern_power_grid_stat` 目录和集成域，只能由一个来源管理。保留原有集成配置，先阅读[迁移步骤](docs/install.zh-Hans.md)。覆盖后再卸载另一来源可能会删掉同一份文件。

## 第一次安装

需要 Home Assistant **2026.2.3 或更高版本**、可访问南网服务的网络，以及已绑定缴费号的南网账号。

1. 在 HACS 右上角菜单打开 **自定义存储库**，粘贴下面的仓库地址，类型选 **集成**。
2. 搜索 `CSG Power Grid`，核对作者为 `pangweili123`，下载 `v2.0.0`。重启 Home Assistant。
3. 打开 **设置 → 设备与服务 → 添加集成**，搜索 `China Southern Power Grid Statistics`。选择短信验证码、密码加短信，或用南网 App、微信、支付宝扫码，具体取决于服务可用性。
4. 登录后在集成条目点 **配置 → 添加已绑定的缴费号**。第二个缴费号也要单独添加。查看设备里的 **南网数据状态** 和 **最近成功查询**，确认数据是否已返回。

```text
https://github.com/pangweili123/ha-csg-power-grid
```

[通过 My Home Assistant 打开 HACS 添加页](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration) · [手动安装、HA OS 与容器部署](docs/install.zh-Hans.md) · [中文仪表盘示例](examples/dashboard.zh-Hans.yaml)

## 2.0 改了什么

| 遇到的情况 | 2.0 的处理 |
|---|---|
| 短暂断网或域名解析失败 | 区分网络异常和会话失效。连接异常时逐步延长重试间隔，收到 HTTP 429 时至少等待一小时。 |
| 有余额但暂时查不到电费 | 每个字段独立更新。保留适用的旧值并标记 `cached`，没有有效值时留空。 |
| 跨日、跨月或账单迟发 | 按北京时间和账期筛选缓存，按日期匹配用电量及费用，防止把旧费用套到新日期。 |
| 重启或重复刷新 | 每个缴费号独立保存读数。合并同一配置条目的并发刷新，减少重复请求。 |
| 登录失效 | 提示使用原账号重新认证，校验身份后更新会话。新登录不保存明文密码，成功重新认证时移除旧密码字段。 |

正常刷新默认每 4 小时一次。部分接口返回 `02` 时可能只有部分数据可用。请先看[诊断说明](docs/usage.zh-Hans.md)，避免反复登录。登录步骤提供中英文翻译，部分选项、扫码提示和状态值仍显示中文。

## 隐私与反馈

配置时请直接在自己的 Home Assistant 中登录，无需抓包或手动填写 Token。配置条目会在本机保存会话凭据和账户资料。缴费号可能出现在设备名、实体 ID 和历史记录中。请保护配置目录及备份，切勿公开 `.storage`、二维码、请求报文或完整日志。

在 [Issues](https://github.com/pangweili123/ha-csg-power-grid/issues) 反馈时，只提供版本、安装方式、已脱敏的错误类型和复现步骤。提交前去掉手机号码、姓名、住址、缴费号、用电明细和任何凭据。

[版本记录](CHANGELOG.md) · [原作与改动说明](custom_components/china_southern_power_grid_stat/NOTICE.md) · [GNU GPL v3](LICENSE)
