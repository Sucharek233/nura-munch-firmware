#!/usr/bin/env python3
"""Join a split Qualcomm firmware image (foo.mdt + foo.bNN) into one .mbn.

The .mdt holds the ELF header, the program headers and the hash segment.
Each loadable segment N lives in foo.bNN. The output is the ELF file with
every segment placed at its p_offset, which is what mainline remoteproc
(qcom_q6v5_pas, adreno zap) loads.

usage: squash-mdt.py IN.mdt OUT.mbn
"""
import os
import struct
import sys


def phdrs(data):
    if data[:4] != b"\x7fELF":
        sys.exit("not an ELF file")
    is64 = data[4] == 2
    if is64:
        e_phoff, = struct.unpack_from("<Q", data, 0x20)
        e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x36)
    else:
        e_phoff, = struct.unpack_from("<I", data, 0x1C)
        e_phentsize, e_phnum = struct.unpack_from("<HH", data, 0x2A)
    for i in range(e_phnum):
        off = e_phoff + i * e_phentsize
        if is64:
            p_type, _flags, p_offset, _va, _pa, p_filesz = struct.unpack_from("<IIQQQQ", data, off)
        else:
            p_type, p_offset, _va, _pa, p_filesz = struct.unpack_from("<IIIII", data, off)
        yield i, p_type, p_offset, p_filesz


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, dst = sys.argv[1], sys.argv[2]
    base = src[:-4]
    mdt = open(src, "rb").read()
    # The .mdt packs headers and hash segment back to back, NOT at their
    # p_offsets: start from the ELF/program headers only and place every
    # segment (hash included) from its .bNN file.
    is64 = mdt[4] == 2
    if is64:
        e_phoff, = struct.unpack_from("<Q", mdt, 0x20)
        e_phentsize, e_phnum = struct.unpack_from("<HH", mdt, 0x36)
    else:
        e_phoff, = struct.unpack_from("<I", mdt, 0x1C)
        e_phentsize, e_phnum = struct.unpack_from("<HH", mdt, 0x2A)
    out = bytearray(mdt[:e_phoff + e_phentsize * e_phnum])
    for i, _type, p_offset, p_filesz in phdrs(mdt):
        if p_filesz == 0:
            continue
        part = f"{base}.b{i:02d}"
        if os.path.exists(part):
            seg = open(part, "rb").read()
        elif i == 0:
            continue  # the headers themselves, already copied
        else:
            sys.exit(f"missing {part}")
        if len(seg) != p_filesz:
            sys.exit(f"{part}: size {len(seg)} != p_filesz {p_filesz}")
        end = p_offset + p_filesz
        if len(out) < end:
            out.extend(b"\0" * (end - len(out)))
        out[p_offset:end] = seg
    with open(dst, "wb") as f:
        f.write(out)
    print(f"{dst}: {len(out)} bytes")


if __name__ == "__main__":
    main()
