# CN65 / Chromebox 3 · MrChromebox 2612.0 全离线刷机手册

ASUS Chromebox 3（**CN65** / HWID `TEEMO*` / coreboot 板名 `fizz`）从 **MrChromebox-2609.3** 升级到 **MrChromebox-2612.0** 的完整实战记录、全离线刷机脚本与校验数据。

目标场景：机器已运行 macOS + OpenCore，无法直接运行官方刷机脚本，且刷机环境**不能联网**。

## 速查

| 项目 | 值 |
|---|---|
| 设备 | ASUS Chromebox 3 CN65，Intel i7-8550U / UHD 620（Kaby Lake） |
| 官方设备库映射 | `["TEEMO*"]="ASUS Chromebox 3 [CN65]\|KBL\|fizz\|isCbox\|"` |
| 固件 | `cn65-upload/firmware/coreboot_edk2-fizz-mrchromebox_20261220.rom`（16 MB，MrChromebox-2612.0，2026-12-20，本仓库附带；完整离线环境见 `cn65-upload/cn65-offline/`） |
| 固件 SHA1 | `d7754b12b37ec6fbb705ed8e0d5f24dc8aeb7337` |
| 自定义开机 Logo | `cn65-upload/logos/AppleLogo.bmp`、`cn65-upload/logos/RMLogo.bmp`（640×480×24 BMP3，921,654 B）；刷完 BIOS 后在 **Boot Splash Settings** 内直接导入，见 [docs/CUSTOM-LOGO.md](cn65-upload/docs/CUSTOM-LOGO.md) |
| 刷机成功参考图 | [screenshots/BIOS-2612.0-setup.png](cn65-upload/screenshots/BIOS-2612.0-setup.png)（2048×1536，edk2 Firmware Setup 实机界面） |
| 上一版（可回滚） | `coreboot_edk2-fizz-mrchromebox_20261027.rom`，SHA1 `e4ad24a525be412c81462e3e5f3688737df7cde5` |
| Live 系统 | Ubuntu 26.04.1 LTS Desktop amd64，SHA256 `601e30fbf5d97759367c632e2c33630665039b7e2158fd068403da3ccf1bda1f` |
| 官方下载 | https://www.mrchromebox.tech/ · https://docs.mrchromebox.tech/ |

## 为什么是「全离线」

官方 Firmware Utility Script 只能在 ChromeOS 或 Linux 下运行，macOS / Windows / WSL / ChromeOS penguin 容器都不行。在线流程需要在 Live 系统里 `apt install curl`、从 GitHub 拉 6 个脚本、从 CDN 拉固件——这三步在受限网络下都会失败。

本方案把三处联网点全部拆掉：

1. 把官方 6 个脚本放在同一目录并建空 `.git/`，触发 `Use local sources? [y/N]` → `y`（Git 无法提交嵌套 `.git`，`offline-flash.sh` 会自动 `mkdir -p .git`）
2. 预置 `/tmp/flashrom`、`/tmp/cbfstool`、`/tmp/gbb_utility`（官方静态工具），跳过工具下载
3. 菜单选 `4) Flash Custom Firmware → 1) Flash from local filesystem`，指定本地 ROM，而不是 `1) Install/Update UEFI (Full ROM)`

另外，Ubuntu 26.04.1 Desktop Live **默认不带 curl**（官方 manifest 只有 wget 1.25.0）。`firmware-util.sh` 第 57 行仍会无条件调用一次 curl 探测官网，因此 `cn65-upload/cn65-offline/offline-flash.sh` 在检测到系统无 curl 时，于 `/tmp/offline-bin/curl` 安装一个静默占位程序并返回 22，避免 `curl: command not found`，同时阻止任何意外联网下载。占位程序必须放 `/tmp` 而非 FAT32 U 盘——vfat 的 `showexec` 会让无扩展名文件不可执行。

**不要执行 `sudo apt update` 或 `sudo apt install -y curl`。** 离线时必然失败。

## 快速开始

单 U 盘布局：分区 1–3 为 Ubuntu 26.04.1 Live ISO（含 EFI ESP），分区 4 为 FAT32 卷标 `CN65OFFLINE`，存放 `cn65-offline/`。

仓库内的**完整离线运行环境**在 [`cn65-upload/cn65-offline/`](cn65-upload/cn65-offline/)（官方 6 个脚本、3 个静态工具包、`offline-flash.sh`），16 MB ROM 在 [`cn65-upload/firmware/`](cn65-upload/firmware/)。把这两个目录**同级**拷到 U 盘 `CN65OFFLINE` 卷下（即 `/media/ubuntu/CN65OFFLINE/cn65-offline/` 与 `/media/ubuntu/CN65OFFLINE/firmware/`）；`offline-flash.sh` 会自动把 ROM 从 `../firmware/` 复制到 `cn65-offline/` 并创建 `.git/`。

1. CN65 插 U 盘开机按 `ESC` 进 edk2 Boot Manager，**先关 Secure Boot**，再选 USB 启动
2. 选 **Try Ubuntu**（试用，不安装）
3. 终端执行：

```bash
cd /media/ubuntu/CN65OFFLINE/cn65-offline
sha1sum -c rom.sha1
bash offline-flash.sh
```

4. `Use local sources? [y/N]` → `y`
5. `4) Flash Custom Firmware` → `1) Flash from local filesystem`
6. 输入 `/media/ubuntu/CN65OFFLINE/cn65-offline/coreboot_edk2-fizz-mrchromebox_20261220.rom`
7. 脚本先备份当前固件——**存到 U 盘并另拷一份**——再确认刷写，全程别断电

