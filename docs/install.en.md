# Install CSG Power Grid Plus

[Project home](../README.en.md) · [简体中文](install.zh-Hans.md) · [Usage guide](usage.en.md)

## Before you install

- You need **Home Assistant Core 2026.2.3 or later** and administrator access. Check the version in **Settings → About**. This guide covers Home Assistant OS and Container.
- Check in the official China Southern Power Grid (CSG) app or service that the billing accounts you want to monitor are linked to your login. Home Assistant needs access to CSG services.
- Plus v2.1.0 uses `csg_power_grid_plus`. This repository's v2.0.0 and [CubicPill's original v1.2.0](https://github.com/CubicPill/china_southern_power_grid_stat/releases/tag/v1.2.0) both use the old `china_southern_power_grid_stat` domain. If you installed either old version, prepare for migration first. First-time users can go straight to an installation method.

## Migrate from a legacy version

1. In **Settings → System → Backups**, create a manual backup. Include **Home Assistant settings** for the configuration, entity registry, and local cache. Select **History** to keep sensor history and Energy statistics. Back up your Recorder database separately if it runs externally. Download the backup to independent storage and save the emergency kit if it is encrypted. [Home Assistant backup guide](https://www.home-assistant.io/common-tasks/general/backups/)
2. Record the old version and installation source, and the old entity IDs used by dashboards, templates, automations, scripts, and Energy configuration. Pause automations or scheduled jobs that install updates for this repository. The Marketplace may already track the repository if you upgraded Home Assistant from HACS. [Coming from HACS](https://www.home-assistant.io/integrations/marketplace/#coming-from-hacs)
3. Go to **Settings → Devices & services → Integrations**, open the old integration, and select **Disable** from the entry's **⋮** menu. Repeat for each old entry you plan to migrate. Keep the old entries and `.storage` for import and rollback. Avoid the entry's **Delete** action and the Marketplace's **Delete and uninstall** action.
4. Move the whole `custom_components/china_southern_power_grid_stat` folder outside `custom_components` and keep a restorable copy. Install Plus only in the new `custom_components/csg_power_grid_plus` folder. Never overwrite the legacy folder.
5. If HACS or the Marketplace was tracking **v2.0.0** from this repository, it may still use the old installation status or location. Prefer the [manual ZIP](#manual-installation) in a clean folder. Keep automatic updates paused for this repository and avoid a second copy installed through HACS or the Marketplace. After downloading, verify the new folder, restart Home Assistant, and proceed to sign-in and optional import.

## Marketplace or HACS installation

Use the same URL for either method. You can also [open the repository through My Home Assistant](https://my.home-assistant.io/redirect/hacs_repository/?owner=pangweili123&repository=ha-csg-power-grid&category=integration).

```text
https://github.com/pangweili123/ha-csg-power-grid
```

### Home Assistant 2026.11 and later

1. Go to **Settings → Marketplace** and select **Add from link**. Connect GitHub if asked, paste the URL above, and add it. Select **Integration** if asked for the type.
2. Check that the source is `pangweili123/ha-csg-power-grid` and the display name is **南方电网用电统计增强版 · CSG Power Grid Plus**. Install **v2.1.0**. If the page shows another version by default, select **Install another version** from the repository page's **⋮** menu. [Home Assistant Marketplace guide](https://www.home-assistant.io/integrations/marketplace/#custom-repositories)
3. Verify the folder and restart as described below.

### Home Assistant 2026.2.3 through 2026.10

1. Open **HACS → ⋮ → Custom repositories**. If you have yet to set up HACS, use the ZIP or first install and configure HACS. [Download HACS](https://www.hacs.xyz/docs/use/download/download/) · [Initial HACS configuration](https://www.hacs.xyz/docs/use/configuration/basic/)
2. Enter the repository URL, choose **Integration**, and add it. Open **南方电网用电统计增强版 · CSG Power Grid Plus**, verify its GitHub source, and download **v2.1.0**. Use the version picker if HACS offers a different version by default. If HACS already downloaded this repository's v2.0.0, follow the migration steps above first. [Custom repositories](https://www.hacs.xyz/docs/faq/custom_repositories/) · [Choose a version in HACS](https://www.hacs.xyz/docs/use/repositories/dashboard/#downloading-a-specific-version-of-a-repository)
3. Verify the folder and restart as described below.

## Manual installation

1. Open the [v2.1.0 release](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.1.0) and download `csg_power_grid_plus-2.1.0.zip` and `SHA256SUMS.txt` from **Assets**. Use the uploaded integration ZIP and skip GitHub's generated **Source code** archives.
2. Run the command for your system in the download directory. Compare the ZIP's SHA-256 hash with the value for that filename in `SHA256SUMS.txt`. Uppercase and lowercase letters are equivalent. Extract the ZIP once the values match. Download the files again if they differ.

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

3. Extract the ZIP to a temporary directory. Find `custom_components/csg_power_grid_plus` and copy the whole `csg_power_grid_plus` folder into Home Assistant's `custom_components`. Use a clean destination for a first install. If you need to create `custom_components`, put it alongside `configuration.yaml`.
   - **Home Assistant OS** can use Samba share or another supported method. Open the share with `configuration.yaml`, usually Samba's `config` share. Home Assistant uses `/config`. Apps such as File editor may show it as `/homeassistant`. [Home Assistant OS file access](https://www.home-assistant.io/common-tasks/os/#configuring-access-to-files)
   - **Home Assistant Container** users should locate the host folder or volume mounted at `/config`. Put the files in `custom_components` in that mount and verify that the container can read them. [Home Assistant Container installation](https://www.home-assistant.io/installation/linux/#install-home-assistant-container)

## Verify the folder and restart

Check that `manifest.json` is at the exact path below. If it is missing, check for an extra extraction folder or `custom_components` level. If the Marketplace or HACS did not write the new folder, check the repository and version. When migrating from v2.0.0, keep the legacy backup and use the manual ZIP if needed.

```text
/config/custom_components/csg_power_grid_plus/manifest.json
```

Open `manifest.json` and confirm that `domain` is `csg_power_grid_plus`, `version` is `2.1.0`, and `name` is `CSG Power Grid Plus (南方电网用电统计增强版)`. The folder should also contain `__init__.py` and `config_flow.py`.

Go to **Settings → System**, open the power menu, and select **Restart Home Assistant**. Wait for Home Assistant to become reachable. If the UI is unavailable, use `ha core restart` on Home Assistant OS. For Container, run `docker restart homeassistant` on the host, substituting your container name. [Home Assistant restart guide](https://www.home-assistant.io/common-tasks/general/restarting/#restarting-home-assistant)

## Sign in and optionally import settings

1. Go to **Settings → Devices & services → Integrations → Add integration** and select **CSG Power Grid Plus (南方电网用电统计增强版)**. Plus requires a fresh sign-in, including when coming from a legacy version. To import settings, use the same CSG login as the old entry.
2. Choose an available sign-in method. SMS sign-in asks for the 11-digit mobile number linked to your account and the six-digit verification code. SMS with password also asks for your CSG password. For QR login, choose the CSG app, WeChat, or Alipay. Confirm on the phone and submit in Home Assistant. If the code expires, turn on **Refresh QR code**, submit, and scan the new code.
3. If exactly one disabled legacy entry with billing accounts matches the login, the **Migrate from the previous integration** screen appears. **Import billing accounts and update interval** starts unchecked. To import, check it and submit. Plus checks current links with CSG and imports only if every old billing account is still linked to that login and none is already in another Plus entry. It carries over a valid update interval. An invalid or missing interval uses the default.
4. If import is unavailable or you prefer to start fresh, create an empty Plus entry. If the migration screen is open, leave import unchecked and submit, then add accounts manually. The new entry shows **CSG Plus** with a masked suffix. Credentials come from the fresh Plus sign-in. The old entry, devices, entities, cache, and history stay with the legacy setup.
5. Verify the billing accounts and update interval. Check **南网数据状态** (CSG data status) and **最近成功查询** (last successful query) for each device. Find each actual `entity_id` in the entity page or **Developer tools → States**. Match devices by billing account, then update references manually in dashboards, automations, templates, scripts, and Energy configuration. Keep legacy cache and history with the pre-migration backup. [Sensors and dashboard setup](usage.en.md)

## Add billing accounts and adjust the update interval

1. Go to **Settings → Devices & services → Integrations → CSG Power Grid Plus** and select **Configure** or the gear icon for the relevant entry.
2. Choose **添加已绑定的缴费号** (Add a linked billing account), select an account, and submit. Each account creates a device and Plus reloads. Repeat for additional accounts. Accounts already present in any Plus entry are excluded from the choices.
3. Check the sensors on the device page. The first query may take time. Readings become available as CSG publishes them.
4. Open **Configure → 参数设置** (Settings) and edit **更新间隔（秒）** (Update interval in seconds). The default is **14,400 seconds (4 hours)** and the minimum is **60 seconds**. Rate limits or network issues can change the time of the next query. [Sensors and data status](usage.en.md)

## Reauthenticate and upgrade Plus

- **Reauthenticate**. Open the prompt under **Settings → System → Repairs** or **Devices & services**. Sign in using the same CSG account as the current Plus entry and any supported method. After verification, Plus updates the session and reloads the entry with its billing accounts and entity bindings.
- **Upgrade between Plus versions**. Check the target release notes and requirements and back up first. Use the installation source already managing Plus. For a manual installation, verify the target ZIP and replace the whole `csg_power_grid_plus` folder with the verified new folder. Restart and verify the manifest version, devices, entities, and automations. To move from `china_southern_power_grid_stat`, follow the [legacy migration process](#migrate-from-a-legacy-version).

## Roll back to the old version

1. Back up the current configuration and history. Confirm that automatic updates for this repository are still paused. In **Settings → Devices & services**, disable and keep the Plus entry. If you need to set aside the Plus code, move `custom_components/csg_power_grid_plus` outside `custom_components`. Avoid the Marketplace's **Delete and uninstall** action when keeping the entry.
2. Restore the whole `china_southern_power_grid_stat` folder from your original file backup or retrieve the exact version you previously used from its original source. This repository's legacy release is [v2.0.0](https://github.com/pangweili123/ha-csg-power-grid/releases/tag/v2.0.0). CubicPill's integration uses its own release source. Check the restored manifest and keep one copy of the old folder.
3. Restart Home Assistant, then enable the original entry. Check the legacy billing accounts, devices, entities, and history. Revert any changed references to the original recorded IDs and test the affected workflow. If the old CSG session has expired, sign in with a supported method in the restored version.
4. To restore settings, cache, or history along with the code, select the relevant parts of the pre-installation Home Assistant backup. The selected data returns to the time of the backup. Restore history in an external Recorder database from your separate database backup. [Restore a Home Assistant backup](https://www.home-assistant.io/common-tasks/general/backups/#restoring-a-backup)

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| You cannot find Plus | Check the repository, manifest path, and version. Verify that Home Assistant restarted and check **Settings → System → Logs** for loading errors. |
| The migration screen did not appear after sign-in | Check that exactly one disabled old entry has billing accounts and matches the same CSG login. You can also create a fresh Plus entry. |
| Import cannot verify the billing accounts | Check in the CSG app that all old billing accounts are still linked. Verify that the accounts are not already in Plus. Leave import unchecked to add accounts manually. |
| The SMS never arrives or the QR code still needs confirmation | Verify the number and sign-in method. Restart the flow if the SMS code expires. For QR sign-in, confirm on the phone and submit in Home Assistant. Refresh an expired QR code. |
| A billing account is present but has no readings | Check the Home Assistant connection, the device's **南网数据状态** (CSG data status), and the reading dates. Allow time for the first query and for CSG to publish the data. |

When reporting an issue, share Home Assistant and integration versions, the installation method, and a redacted error. Remove phone numbers, billing account numbers, names, addresses, readings, passwords, verification codes, login QR codes, and session tokens. [Report an issue](https://github.com/pangweili123/ha-csg-power-grid/issues)
