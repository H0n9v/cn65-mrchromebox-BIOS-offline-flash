# 把 macOS 安装 U 盘改造成 Ubuntu Live + 离线刷机单 U 盘

以 31.6 GB Sandisk Ultra（原 `Install macOS Monterey` U 盘）为例，在 macOS 上完成。

## 1. 准备

- Ubuntu 26.04.1 LTS Desktop amd64 ISO（6,482,409,472 B，SHA256 `601e30fbf5d97759367c632e2c33630665039b7e2158fd068403da3ccf1bda1f`）
- 离线包 `cn65-offline/`：2612.0 ROM + 官方 6 个脚本 + 空 `.git/` + flashrom/cbfstool/gbb_utility 三个工具包 + `offline-flash.sh`
- 确认目标盘标识符（此处为 `/dev/disk2`），**不要碰系统盘和其他移动硬盘**

## 2. 写入 ISO

```bash
diskutil unmountDisk /dev/disk2
sudo dd if=ubuntu-26.04.1-desktop-amd64.iso of=/dev/rdisk2 bs=1m
sync
```

写完后 GPT 为 ISO 的 Appended2 布局：s1 ISO9660（6.5 GB）、s2 EFI ESP（5.3 MB）、s3 Gap（307 KB），后面约 25.2 GB 空闲。

## 3. 扩展 GPT 并创建 FAT32 数据分区

`diskutil addPartition` 对这种 ISO GPT 会报 `Error: 22: Invalid argument`，用 `scripts/extend-gpt.py` 和 `scripts/fix-gpt.py` 精确写主备 GPT 表：

- `extend-gpt.py`：读主 GPT（校验 CRC），在 2048 扇区对齐处追加第 4 个分区（Microsoft Basic Data），扩展末可用 LBA 并把备份 GPT 移到磁盘尾部
- `fix-gpt.py`：幂等修复主备 GPT 头与分区数组 CRC，验证一致性
- `verify-dd.py`：抽样比对 ISO 与设备前若干偏移，确认写盘数据一致（MBR 偏移 0 因 protective MBR 扩展而不同，属正常）

然后格式化并挂载：

```bash
newfs_msdos -F 32 -v CN65OFFLINE /dev/rdisk2s4
diskutil mount disk2s4
```

## 4. 拷入离线包

```bash
cp -R cn65-offline /Volumes/CN65OFFLINE/
cd /Volumes/CN65OFFLINE/cn65-offline
shasum -a 1 -c rom.sha1
```

确认 `EFI ESP` 分区含 `EFI/boot/bootx64.efi`，且主备 GPT 的 header CRC 与 entries CRC 全部通过。

## 5. 关于 macOS 终端的 sudo

若自动化环境禁止直接执行 `sudo`（`operation not permitted`），可用系统授权弹窗提权：

```bash
osascript -e 'do shell script "/bin/bash /path/to/script.sh" with administrator privileges'
```

## 6. 最终分区表

```
/dev/disk2 (external, physical):
   0: GUID_partition_scheme   *31.6 GB
   1: Microsoft Basic Data     6.5 GB   disk2s1   (Ubuntu Live ISO)
   2: EFI ESP                  5.3 MB   disk2s2   (bootx64.efi)
   3: Microsoft Basic Data     307.2 KB disk2s3   (Gap1)
   4: Microsoft Basic Data     25.2 GB  disk2s4   (CN65OFFLINE, FAT32)
```
