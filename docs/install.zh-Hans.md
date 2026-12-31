# 安装南方电网用电统计增强版

[项目首页](../README.md) · [English](install.en.md) · [使用指南](usage.zh-Hans.md)

## 安装前

- 需要 **Home Assistant Core 2026.2.3 或更高**及管理员权限。在 **设置 → 关于** 查看版本。本文适用于 Home Assistant OS 和 Container。
- 在南网 App 或其他官方渠道确认登录账号已绑定要查看的缴费号。Home Assistant 主机需要能访问南网服务。
- 增强版 v2.1.0 使用 `csg_power_grid_plus`。本仓库 v2.0.0 和 [CubicPill 原版 v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/releases/tag/v1.2.0) 都使用旧域 `china_southern_power_grid_stat`。装过旧版请先完成迁移准备。首次安装可以直接选择安装方式。

## 从旧版迁移

1. 在 **设置 → 系统 → 备份** 创建手动备份，选择 **Home Assistant 设置**，保留配置、实体注册和本地缓存。需要保留传感器历史或能源统计时，勾选 **历史记录**。Recorder 如使用外部数据库，另外备份该数据库。将备份下载到独立存储，加密备份还应保存应急恢复包。 [Home Assistant 备份指南](https://www.home-assistant.io/common-tasks/general/backups/)
2. 记下旧版的精确版本、安装来源，以及仪表盘、模板、自动化、脚本和能源配置里用到的旧实体 ID。暂停替该仓库自动安装更新的自动化、脚本或定时任务。HACS 升级到 Marketplace 后，原先跟踪的仓库也可能已经移交给 Marketplace。 [从 HACS 升级到 Marketplace](https://www.home-assistant.io/integrations/marketplace/#coming-from-hacs)
3. 在 **设置 → 设备与服务 → 集成** 打开旧版，在配置条目的 **⋮** 菜单选择 **停用（Disable）**。对要迁移的旧配置逐条处理。保留旧条目和 `.storage`，以便导入和回滚。避开条目菜单的 **删除** 或 Marketplace 的 **删除并卸载**。
4. 将整个 `custom_components/china_southern_power_grid_stat` 目录移出 `custom_components`，保留可恢复的副本。增强版只安装到新的 `custom_components/csg_power_grid_plus`。切勿覆盖旧目录。
5. 如果 HACS 或 Marketplace 已经跟踪本仓库的 **v2.0.0**，同一个仓库可能仍记录旧版的安装位置和状态。优先使用[手动 ZIP](#手动安装)安装到干净的新目录。针对该仓库的自动安装应保持暂停，避免用 HACS 或 Marketplace 再装一份。下载后核对新目录、重启 Home Assistant，再完成登录和可选导入。

## Marketplace 或 HACS 安装

两个入口使用同一个仓库。也可通过 [My Home Assistant 打开仓库](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration)。

```text
https://github.com/pangweili123/ha-csg-power-grid
```

### Home Assistant 2026.11 及以上

1. 进入 **设置 → Marketplace**，点击右上角 **从链接添加（Add from link）**。按提示连接 GitHub，粘贴上面的地址并添加。如果要求选择类型，选 **集成（Integration）**。
2. 打开仓库页面，确认来源是 `pangweili123/ha-csg-power-grid`，名称为 **南方电网用电统计增强版 · CSG Power Grid Plus**。安装 **v2.1.0**。如果默认显示其他版本，在 **⋮** 菜单选择 **安装其他版本（Install another version）**。 [Home Assistant Marketplace 指南](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
3. 按下文检查目录并重启。

### Home Assistant 2026.2.3 至 2026.10

1. 打开侧栏 **HACS → ⋮ → 自定义存储库（Custom repositories）**。尚无 HACS 时可先安装和配置，或直接使用手动 ZIP。 [下载 HACS](https://www.hacs.xyz/docs/use/download/download/) · [HACS 初始配置](https://www.hacs.xyz/docs/use/configuration/basic/)
2. 输入仓库地址，类型选 **集成（Integration）**。打开 **南方电网用电统计增强版 · CSG Power Grid Plus**，检查 GitHub 来源和版本，下载 **v2.1.0**。默认显示其他版本时使用版本选择器。同一仓库已下载过 v2.0.0 时，先完成上面的迁移准备。 [自定义存储库](https://www.hacs.xyz/docs/faq/custom_repositories/) · [HACS 版本选择](https://www.hacs.xyz/docs/use/repositories/dashboard/#downloading-a-specific-version-of-a-repository)
3. 按下文检查目录并重启。

## 手动安装

1. 从 [v2.1.0 发布页](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.1.0) 的 **Assets** 下载 `csg_power_grid_plus-2.1.0.zip` 和 `SHA256SUMS.txt`。选择发布者上传的集成包，跳过 GitHub 自动生成的 **Source code** 压缩包。
2. 在下载目录运行下列对应的命令。将 ZIP 的 SHA-256 与 `SHA256SUMS.txt` 中同名文件的值比较，十六进制字母大小写等价。相符后再解压，校验不符时重新下载。

   **Windows PowerShell**

   ```powershell
   Get-FileHash -Algorithm SHA256 -LiteralPath './csg_power_grid_plus-2.1.0.zip'
   ```

   **Linux**

   ```sh
   sha256sum csg_power_grid_plus-2.1.0.zip
   ```

   **macOS**

   ```sh
   shasum -a 256 csg_power_grid_plus-2.1.0.zip
   ```

3. 将 ZIP 解压到临时目录。找到包内的 `custom_components/csg_power_grid_plus`，把整个 `csg_power_grid_plus` 文件夹复制进 Home Assistant 的 `custom_components`。首次安装时使用干净的新目录。需要新建 `custom_components` 时，在与 `configuration.yaml` 同级的位置创建。
   - **Home Assistant OS** 可用 Samba share 等方式访问文件。打开包含 `configuration.yaml` 的共享目录，通常是 Samba 的 `config` 共享。Home Assistant 内部使用 `/config`，File editor 等应用可能显示为 `/homeassistant`。 [Home Assistant OS 文件访问](https://www.home-assistant.io/common-tasks/os/#configuring-access-to-files)
   - **Home Assistant Container** 在宿主机上找到映射到容器 `/config` 的目录或卷，把文件放进该挂载的 `custom_components`，并确认容器可读取。 [Home Assistant Container 安装说明](https://www.home-assistant.io/installation/linux/#install-home-assistant-container)

## 检查目录并重启

安装后，`manifest.json` 应直接位于下方路径。找不到文件时检查是否多嵌套了一层解压目录或 `custom_components`。如果 Marketplace 或 HACS 未写入新目录，先核对仓库来源和版本。从 v2.0.0 迁移时，可保留旧备份并改用手动 ZIP。

```text
/config/custom_components/csg_power_grid_plus/manifest.json
```

打开 `manifest.json`，核对 `domain` 为 `csg_power_grid_plus`、`version` 为 `2.1.0`，`name` 为 `CSG Power Grid Plus (南方电网用电统计增强版)`。同级目录应有 `__init__.py` 和 `config_flow.py`。

在 **设置 → 系统** 的电源菜单选择 **重启 Home Assistant**，等待界面恢复。无法用界面操作时，Home Assistant OS 可运行 `ha core restart`。Container 可在宿主机运行 `docker restart homeassistant`，将 `homeassistant` 换成实际容器名。 [Home Assistant 重启说明](https://www.home-assistant.io/common-tasks/general/restarting/#restarting-home-assistant)

## 登录和可选导入

1. 在 **设置 → 设备与服务 → 集成 → 添加集成**，选 **CSG Power Grid Plus (南方电网用电统计增强版)**。首次安装和从旧域迁移都需要在增强版重新登录。要导入旧设置，请使用旧条目的同一个南网账号。
2. 选择可用的登录方式。短信登录输入账号绑定的 11 位手机号及收到的 6 位验证码，短信加密码额外要求输入南网账号密码。也可用南网 App、微信或支付宝扫码，在手机确认后回 Home Assistant 提交。二维码过期时开启 **刷新二维码**、提交并扫新码。
3. 登录后，如果恰好有一条已停用、含缴费号并且账号匹配的旧条目，会出现 **从旧版迁移**。**导入缴费号和更新间隔** 默认未勾选。要导入时勾选并提交。增强版向南网验证，只有所有旧缴费号仍绑定在该账号下，且均未加入增强版的其他条目，才会一起导入。有效的旧更新间隔一并沿用，否则使用默认值。
4. 没有迁移页、导入条件不满足或希望从头设置时，可以创建空条目。若停留在迁移页，取消勾选后提交，再手动添加缴费号。新条目会显示 **CSG Plus** 和脱敏尾号。增强版的会话凭据由这次新登录取得。旧条目、设备、实体、缓存和历史留在旧版。
5. 核对新条目的缴费号、更新间隔、各设备的 **南网数据状态** 和 **最近成功查询**。在实体页面或 **开发者工具 → 状态** 中查看实际 `entity_id`，按缴费号逐一核对，再手动调整仪表盘、自动化、模板、脚本和能源配置里的旧引用。新旧实体和历史各自独立，旧缓存和历史请随旧版备份保留。 [传感器与仪表盘](usage.zh-Hans.md)

## 添加缴费号和调整更新间隔

1. 在 **设置 → 设备与服务 → 集成 → CSG Power Grid Plus** 对应条目点 **配置** 或齿轮图标。
2. 选 **添加已绑定的缴费号**，从列表选择一个并提交。每个缴费号对应一个设备，添加后集成会重新加载。其他缴费号重复操作，已加到增强版任一条目的缴费号不会出现在候选列表。
3. 回到设备核对传感器。刚安装时可能需要等首次查询，数据发布时间由南网决定。
4. 要调频，打开 **配置 → 参数设置 → 更新间隔（秒）**。默认 **14,400 秒（4 小时）**，最低 **60 秒**。限流或连接异常会影响下次查询时间。 [传感器和数据状态说明](usage.zh-Hans.md)

## 重新授权和升级 Plus

- **重新授权**时，在 **设置 → 系统 → 修复** 或 **设备与服务** 打开相应提示。使用该条目原先登录的南网账号，可选择支持的任一方式。校验成功后，原 Plus 条目会更新会话并重新加载，继续使用已有缴费号和实体绑定。
- **Plus 版本之间升级**时，先检查目标版本要求和版本记录并备份，再通过原来管理 Plus 的来源更新。手动安装应校验目标发布包，再用完整的新版 `csg_power_grid_plus` 文件夹替换当前 Plus 目录。重启后核对清单版本、缴费号、实体和自动化。从旧域切换请走[旧版迁移](#从旧版迁移)。

## 回滚到旧版

1. 备份当前配置和历史，确认这个仓库的自动更新仍暂停。在 **设置 → 设备与服务** 停用并保留 Plus 条目。若需要移出 Plus 代码，把 `custom_components/csg_power_grid_plus` 移出 `custom_components`。保留配置时避开 Marketplace 的 **删除并卸载**。
2. 把原始备份中的整个 `china_southern_power_grid_stat` 目录恢复到原路径，或从原安装来源取回先前使用的确切版本。此仓库的旧发布为 [v2.0.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.0.0)，CubicPill 原版从上游获取。核对清单版本，只放入一份旧代码。
3. 重启 Home Assistant，再启用原有旧条目。核对缴费号、设备、实体和历史。从预先记录的旧实体 ID 恢复已改过的引用，实际检查相关自动化或仪表盘。旧会话过期时，使用已恢复版本支持的方式登录。
4. 要同时恢复配置、缓存或历史记录，从安装前的 Home Assistant 备份选择相应内容。恢复会使所选数据回到备份时的状态。外部 Recorder 数据库的历史从单独保存的数据库备份恢复。 [Home Assistant 备份恢复](https://www.home-assistant.io/common-tasks/general/backups/#restoring-a-backup)

## 常见问题

| 现象 | 如何检查 |
| --- | --- |
| 搜不到 Plus | 核对仓库、清单路径和版本，确认已重启，再查看 **设置 → 系统 → 日志**。 |
| 登录后没有迁移页 | 检查是否恰好一条旧条目已停用、包含缴费号且与登录账号匹配。也可以直接配置新条目。 |
| 导入时缴费号核对失败 | 到南网 App 核对所有旧缴费号仍与原账号绑定，检查增强版是否已添加某个缴费号。取消导入后可继续手动配置。 |
| 收不到短信或扫码后仍待确认 | 核对手机号和登录方式。验证码过期时重新发起登录。扫码后先在手机确认再回 Home Assistant 提交，过期则刷新二维码。 |
| 已添加缴费号但没有读数 | 检查 Home Assistant 的网络、设备的 **南网数据状态** 和读数日期，等待首次查询和数据发布。 |

反馈时请提供版本、安装方式及脱敏报错。去掉手机号、缴费号、户名、地址、用电明细、密码、验证码、登录二维码及会话令牌。 [反馈问题](https://github.com/pangweili123/ha-csg-power-grid/issues)
