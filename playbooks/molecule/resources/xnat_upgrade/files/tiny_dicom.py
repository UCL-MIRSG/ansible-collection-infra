#!/usr/bin/env python3
"""Write a zip of a tiny synthetic CT session (stdlib only, no pydicom).

Usage: tiny_dicom.py <out.zip> [slices]

One series of `slices` 8x8 16-bit CT images, explicit VR little endian, with
fresh UIDs. Patient name and ID are synthetic. For smoke tests only.
"""

import datetime
import io
import struct
import sys
import uuid
import zipfile


def uid():
    # UUID-derived UID under the 2.25 root (ISO/IEC 9834-8)
    return "2.25." + str(uuid.uuid4().int)


def element(group, elem, vr, value):
    if isinstance(value, str):
        value = value.encode("ascii")
        if len(value) % 2:
            value += b"\0" if vr == "UI" else b" "
    tag = struct.pack("<HH", group, elem)
    if vr in ("OB", "OW", "SQ", "UN", "UT"):
        return tag + vr.encode() + b"\0\0" + struct.pack("<I", len(value)) + value
    return tag + vr.encode() + struct.pack("<H", len(value)) + value


def us(n):
    return struct.pack("<H", n)


def dicom_file(study, series, sop, number, now):
    sop_class = "1.2.840.10008.5.1.4.1.1.2"  # CT Image Storage
    ts = "1.2.840.10008.1.2.1"  # Explicit VR Little Endian
    meta_body = b"".join(
        [
            element(0x0002, 0x0001, "OB", b"\0\1"),
            element(0x0002, 0x0002, "UI", sop_class),
            element(0x0002, 0x0003, "UI", sop),
            element(0x0002, 0x0010, "UI", ts),
            element(0x0002, 0x0012, "UI", "1.2.826.0.1.3680043.2.1143"),
        ]
    )
    meta = element(0x0002, 0x0000, "UL", struct.pack("<I", len(meta_body))) + meta_body
    rows = cols = 8
    pixels = bytes((number * 16 + i) % 256 for i in range(rows * cols * 2))
    date, tm = now.strftime("%Y%m%d"), now.strftime("%H%M%S")
    data = b"".join(
        [
            element(0x0008, 0x0016, "UI", sop_class),
            element(0x0008, 0x0018, "UI", sop),
            element(0x0008, 0x0020, "DA", date),
            element(0x0008, 0x0030, "TM", tm),
            element(0x0008, 0x0060, "CS", "CT"),
            element(0x0008, 0x103E, "LO", "smoke_test_series"),
            element(0x0010, 0x0010, "PN", "Smoke^Test"),
            element(0x0010, 0x0020, "LO", "SMOKE001"),
            element(0x0020, 0x000D, "UI", study),
            element(0x0020, 0x000E, "UI", series),
            element(0x0020, 0x0011, "IS", "1"),
            element(0x0020, 0x0013, "IS", str(number)),
            element(0x0028, 0x0002, "US", us(1)),
            element(0x0028, 0x0004, "CS", "MONOCHROME2"),
            element(0x0028, 0x0010, "US", us(rows)),
            element(0x0028, 0x0011, "US", us(cols)),
            element(0x0028, 0x0100, "US", us(16)),
            element(0x0028, 0x0101, "US", us(12)),
            element(0x0028, 0x0102, "US", us(11)),
            element(0x0028, 0x0103, "US", us(0)),
            element(0x7FE0, 0x0010, "OW", pixels),
        ]
    )
    return b"\0" * 128 + b"DICM" + meta + data


def main():
    out = sys.argv[1]
    slices = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    study, series = uid(), uid()
    now = datetime.datetime.now()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for n in range(1, slices + 1):
            z.writestr(f"slice{n:03d}.dcm", dicom_file(study, series, uid(), n, now))
    with open(out, "wb") as f:
        f.write(buf.getvalue())


if __name__ == "__main__":
    main()
