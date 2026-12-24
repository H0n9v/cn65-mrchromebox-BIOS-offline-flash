#!/usr/bin/env python3
import os, struct, zlib, plistlib, subprocess

DEV = '/dev/rdisk2'
total = plistlib.loads(subprocess.check_output(['diskutil', 'info', '-plist', 'disk2']))['TotalSize'] // 512
entries_sec = 248 * 128 // 512
bak_entl = total - 1 - entries_sec
fd = os.open(DEV, os.O_RDWR)

def pread(lba, n):
    sectors = (n + 511) // 512
    os.lseek(fd, lba * 512, os.SEEK_SET)
    out = bytearray()
    while len(out) < sectors * 512:
        b = os.read(fd, sectors * 512 - len(out))
        if not b: break
        out += b
    return bytes(out[:n])

def pwrite(lba, data):
    assert len(data) <= 512
    data = data + b'\0' * (512 - len(data))
    os.lseek(fd, lba * 512, os.SEEK_SET)
    n = os.write(fd, data)
    assert n == 512, f'short write at {lba}'

ph = bytearray(pread(1, 92))
ent = pread(2, 248 * 128)
ecrc = zlib.crc32(ent) & 0xffffffff
p = struct.unpack('<8sIIIIQQQQ16sQIII', ph)
print('primary hdrCRC ok:', zlib.crc32(ph[:16] + b'\0'*4 + ph[20:]) & 0xffffffff == p[3])
print('primary entCRC ok:', ecrc == p[13])
print('total', total, 'bakEntLBA', bak_entl)

# ensure backup partition array
bent = pread(bak_entl, 248 * 128)
if bent != ent:
    pwrite(bak_entl, ent)
    print('backup entries rewritten')

def make_hdr(guid, cur, bak, ent_lba):
    h = bytearray(92)
    struct.pack_into('<8sIIIIQQQQ16sQIII', h, 0,
                     b'EFI PART', 0x10000, 92, 0, 0,
                     cur, bak, 64, total - 34,
                     guid, ent_lba, 248, 128, ecrc)
    crc = zlib.crc32(h) & 0xffffffff
    struct.pack_into('<I', h, 16, crc)
    return h

pwrite(1, make_hdr(p[9], 1, total - 1, 2))
pwrite(total - 1, make_hdr(p[9], total - 1, 1, bak_entl))
os.close(fd)

# verify
fd = os.open(DEV, os.O_RDONLY)
ph = pread(1, 92)
bh = pread(total - 1, 92)
p = struct.unpack('<8sIIIIQQQQ16sQIII', ph)
b = struct.unpack('<8sIIIIQQQQ16sQIII', bh)
print('FINAL primary:', 'hdr', zlib.crc32(ph[:16]+b'\0'*4+ph[20:])&0xffffffff==p[3],
      'ent', zlib.crc32(pread(2,248*128))&0xffffffff==p[13], 'bak', p[6], 'last', p[8])
print('FINAL backup :', 'hdr', zlib.crc32(bh[:16]+b'\0'*4+bh[20:])&0xffffffff==b[3],
      'ent', zlib.crc32(pread(bak_entl,248*128))&0xffffffff==b[13], 'entl', b[10], 'bak', b[6], 'last', b[8])
os.close(fd)