完整步骤、救回方法见 [docs/FLASH-GUIDE.md](cn65-upload/docs/FLASH-GUIDE.md)。

## 刷机成功后的 BIOS 界面

刷入 2612.0 后开机按 `ESC` 进入 edk2 Firmware Setup，界面应显示 `MrChromebox-2612.0 2026-12-20`、`Intel(R) Core(TM) i7-8550U`、`16384 MB` 与五项主菜单。参考图（去除灯光反光与拍摄畸变后按原图重绘，内容与原机一致）：

![CN65 刷入 MrChromebox-2612.0 后的 Firmware Setup 界面](cn65-upload/screenshots/BIOS-2612.0-setup.png)

想换掉默认兔子开机 logo？**刷完 BIOS 后在 BIOS Setup 里直接换**，不用 Live 系统、不用改 ROM：

1. 把 `cn65-upload/logos/AppleLogo.bmp` 或 `cn65-upload/logos/RMLogo.bmp` 放到任意 FAT32 U 盘
2. 开机按 `ESC` 进 edk2 → **Boot Splash Settings** → `Logo source` 选 `Custom` → `Browse for BMP...` 选中 BMP
3. 保存重启；固件将 BMP 导入 ESP 的 `\EFI\BootSplash\logo.bmp`，U 盘可拔掉

要求：24-bit Windows BMP3 未压缩、≤ 4 MiB、尺寸不超过屏幕原生分辨率。两个样品均已满足。详见 [docs/CUSTOM-LOGO.md](cn65-upload/docs/CUSTOM-LOGO.md)。

## 目录结构

```
.
├── README.md                  # 本文件
├── firmware/
│   ├── coreboot_edk2-fizz-mrchromebox_20261220.rom         # 16 MB 官方原版 ROM
│   └── coreboot_edk2-fizz-mrchromebox_20261220.rom.sha1    # 随 ROM 附带的官方 SHA1
├── logos/
│   ├── AppleLogo.bmp          # 黑底发光 Apple 标志，640×480×24 BMP3
│   └── RMLogo.bmp             # 黑底红色「为人民服务」，640×480×24 BMP3
├── screenshots/
│   └── BIOS-2612.0-setup.png  # 刷机成功后的 Firmware Setup 参考图（2048×1536）
├── docs/
│   ├── FLASH-GUIDE.md         # 完整刷机操作清单与回滚
│   ├── CUSTOM-LOGO.md         # BIOS Setup 内替换开机 logo 的格式要求与步骤
│   ├── 2612-vs-2609.md        # 2612.0 与 2609.3 的发布说明 + CBFS 二进制对比
│   └── USB-CREATION.md        # 把 macOS 安装 U 盘改造成 Ubuntu Live + 离线包
├── scripts/
│   ├── offline-flash.sh       # 离线启动脚本（含 curl 占位处理）
│   ├── extend-gpt.py          # 在 ISO 的 GPT 末尾扩展 FAT32 分区
│   ├── fix-gpt.py             # 修复主备 GPT 头与 CRC
│   └── verify-dd.py           # 抽样核对 ISO 写盘一致性
└── checksums/
    ├── rom.sha1               # 2612.0 与 2609.3 固件官方 SHA1
    ├── extras.sha256          # 两个 BMP 样品与参考图的 SHA256
    └── ubuntu-26.04.1.sha256  # Ubuntu ISO 官方 SHA256
```

本仓库附带 16 MB 官方 ROM 原文件、两个自定义 logo BMP 与刷机成功参考图，**不托管** 6.5 GB Ubuntu ISO 与 MrChromebox 官方脚本副本；后者由官方源获取，仓库提供校验值、启动脚本与复现步骤。

## 版本差异摘要

2612.0 相对 2609.3 有 **41.93% 字节变化（7,034,614 B）**，coreboot 26.09 → 26.12、edk2-stable202608 → edk2-stable202611：

- **fizz 专属**：Setup 新增「禁用 M.2 WiFi 插槽 CLKREQ」选项
- **CR50/Ti50 平台**：启用 TPM 2.0 / measured boot（不是 Windows 兼容 TPM，GSC 固件限制）
- **安全**：修复 PXE ICMP 缓冲区溢出 CVE-2026-97631
- **EC RW**：`fizz_v1.1.7936-baf4587` → `fizz_v1.1.7937-64468d3`
- **不变**：CPU 微码、`fsps.bin`、`vbt.bin` 逐字节一致；2609.x 的 LVGL Setup、CFR 风扇、ME HECI、PL1/PL2/FIVR、断电恢复开机全部保留

详见 [docs/2612-vs-2609.md](cn65-upload/docs/2612-vs-2609.md)。

## 其他提醒

- 已刷过 UEFI Full ROM 的 CN65 软件写保护保持关闭，更新无需拆机拧 WP 螺丝；从原厂 ChromeOS 首刷才需要 CR50 SuzyQable 或卸 WP 螺丝
- 刷 BIOS 不碰硬盘，OpenCore 与 macOS 引导不受影响；刷完进 Setup 复查 Secure Boot 仍为 Disabled
- 脚本自动保留序列号、HWID、网卡 MAC、VPD、MRC 缓存与 SMMSTORE

## 来源与许可

固件与刷机脚本版权归 [MrChromebox](https://www.mrchromebox.tech/) 及 coreboot / edk2 社区所有，`cn65-upload/firmware/` 内为未经修改的官方 ROM 原文件，仅用于离线刷机与校验；本仓库记录设备配置、校验值、离线操作流程与自定义 logo 替换方法。
