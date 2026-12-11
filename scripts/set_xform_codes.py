"""Copy a gzipped NIfTI-1 file with its sform and qform codes set to 5 (template).

The images of tpl-dhcpVol carried code 4 (MNI152), but the dHCP volumetric atlas is in a
coordinate system of its own, which all its weeks share, not MNI-152's. This script rewrites the
two int16 fields of the header (qform_code at byte 252, sform_code at byte 254) and nothing
else: the decompressed output differs from the input in those four bytes at most. It streams
the file, so the 4D probabilistic segmentations need not fit in memory.

Usage: python set_xform_codes.py IN_FILE OUT_FILE
"""

import gzip
import shutil
import struct
import sys

src, out = sys.argv[1:3]
with gzip.open(src, 'rb') as f, open(out, 'wb') as o:
    raw = bytearray(f.read(348))
    order = next((e for e in '<>' if struct.unpack(f'{e}i', raw[:4])[0] == 348), None)
    if order is None or raw[344:348] != b'n+1\0':
        raise SystemExit(f'{src}: not a single-file NIfTI-1 image')
    raw[252:256] = struct.pack(f'{order}hh', 5, 5)
    with gzip.GzipFile(filename='', mode='wb', fileobj=o, mtime=0) as g:
        g.write(raw)
        shutil.copyfileobj(f, g, 1 << 24)
