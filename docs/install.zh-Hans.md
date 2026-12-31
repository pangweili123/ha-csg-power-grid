# 安装南方电网用电统计 2.0

[项目首页](../README.md) · [English](install.en.md) · [使用指南](usage.zh-Hans.md)

## 安装前

- Home Assistant Core 版本须为 **2026.2.3 或更高**。在 **设置 → 关于** 查看版本。本指南适用于 Home Assistant OS 和 Home Assistant Container。
- 准备一个南方电网登录账号，并在南网官方渠道确认该账号已绑定要查看的缴费号。安装和配置需要 Home Assistant 管理员权限。查询用电数据时，Home Assistant 需要能连接南方电网服务。
- 2.0.0 基于 [CubicPill/china_southern_power_grid_stat v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/releases/tag/v1.2.0)，沿用集成域 `china_southern_power_grid_stat`。两者共用同一个安装目录。在同一个 Home Assistant 实例中只保留一个版本。

### 先备份

1. 在 Home Assistant 打开 **设置 → 系统 → 备份**，点 **立即备份 → 手动备份**，勾选 **Home Assistant 设置**。如果希望回滚时也能恢复传感器历史和能源面板数据，选中 **历史记录**。使用外部记录数据库时，请另行备份该数据库。 [Home Assistant 备份指南](https://www.home-assistant.io/common-tasks/general/backups/)
2. 等待备份完成，从备份列表下载到另一台设备或独立存储。若备份加密，妥善保存对应的备份应急恢复包。
3. 如果已装原版或其他同域版本，再单独备份整个 `custom_components/china_southern_power_grid_stat` 目录到配置目录之外，并记下当前版本和安装来源。这样可以先尝试只回滚集成代码，保留当前 Home Assistant 配置。 [Home Assistant OS 文件访问](https://www.home-assistant.io/common-tasks/os/#configuring-access-to-files) · [Home Assistant Container 配置目录](https://www.home-assistant.io/docs/configuration/)

### 已安装原版时

保留 **设置 → 设备与服务** 中现有的南方电网集成条目，以及 Home Assistant 的 `.storage` 目录。删除集成条目可能清除关联配置，卸载 HACS 下载的代码与删除 Home Assistant 集成条目是两项独立操作。

- 原版由 HACS 安装时，打开 **HACS** 中的原版集成，核对其仓库为 `CubicPill/china_southern_power_grid_stat`，用仓库页面菜单的 **移除（Remove）** 卸载该仓库下载的文件。默认目录中的原版以后仍可能出现在搜索结果里。 [HACS 仓库管理](https://www.hacs.xyz/docs/use/repositories/dashboard/#removing-a-repository)
- 原版为手动安装时，把旧集成目录移到 `custom_components` 外。检查目标目录已经空出，再完成下面一种安装方式，最后重启 Home Assistant。直接把新旧文件混合在同一个目录里容易留下旧代码。

## 方式一　通过 HACS 安装

Home Assistant OS 和 Container 在装好 HACS 后均可使用以下步骤。尚未配置 HACS 的用户可按官方说明安装并完成初始配置，也可以直接使用下面的手动安装方式。 [下载 HACS](https://www.hacs.xyz/docs/use/download/download/) · [HACS 初始配置](https://www.hacs.xyz/docs/use/configuration/basic/)

1. 打开侧栏 **HACS**，在右上角 **⋮** 菜单中选择 **自定义存储库（Custom repositories）**。 [HACS 自定义存储库说明](https://www.hacs.xyz/docs/faq/custom_repositories/)
2. 输入仓库地址 `https://github.com/pangweili123/ha-csg-power-grid`，类型选择 **集成（Integration）**，然后添加。
3. 在 HACS 搜索 **南方电网用电统计 2.0 · CSG Power Grid**。打开结果并检查 GitHub 链接，确认仓库所有者和名称为 `pangweili123/ha-csg-power-grid`，再下载。原版可能也会出现在结果中。
4. 下载时确认版本为 **v2.0.0**。若默认显示其他版本，通过版本选择器选中 **v2.0.0**。若已下载，使用该仓库的 **重新下载（Redownload）**。 [HACS 版本选择说明](https://www.hacs.xyz/docs/use/repositories/dashboard/#downloading-a-specific-version-of-a-repository)
5. 按下文检查安装目录并重启 Home Assistant。 [HACS 集成目录说明](https://www.hacs.xyz/docs/use/repositories/type/integration/#integrations-previously-called-custom-components-download-location)

## 方式二　手动安装

1. 打开 [v2.0.0 发布页](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.0.0)，在 **Assets** 下载 `china_southern_power_grid_stat-2.0.0.zip` 和 `SHA256SUMS.txt`。选择发布者上传的集成包，跳过 GitHub 自动生成的 **Source code** 压缩包。
2. 解压前计算 ZIP 的 SHA-256，并与 `SHA256SUMS.txt` 中同名文件的校验值逐位比较，十六进制字母大小写等价。校验值相符后再解压。校验不符时，从同一发布页重新下载。可在下载目录使用与你的电脑匹配的命令。

   **Windows PowerShell**

   ```powershell
   Get-FileHash -Algorithm SHA256 -LiteralPath './china_southern_power_grid_stat-2.0.0.zip'
   ```

   **Linux**

   ```sh
   sha256sum china_southern_power_grid_stat-2.0.0.zip
   ```

   **macOS**

   ```sh
   shasum -a 256 china_southern_power_grid_stat-2.0.0.zip
   ```

3. 在临时文件夹中解压。在解压结果内找到 `custom_components/china_southern_power_grid_stat`。复制整个 `china_southern_power_grid_stat` 目录到 Home Assistant 的 `custom_components` 中。目录不存在时，先在与 `configuration.yaml` 同级的位置创建 `custom_components`。
   - **Home Assistant OS** 可以用 Samba share 等文件访问方式。打开包含 `configuration.yaml` 的共享目录，通常是 Samba 的 `config` 共享。Home Assistant 内部将配置目录识别为 `/config`，File editor 等应用可能显示为 `/homeassistant`。 [Home Assistant OS 文件访问](https://www.home-assistant.io/common-tasks/os/#configuring-access-to-files)
   - **Home Assistant Container** 在宿主机上找到映射到容器 `/config` 的持久化目录或卷。把文件放进该挂载中的 `custom_components`，并确认容器进程可读取。 [Home Assistant Container 安装说明](https://www.home-assistant.io/installation/linux/#install-home-assistant-container)

## 检查文件并重启

安装后，`manifest.json` 必须直接位于以下路径，不能夹着 ZIP 解压生成的额外目录，也不能多一层 `custom_components`。

```text
/config/custom_components/china_southern_power_grid_stat/manifest.json
```

打开 `manifest.json`，确认 `domain` 是 `china_southern_power_grid_stat`，`version` 是 `2.0.0`，`name` 是 `China Southern Power Grid Statistics (南方电网用电统计 2.0)`。同级目录应包含 `__init__.py` 和 `config_flow.py`。

在 **设置 → 系统** 的右上角电源菜单选择 **重启 Home Assistant**。无法使用界面时，Home Assistant OS 可运行 `ha core restart`。Container 可在宿主机运行 `docker restart homeassistant`，把 `homeassistant` 替换为实际容器名。等待 Home Assistant 恢复访问后继续。 [Home Assistant 重启说明](https://www.home-assistant.io/common-tasks/general/restarting/#restarting-home-assistant)

## 登录南方电网

1. 首次安装时，打开 **设置 → 设备与服务 → 集成 → 添加集成**，搜索并选择 **China Southern Power Grid Statistics (南方电网用电统计 2.0)**。通过界面配置即可。
2. 在 **选择登录方式** 中完成任意一种登录。
   - **短信验证码登录**。输入南方电网账号绑定的 11 位手机号，提交后输入收到的 6 位短信验证码。
   - **短信验证码和密码登录**。输入手机号及南网账号的 8 到 16 位密码，提交后输入收到的 6 位短信验证码。
   - **南网 APP、微信或支付宝扫码登录**。选择对应方式，用相应的手机应用扫页面上的二维码，并在手机上确认。回到 Home Assistant，保持 **刷新二维码** 关闭，提交表单检查扫码结果。二维码过期时，打开 **刷新二维码** 并提交以生成新码，然后用新码重试。
3. 登录成功后，**设备与服务** 会显示该账号的配置条目。首次创建的条目需要再添加缴费号。由旧版升级时，先打开原有条目，核对已有设备和实体。若系统提示登录过期，按下文重新授权即可。

## 添加缴费号和调整更新间隔

1. 在 **设置 → 设备与服务 → 集成** 打开南方电网集成，点对应登录账号条目的 **配置** 或齿轮图标。
2. 选择 **添加已绑定的缴费号**，从列表里选择一个缴费号并提交。每个缴费号对应一个设备，添加后集成会重新加载。要添加多个缴费号，为每个缴费号重复此步骤。已添加到任意南方电网配置条目的缴费号会从候选列表中排除。
3. 回到条目查看设备和传感器。用电和费用以南网已发布数据为准，初次查询和部分数据的发布可能需要等待。
4. 要改查询频率，再打开 **配置 → 参数设置**，填写 **更新间隔（秒）**。新条目默认 **14,400 秒（4 小时）**，允许的最小输入为 **60 秒**。遇到南网限流或连接异常时，实际查询时间可能与该设置不同。 [传感器和数据状态说明](usage.zh-Hans.md)

## 重新授权与更新

- **重新授权**。在 **设置 → 系统 → 修复** 或 **设备与服务** 中打开 Home Assistant 提示的重新登录流程，使用该条目原先绑定的南网账号。可以选择支持的任一登录方式。成功后会更新原条目的会话并重新加载，已有缴费号仍属于同一个条目。用另一个南网账号登录会被拒绝。
- **更新集成**。先查看目标版本要求并按上文备份。HACS 用户在 `pangweili123/ha-csg-power-grid` 的仓库页面更新。手动安装的用户从同一仓库的目标版本发布页下载并校验发布包，然后用新目录替换整份旧代码。完成后重启，确认版本和已有设备。

## 回滚并保留配置条目

1. 先保留一次当前备份。若 2.0 由 HACS 安装，在 HACS 中移除其下载文件，再切换到原版或上一版本。手动安装时，把当前集成目录移出 `custom_components`。保留 Home Assistant 中原有的集成配置条目。
2. 将更新前保存的整个集成目录放回原路径，或者通过原来使用的 HACS 仓库重新下载确切的旧版本。检查只存在一份 `china_southern_power_grid_stat`，再重启 Home Assistant。
3. 核对原条目、缴费号、实体和自动化是否正常。文件回滚只能恢复代码。若旧版无法读取当前配置，可按需使用安装前的备份恢复 Home Assistant 设置。所选内容会回到备份时的状态。若南网已使旧会话失效，还需按恢复后的版本支持的方式重新登录。 [Home Assistant 备份恢复](https://www.home-assistant.io/common-tasks/general/backups/#restoring-a-backup)

## 常见问题

| 现象 | 如何检查 |
| --- | --- |
| HACS 找不到 2.0 或显示原版 | 确认已添加自定义存储库，类型为 **集成**，仓库为 `pangweili123/ha-csg-power-grid`。通过仓库菜单更新信息，再尝试下载。 |
| **添加集成** 搜不到南方电网 | 确认成功完成普通重启，刷新浏览器，再核对 `manifest.json` 的位置和版本。查看 **设置 → 系统 → 日志** 是否有加载或依赖错误。 |
| 收不到短信或提示登录信息无效 | 核对手机号、验证码和登录方式。验证码过期后重新发起登录。也可以改用可用的扫码方式。 |
| 扫码后仍提示未确认 | 在对应手机应用中确认登录，再回 Home Assistant 提交。遇到过期提示时刷新并扫新码。 |
| 无法连接南方电网 | 确认 Home Assistant 所在设备能访问南网服务。若服务暂时异常，稍后再试。 |
| 登录成功，但没有设备或可添加的缴费号 | 确认官方渠道下该账号已绑定缴费号。查看该缴费号是否已加入同一实例中的任何南方电网条目。 |
| 已添加缴费号，但读数未知或暂不可用 | 查看设备内的 **南网数据状态** 和数据日期，等待查询及南网发布数据。遇到重新登录提示时，完成原账号重新授权。 |

提交问题时请提供 Home Assistant 版本、集成版本、安装方式和已脱敏的报错。提交前去掉手机号、缴费号、户名、地址、密码、验证码、二维码链接及会话令牌。 [反馈问题](https://github.com/pangweili123/ha-csg-power-grid/issues)
