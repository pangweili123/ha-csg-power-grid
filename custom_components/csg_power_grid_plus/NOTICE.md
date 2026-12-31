# 来源及改动 / Attribution and changes

本组件基于 [CubicPill/china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/2794335f8538aec92d075cbb7326409d7994e003) 改造。感谢 CubicPill 及上游贡献者。2026-12-31 由 [pangweili123/ha-csg-power-grid](https://github.com/pangweili123/ha-csg-power-grid) 独立发布改造版 2.0.0。原作者与南方电网均未负责本版本的维护。保留上游 GNU GPL 第 3 版许可，按原许可提供，不作担保。

This derivative of [CubicPill's integration v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/tree/v1.2.0) credits CubicPill and the upstream contributors. [pangweili123/ha-csg-power-grid](https://github.com/pangweili123/ha-csg-power-grid) independently maintains these modifications dated 2026-12-31. Version 2.0.0 is distributed under the [GNU General Public License v3](LICENSE), without warranty.

| Files | 2026-12-31 · 主要改动 / Changes |
|---|---|
| `__init__.py`, `config_flow.py` | 启动、会话恢复和原账号验证 / Startup, session recovery and identity checks |
| `csg_client/__init__.py` | 请求超时、错误处理和连接清理 / Timeouts, error handling and connection cleanup |
| `sensor.py` | 独立读数、重试与诊断 / Per-meter updates, retries and diagnostics |
| `cache_data.py`, `readings.py` | 新增缓存和账期处理 / New snapshot and billing-period logic |
| `strings.json`, `translations/*.json` | 登录与异常提示 / Sign-in messages and error translations |
| `manifest.json` | 独立发布信息 / Independent version, maintainership and support links |

`csg_client/const.py` and `utils.py` are unchanged from v1.2.0. The shared protocol parameters and service public key in `csg_client/const.py` come from upstream. Users sign in with their own accounts. 上游协议参数和服务公钥由原作提供，用户的登录会话由各自的 Home Assistant 管理。

## 2.1.0 · 2026-12-31

`pangweili123/ha-csg-power-grid` 在上述版本基础上改用独立集成域 `csg_power_grid_plus`，新增原创图标、分类、双语迁移提示和用户主动选择的缴费号迁移。保留原作者署名及 GNU GPL v3 许可。

For this release the maintainer changed the integration folder and `const.py` domain, added original icons and updated the manifest, sensor labels and version. The configuration flow and translations now support optional migration with fresh sign-in. The unmodified upstream client constants remain under GPL v3.
