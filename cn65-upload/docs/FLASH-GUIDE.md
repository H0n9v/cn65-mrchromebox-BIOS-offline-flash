# CN65 刷 BIOS 操作清单 · 2612.0 全离线版

华硕 CN65 / Chromebox 3（TEEMO / fizz）｜ 2609.3 → 2612.0（2026-12-20）｜ 单 U 盘，全程不联网。

## 与联网版清单的关键区别

旧流程要求 `sudo apt update && sudo apt install -y curl`、插网线、用 Ventoy 双 U 盘。**这次全部不要做**：

- Ubuntu 26.04.1 Desktop Live 不带 curl（只有 wget 1.25.0），离线执行 `apt update` 必然失败
- `offline-flash.sh` 已自动处理 curl 探测
- 离线包就在 Ubuntu Live U 盘的第 4 分区，不需要第二块 U 盘
- OpenCore 的 `DisableSecurityPolicy=True` 此前已改好，无需 WinPE / DiskGenius 步骤

## 0. 资产核对

| 项目 | 值 |
|---|---|
| 目标固件 | `coreboot_edk2-fizz-mrchromebox_20261220.rom` |
| 固件 SHA1 | `d7754b12b37ec6fbb705ed8e0d5f24dc8aeb7337` |
| 当前固件 | 2609.3，SHA1 `e4ad24a525be412c81462e3e5f3688737df7cde5`（可回滚） |
| U 盘分区 4 | `CN65OFFLINE`，FAT32，25.2 GB，内含 `cn65-offline/` |

## 1. 启动 Ubuntu Live

1. U 盘插 CN65，开机按 `ESC` 进 edk2 Boot Manager
2. **先关 Secure Boot**（不开的话脚本会拒绝运行 flashrom）
3. 选 USB 启动，进 Ubuntu 菜单选 **Try Ubuntu**（试用，不安装、不碰硬盘）

## 2. 启动刷机

```bash
cd /media/ubuntu/CN65OFFLINE/cn65-offline
sha1sum -c rom.sha1
bash offline-flash.sh
```

若 `cd` 失败，先 `ls /media/ubuntu/` 看实际挂载名。脚本会自动把 flashrom / cbfstool / gbb_utility 解压到 `/tmp` 并校验 ROM 存在。

## 3. 菜单操作

1. `Git repository detected. Use local sources? [y/N]` → **y**
2. 主菜单选 **4) Flash Custom Firmware** → **1) Flash from local filesystem**
   - **不要选 1) Install/Update UEFI (Full ROM)**，那一项会去 CDN 下载固件
3. 输入 ROM 路径：

```
/media/ubuntu/CN65OFFLINE/cn65-offline/coreboot_edk2-fizz-mrchromebox_20261220.rom
```

4. 脚本先备份当前固件。**备份存到 `/media/ubuntu/CN65OFFLINE/`，刷完另拷一份到安全位置**
5. 确认刷写，等 1~5 分钟，**全程别断电、别关机**，成功后选 Reboot

脚本自动保留序列号、HWID、网卡 MAC、VPD、MRC 缓存与 SMMSTORE。

## 4. 刷完验证

- 首次开机黑屏近 1 分钟属正常，别打断；超过 2 分钟再按 `Refresh + Power` 硬复位
- 应直接进 macOS 14.8.9 + OpenCore
- 进兔子 Setup（开机按 `ESC`）复查 **Secure Boot 仍为 Disabled**（2612.0 启用了 TPM 2.0 / measured boot）
- OpenCore 的 `DisableSecurityPolicy=True` 不用动

刷机成功后的 Firmware Setup 参考图（左上角固件版本应为 `MrChromebox-2612.0 2026-12-20`）：

![CN65 2612.0 Firmware Setup](../screenshots/BIOS-2612.0-setup.png)

## 5. 救回与回滚

**刷写中报错绝对不要关机或断电**，留在脚本菜单里选恢复/回滚选项。

如果只是 OpenCore 引导问题（例如 `HfsPlus.efi: Invalid Parameter`），在 Ubuntu Live 里挂载内置盘约 200 MB 的 FAT32 EFI 分区，用此前备份的修正版 `config.plist`（`DisableSecurityPolicy=True`）覆盖 `EFI/OC/config.plist`：

```bash
lsblk
sudo mkdir -p /mnt/efi
sudo mount /dev/sdX1 /mnt/efi
sudo cp /path/to/config.plist /mnt/efi/EFI/OC/config.plist
sudo reboot
```

若要回滚固件到 2609.3：先把 `coreboot_edk2-fizz-mrchromebox_20261027.rom` 拷到 `CN65OFFLINE` 分区，再用本 U 盘启动运行 `bash offline-flash.sh`，在「Flash from local filesystem」时指定该 ROM 路径。**不能靠 cp 文件到 EFI 分区回滚固件。**
