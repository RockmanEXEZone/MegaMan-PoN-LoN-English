import io
import re
import struct
import zipfile
from argparse import ArgumentParser
from pathlib import Path


arg_parser = ArgumentParser()
arg_parser.add_argument("folder", type=Path)
arg_parser.add_argument("dat_file", type=Path)
arg_parser.add_argument("--make-dat-jar", action="store_true")
args = arg_parser.parse_args()
path_folder: Path = args.folder
path_dat: Path = args.dat_file
make_dat_jar: bool = args.make_dat_jar


def tryint(s):
    try:
        return int(s)
    except:
        return s


def alphanum_key(s):
    return [tryint(c) for c in re.split("([0-9]+)", str(s))]


def build_data_jar(file: bytes) -> bytes:
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(
        zip_buffer,
        mode="a",
        compression=zipfile.ZIP_DEFLATED,
        allowZip64=False,
        compresslevel=9,
    ) as zip:
        zip.writestr("data.dat", file)
    return zip_buffer.getvalue()


file_paths = [f for f in path_folder.glob("*") if f.is_file()]
file_paths.sort(key=alphanum_key)

files = list(map(Path.read_bytes, file_paths))
sizes = list(map(len, files))

dat = b""
for s in sizes:
    dat += struct.pack(">I", s)
for f in files:
    dat += f

if make_dat_jar:
    dat = build_data_jar(dat)

path_dat.write_bytes(dat)
