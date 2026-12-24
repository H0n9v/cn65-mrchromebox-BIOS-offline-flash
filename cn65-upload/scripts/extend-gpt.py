#!/usr/bin/env python3
"""Add a FAT32 data partition in the free space after a dd'd Ubuntu Live ISO."""
import os, struct, uuid, zlib, plistlib, subprocess, sys

DEV = '/dev/rdisk2'
DISK = 'disk2'
MBR_TYPE_GPT = 0xEE
MS_BASIC = 'EBD0A0A2-B9E5-4433-87C0-68B6B72699C7'
LABEL = 'CN65OFFLINE'
SEC = 512

def guid_to_bytes(s):
    h = s.replace('-', '')
    return (bytes.fromhex(h[:8])[::-1] + bytes.fromhex(h[8:12])[::-1] +
            bytes.fromhex(h[12:16])[::-1] + bytes.fromhex(h[16:20]) +
            bytes.fromhex(h[20:32]))

def bytes_to_guid(b):
    return '%s-%s-%s-%s-%s' % (b[:4][::-1].hex(), b[4:6][::-1].hex(),
                              b[6:8][::-1].hex(), b[8:10].hex(), b[10:16].hex())

info = plistlib.loads(subprocess.check_output(['diskutil', 'info', '-plist', DISK]))
total_bytes = info['TotalSize']
total = total_bytes // SEC
print(f'Disk total: {total_bytes} bytes = {total} sectors')

with open(DEV, 'r+b') as f:
    f.seek(0)
    mbr = bytearray(f.read(SEC))
    f.seek(SEC)
    hdr = bytearray(f.read(92))
    assert hdr[:8] == b'EFI PART', 'not GPT'
    (sig, hrev, hsz, hcrc, res, cur, bak, first, last,
     dguid, entl, num, esz, ecrc) = struct.unpack('<8sIIIIQQQQ16sQIII', hdr)
    entries_len = num * esz
    entries_sec = entries_len // SEC
    f.seek(entl * SEC)
    entries = bytearray(f.read(entries_len))
    assert zlib.crc32(entries) & 0xffffffff == ecrc, 'entry CRC mismatch'

    # find last used LBA
    last_used = 0
    used = []
    for i in range(num):
        e = entries[i*esz:(i+1)*esz]
        if e[:16] == b'\0'*16:
            continue
        s, end = struct.unpack('<QQ', e[32:48])
        used.append((i, s, end, bytes_to_guid(e[:16])))
        last_used = max(last_used, end)
    print('Existing partitions:', used)

    # new partition aligned to 2048 sectors, leaving 34 sectors for backup GPT
    new_start = ((last_used + 1 + 2047) // 2048) * 2048
    new_end = total - 34
    assert new_start < new_end
    free_idx = next(i for i in range(num) if entries[i*esz:(i+1)*esz][:16] == b'\0'*16)
    e = bytearray(esz)
    e[:16] = guid_to_bytes(MS_BASIC)
    e[16:32] = guid_to_bytes(str(uuid.uuid4()))
    struct.pack_into('<QQ', e, 32, new_start, new_end)
    struct.pack_into('<Q', e, 48, 0)
    name = LABEL.encode('utf-16-le')[:72]
    e[56:56+len(name)] = name
    entries[free_idx*esz:(free_idx+1)*esz] = e
    print(f'New partition #{free_idx+1}: LBA {new_start}-{new_end} ({(new_end-new_start+1)*SEC/1024**3:.2f} GiB)')

    new_ecrc = zlib.crc32(entries) & 0xffffffff
    new_last = total - 34
    new_bak = total - 1
    bak_entl = total - 1 - entries_sec

    def make_hdr(guid, current, backup, ent_lba, ecrc_val):
        h = bytearray(92)
        struct.pack_into('<8sIIIIQQQQ16sQIII', h, 0,
                         b'EFI PART', 0x10000, 92, 0, 0,
                         current, backup, 64, new_last,
                         guid, ent_lba, num, esz, ecrc_val)
        crc = zlib.crc32(h) & 0xffffffff
        struct.pack_into('<I', h, 16, crc)
        return h

    # update protective MBR
    struct.pack_into('<I', mbr, 446 + 8, 1)
    struct.pack_into('<I', mbr, 446 + 12, min(total - 1, 0xffffffff))
    f.seek(0); f.write(mbr)

    # write primary GPT
    f.seek(entl * SEC); f.write(entries)
    f.seek(SEC); f.write(make_hdr(dguid, 1, new_bak, entl, new_ecrc))

    # write backup GPT
    f.seek(bak_entl * SEC); f.write(entries)
    f.seek(new_bak * SEC); f.write(make_hdr(dguid, new_bak, 1, bak_entl, new_ecrc))
    f.flush()
    os.fsync(f.fileno())

print('GPT updated OK')
