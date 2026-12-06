#!/usr/bin/env python3
"""Fix MTP uploads of files larger than 4 GiB (TWRP 12.1, FunctionFS compat handle).

For files >= 4 GiB the host sends the size as 0xFFFFFFFF and the device reads
until a short packet. MtpFfsCompatHandle::receiveFile() then queued the disk
write with the requested chunk length instead of the bytes actually received,
so the last (short) chunk was written in full: the copied file ended up to
3 MiB bigger than the original (stale buffer data appended) and zip64 ROMs
copied over MTP were corrupted. Write only what was received.

usage: patch_mtp.py <bootable/recovery>
"""
import sys, os

root = sys.argv[1]
p = os.path.join(root, 'mtp', 'ffs', 'MtpFfsCompatHandle.cpp')
s = open(p).read()
start = s.index('int MtpFfsCompatHandle::receiveFile(')
end = s.index('int MtpFfsCompatHandle::sendFile(', start)
body = s[start:end]
old = 'aio_prepare(&aio, data, length, offset);'
new = 'aio_prepare(&aio, data, ret, offset); // write only the bytes received (>4 GiB files end with a short chunk)'
if new in body:
    print('patch_mtp: already applied')
    sys.exit(0)
if body.count(old) != 1:
    sys.exit('patch_mtp: expected exactly one aio_prepare in receiveFile, found %d' % body.count(old))
s = s[:start] + body.replace(old, new) + s[end:]
open(p, 'w').write(s)
print('patch_mtp: MtpFfsCompatHandle::receiveFile writes the received length')
