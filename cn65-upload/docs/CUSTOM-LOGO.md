# 替换 CN65 开机 Logo（BIOS Setup 内直接操作）

适用于 **MrChromebox-2609.0 及更新版本**（含 2612.0）的 edk2 UEFI Full ROM。刷完 BIOS 后直接在固件 Setup 里导入 BMP，**不需要 Linux Live、不需要改 ROM、不需要重刷固件**。

## 原理

MrChromebox edk2 从 2609.0 起内置 `BootSplashConfigDxe` 驱动，在 Setup 中提供 **Boot Splash Settings** 表单集（`Logo source` = `Default` / `Custom`，`Browse for BMP...`）。2609.2 起，导入的 BMP 经校验后会被复制到第一个 EFI 系统分区（ESP）的 `\EFI\BootSplash\logo.bmp`，并把路径写入 NVRAM。

- **不改动固件镜像**，官方 ROM 的 SHA1 保持不变
- 导入后**拔掉 U 盘每次开机仍生效**
- 写入位置是 `\EFI\BootSplash\logo.bmp`，不会覆盖 OpenCore 的 `\EFI\BOOT\BOOTX64.EFI`

## 格式与大小要求（edk2 强制校验）

| 要求 | 说明 |
|---|---|
| 格式 | **24-bit Windows BMP3**，未压缩，无嵌入色彩空间 / ICC 信息（BITMAPINFOHEADER 40 字节） |
| 大小 | **≤ 4 MiB**（`0x400000` = 4,194,304 字节） |
| 分辨率 | 必须**适配当前显示器**（不超过屏幕原生分辨率，居中显示） |

MrChromebox 官方给出的转换命令是：

```bash
convert -background None <input file> BMP3:<output file>
```

自制图片务必确认是 24-bit 真彩色 BMP3；带 32-bit alpha、RLE 压缩、PNG 改后缀、或带 ICC profile 的 BMP 都会被拒绝（见下方报错）。

## 仓库内两个样品（均已核验合规）

| 文件 | 画面 | 规格 | SHA256 |
|---|---|---|---|
| `logos/AppleLogo.bmp` | 黑底发光 Apple 标志 | 640×480×24 BMP3，未压缩，921,654 B | `8c42d04872f6b83f4809e19639183b374b0e9fd8498c30f9820b551772923ba1` |
| `logos/RMLogo.bmp` | 黑底红色「为人民服务」 | 640×480×24 BMP3，未压缩，921,654 B | `fbe8c4333acb1b6dc75706dbc714bf431b0bd8b735dcc160d27b0820e134b024` |

两个文件都是标准 40 字节 BITMAPINFOHEADER、`compression=0`、24 bpp、921,654 B（约 0.88 MiB，远低于 4 MiB 上限），640×480 小于 720p/1080p/4K 原生分辨率，**直接用，不用再转换**。

## 操作步骤

1. 把 `logos/AppleLogo.bmp` 或 `logos/RMLogo.bmp` 拷到任意 **FAT32 U 盘**根目录（刷机 U 盘的 `CN65OFFLINE` 分区也行，日常 U 盘更方便）
2. CN65 开机按 `ESC` 进入 edk2 主菜单
3. 进入 **Boot Splash Settings**（部分版本位于 `Advanced Configuration` 内）
4. `Show boot splash`：保持开启
5. `Logo source`：由 `Default` 改为 **`Custom`**
6. 选中 **`Browse for BMP...`**，在文件浏览器里找到 U 盘上的 BMP 并确认
7. `Custom logo file` 显示 `EFI System Partition:\EFI\BootSplash\logo.bmp` 即导入成功
8. 保存退出（F10 / Save & Exit），重启即可看到新开机画面；**U 盘可以拔掉**

## 恢复默认兔子 Logo

进 **Boot Splash Settings**，把 `Logo source` 改回 **`Default`**，保存退出即可。也可以删除 ESP 下的 `\EFI\BootSplash\logo.bmp`（不影响 OpenCore 引导）。

## 导入失败怎么办

| 提示 | 原因与处理 |
|---|---|
| `Selected file is not a valid boot splash BMP (max 4 MiB, must fit the display).` | 非 24-bit BMP3、带 ICC 色彩空间、RLE 压缩、超过 4 MiB，或分辨率大于当前屏幕。改用本仓库两个样品，或按官方命令重新转换并缩小尺寸 |
| `Could not find an EFI System Partition.` | 当前机器上找不到 ESP。确认内置盘有 FAT32 EFI 分区；多盘时固件取第一个 ESP |
| `Could not copy logo to EFI System Partition.` | ESP 写入失败（只读/空间不足），检查磁盘状态 |
| 导入成功但换盘后 logo 消失 | logo 存于 ESP，不随 ROM 走。换新硬盘或重建 EFI 分区后重新导入一次即可 |

## 与刷 BIOS 的关系

logo 保存在 ESP 上，与固件 ROM 分离：先刷 2612.0，再按上述步骤在 BIOS 里选 BMP，顺序最省事。后续再更新 BIOS 不会覆盖 `\EFI\BootSplash\logo.bmp`；官方 ROM 的校验值也不会因换 logo 而变化。
