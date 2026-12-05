import struct
import zipfile
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from common import *

arg_parser = ArgumentParser()
arg_parser.add_argument("sp_in", type=Path)
arg_parser.add_argument("sp_out", type=Path)
arg_parser.add_argument("sp_files", type=Path)
arg_parser.add_argument("game", type=str.lower, choices=["pon", "lon"])
args = arg_parser.parse_args()
path_sp_in: Path = args.sp_in
path_sp_out: Path = args.sp_out
path_sp_files: Path = args.sp_files
pon: bool = args.game == "pon"
lon: bool = args.game == "lon"
assert pon ^ lon

sp = BytesIO(path_sp_in.read_bytes())

dat_file_count = 37 if pon else 42
sp_file_offset = 0xD44 if pon else 0xDA8
uncompressed_files = Constants.PON.uncompressed_files if pon else Constants.LON.uncompressed_files


def build_data_jar(file: bytes) -> bytes:
    zip_buffer = BytesIO()
    with ZipFile(
        zip_buffer,
        mode="a",
        compression=zipfile.ZIP_DEFLATED,
        allowZip64=False,
        compresslevel=9,
    ) as zip:
        zip.writestr("data.dat", file)
    return zip_buffer.getvalue()


# Read sp files
sp_files: list[bytes] = []
for i in range(dat_file_count):
    sp_path = path_sp_files / f"sp_jar{i}.dat"
    if sp_path.exists():
        sp_file = sp_path.read_bytes()
        if not uncompressed_files[i]:
            sp_file = build_data_jar(sp_file)
    else:
        sp_file = b""
    sp_files.append(sp_file)

# Write back to scratch file
sp.seek(SP_HDR_SIZE + sp_file_offset)
for i in range(dat_file_count):
    assert sp.write(struct.pack(">I", len(sp_files[i]))) == 4
for i in range(dat_file_count):
    sp.write(sp_files[i]) == len(sp_files[i])

# Write output file
path_sp_out.write_bytes(sp.getvalue())
