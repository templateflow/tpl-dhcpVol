"""Copy a T1w or T2w image of tpl-dhcpVol with the authors' values.

The dHCP volumetric atlas (https://gin.g-node.org/BioMedIA/dhcp-volumetric-atlas-groupwise,
https://doi.org/10.12751/g-node.d2b353) stores its templates, mean/ga_<N>/template_t1.nii.gz
and template_t2.nii.gz, as int16 whole numbers from 0 to 10000, without scaling, in LAS
orientation. The copies of 2024 held them flipped to RAS but stored as int16 with scl_slope
0.15259 and scl_inter 5000.076, so they read up to 0.0763 off the authors' values.

This script writes the authors' values again, flipped to RAS (along x, as before), into the
header of the current file: the voxels, scl_slope 1 and scl_inter 0, and the sform and qform
codes 5 (template) are the only changes. It stops unless the authors' image, once flipped, has
the grid and affine of the current file, and unless its values are int16 without scaling.

Usage: python restore_anat.py AUTHORS_FILE CURRENT_FILE OUT_FILE
"""

import gzip
import math
import struct
import sys

import nibabel as nb
import numpy as np

upstream, current, out = sys.argv[1:4]

up = nb.load(upstream)
if up.get_data_dtype() != np.int16 or not all(
    math.isnan(v) or v == d for v, d in ((up.dataobj.slope, 1.0), (up.dataobj.inter, 0.0))
):
    raise SystemExit(f'{upstream}: not int16 without scaling')
ras = nb.as_closest_canonical(up)
cur = nb.load(current)
if ras.shape != cur.shape or not np.array_equal(ras.affine, cur.affine):
    raise SystemExit(f'{upstream}: grid or affine differ from {current} once flipped')
data = np.asanyarray(ras.dataobj)
if data.dtype != np.int16:
    raise SystemExit(f'{upstream}: values read as {data.dtype}')

with gzip.open(current, 'rb') as f:
    raw = f.read()
order = next((o for o in '<>' if struct.unpack(f'{o}i', raw[:4])[0] == 348), None)
if order is None or raw[344:348] != b'n+1\0':
    raise SystemExit(f'{current}: not a single-file NIfTI-1 image')
if struct.unpack(f'{order}hh', raw[70:74]) != (4, 16):
    raise SystemExit(f'{current}: not stored as int16')
vox_offset = int(struct.unpack(f'{order}f', raw[108:112])[0])
payload = np.asarray(data, dtype=order + 'i2').tobytes(order='F')
if len(raw) - vox_offset != len(payload):
    raise SystemExit(f'{current}: {len(raw) - vox_offset} bytes of voxels, not {len(payload)}')

header = bytearray(raw[:vox_offset])
header[112:120] = struct.pack(f'{order}ff', 1.0, 0.0)
header[252:256] = struct.pack(f'{order}hh', 5, 5)
with open(out, 'wb') as f, gzip.GzipFile(filename='', mode='wb', fileobj=f, mtime=0) as g:
    g.write(bytes(header) + payload)
