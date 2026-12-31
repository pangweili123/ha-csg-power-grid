# 版本记录 / Changelog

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

[中文安装指南](docs/install.zh-Hans.md) · [English installation guide](docs/install.en.md) · [Attribution](custom_components/china_southern_power_grid_stat/NOTICE.md)
