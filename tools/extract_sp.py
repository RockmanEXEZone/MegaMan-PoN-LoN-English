import struct
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from common import *


SP_HDR_SIZE = 0x40


arg_parser = ArgumentParser()
arg_parser.add_argument("sp_file", type=Path)
arg_parser.add_argument("path_out", type=Path)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_sp: Path = args.sp_file
path_out: Path = args.path_out
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon


def dump_sp(path_in: Path, path_out: Path, lon: bool):
    path_out.mkdir(parents=True, exist_ok=True)

    dat_count = 75 if pon else 100
    dat_audio_flg_idx = 53
    sp_file_offset = 0xDD8 if pon else 0xE50
    sys_dat_offset = 0x64000
    dat_file_count = 37 if pon else 42
    uncompressed_files = Constants.PON.uncompressed_files if pon else Constants.LON.uncompressed_files
    img0_file_idx = 1
    img0_file_count = 42 if pon else 56
    img1_file_idx = 2
    img1_file_count = 16 if pon else 14
    img2_file_idx = 0
    img2_file_count = 56 if pon else 70
    img3_file_idx = 3
    img3_file_count = 22 if pon else 24
    mld_file_idx = 5
    mld_file_count = 16 if pon else 28

    with open(path_in, "rb") as sp:
        # Read `dat`
        dat = []
        sp.seek(SP_HDR_SIZE + 0x0)
        for i in range(dat_count):
            dat.append(struct.unpack_from(">I", sp.read(4))[0])
        print(f"dat = {dat}")
        print(f"audio_flg = {dat[dat_audio_flg_idx]}")

        # Read `sys_dat`
        sys_dat = []
        sp.seek(SP_HDR_SIZE + sys_dat_offset)
        for i in range(255):
            sys_dat.append(struct.unpack_from(">I", sp.read(4))[0])
        print(f"sys_dat = {sys_dat}")

        # Read `mld` (melody)
        sp.seek(SP_HDR_SIZE + sys_dat[0])
        mld = sp.read(sys_dat[1])
        with open(path_out / "sp_mld.jar", "wb") as mld_f:
            mld_f.write(mld)
        mld_f = BytesIO(mld)
        with ZipFile(mld_f) as zip:
            mld = zip.read("data.dat")
        (path_out / "sp_mld.dat").write_bytes(mld)

        # Dump mld
        mld_f = BytesIO(mld)
        # Parse header
        (file_count,) = struct.unpack_from(">I", mld_f.read(4))
        sizes = []
        for i in range(file_count):
            (size,) = struct.unpack_from(">I", mld_f.read(4))
            sizes.append(size)

        # Extract individual melodies
        (path_out / "sp_mld").mkdir(parents=True, exist_ok=True)
        for i in range(file_count):
            mld_bytes = mld_f.read(sizes[i])
            (path_out / "sp_mld" / f"mld_{i}.mld").write_bytes(mld_bytes)

        # Compute file addresses
        file_addrs = []
        file_addrs.append(sp_file_offset)
        for i in range(1, dat_file_count):
            file_addrs.append(file_addrs[-1] + dat[i - 1])

        # Dump jar files
        for i in range(dat_file_count):
            if dat[i] == 0:
                continue
            sp.seek(SP_HDR_SIZE + file_addrs[i])
            f = sp.read(dat[i])
            if not uncompressed_files[i]:
                (path_out / f"sp_jar{i}.jar").write_bytes(f)
                f_f = BytesIO(f)
                with ZipFile(f_f) as zip:
                    f = zip.read("data.dat")
            (path_out / f"sp_jar{i}.dat").write_bytes(f)

        # Dump menu sprites
        with open(path_out / f"sp_jar{img0_file_idx}.dat", "rb") as f:
            sizes = []
            for i in range(img0_file_count):
                (size,) = struct.unpack_from(">I", f.read(4))
                sizes.append(size)
            (path_out / f"sp_jar{img0_file_idx}").mkdir(parents=True, exist_ok=True)
            for i in range(img0_file_count):
                img = f.read(sizes[i])
                (path_out / f"sp_jar{img0_file_idx}" / f"img_{i}.gif").write_bytes(img)

        # Dump battle sprites
        with open(path_out / f"sp_jar{img1_file_idx}.dat", "rb") as f:
            sizes = []
            for i in range(img1_file_count):
                (size,) = struct.unpack_from(">I", f.read(4))
                sizes.append(size)
            (path_out / f"sp_jar{img1_file_idx}").mkdir(parents=True, exist_ok=True)
            for i in range(img1_file_count):
                img = f.read(sizes[i])
                (path_out / f"sp_jar{img1_file_idx}" / f"img_{i}.gif").write_bytes(img)

        # Dump sprite metadata
        with open(path_out / f"sp_jar{img2_file_idx}.dat", "rb") as f:
            sizes = []
            for i in range(img2_file_count):
                (size,) = struct.unpack_from(">I", f.read(4))
                sizes.append(size)
            (path_out / f"sp_jar{img2_file_idx}").mkdir(parents=True, exist_ok=True)
            for i in range(img2_file_count):
                img = f.read(sizes[i])
                (path_out / f"sp_jar{img2_file_idx}" / f"img_{i}.bin").write_bytes(img)

        # Dump real world backgrounds
        with open(path_out / f"sp_jar{img3_file_idx}.dat", "rb") as f:
            sizes = []
            for i in range(img3_file_count):
                (size,) = struct.unpack_from(">I", f.read(4))
                sizes.append(size)
            (path_out / f"sp_jar{img3_file_idx}").mkdir(parents=True, exist_ok=True)
            for i in range(img3_file_count):
                img = f.read(sizes[i])
                (path_out / f"sp_jar{img3_file_idx}" / f"img_{i}.gif").write_bytes(img)

        # Dump sound
        with open(path_out / f"sp_jar{mld_file_idx}.dat", "rb") as f:
            sizes = []
            for i in range(mld_file_count):
                (size,) = struct.unpack_from(">I", f.read(4))
                sizes.append(size)
            (path_out / f"sp_jar{mld_file_idx}").mkdir(parents=True, exist_ok=True)
            for i in range(mld_file_count):
                img = f.read(sizes[i])
                (path_out / f"sp_jar{mld_file_idx}" / f"mld_{i}.mld").write_bytes(img)


dump_sp(path_sp, path_out, lon)
