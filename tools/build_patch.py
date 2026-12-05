import bsdiff4
import sys
import toml
import zipfile
from argparse import ArgumentParser
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from fastcrc import crc32

from common import *

exit_code = 0

arg_parser = ArgumentParser()
arg_parser.add_argument("dir_in", type=Path)
arg_parser.add_argument("dir_out", type=Path)
arg_parser.add_argument("patch_out", type=Path)
arg_parser.add_argument("game", type=str.lower, choices=["pon", "lon"])
arg_parser.add_argument("--version", default="0.1.0", type=str)
arg_parser.add_argument("--license", default=None, type=Path)
arg_parser.add_argument("--jp", action="store_true", default=False)
args = arg_parser.parse_args()
dir_in: Path = args.dir_in
dir_out: Path = args.dir_out
path_patch: Path = args.patch_out
version: str = args.version
license: Path | None = args.license
pon: bool = args.game == "pon"
lon: bool = args.game == "lon"
jp: bool = args.jp
assert pon ^ lon

if license:
    license = license.read_text()

app_name = "PoN" if pon else "LoN"
sp_file_count = 37 if pon else 42
sp_file_offset = 0xD44 if pon else 0xDA8
min_patcher_version = (1, 0, 0)

jar_in = (dir_in / "bin" / f"{app_name}.jar").read_bytes()
jar_in = BytesIO(jar_in)
jar_in = ZipFile(jar_in)
sp_in = (dir_in / "sp" / f"{app_name}.sp").read_bytes()
jar_out = (dir_out / "bin" / f"{app_name}.jar").read_bytes()
jar_out = BytesIO(jar_out)
jar_out = ZipFile(jar_out)
jam_out = (dir_out / "bin" / f"{app_name}.jam").read_bytes().decode("cp932")
sp_out = (dir_out / "sp" / f"{app_name}.sp").read_bytes()
patch_zip_buffer = BytesIO()
patch_zip = ZipFile(
    patch_zip_buffer,
    mode="w",
    compression=zipfile.ZIP_DEFLATED,
    compresslevel=9,
)

jam_lines = jam_out.splitlines()
jam = {}
for line in jam_lines:
    k, v = line.split("=", maxsplit=1)
    k = k.strip()
    v = v.strip()
    jam[k] = v

jar_in_files = set(file.filename for file in jar_in.filelist if not file.is_dir())
jar_out_files = set(file.filename for file in jar_out.filelist if not file.is_dir())

jar_all_files = list(jar_in_files | jar_out_files)
jar_all_files.sort()

patches: list[dict] = []


def unpack_sp(sp: bytes) -> list[bytes]:
    return unpack_multi_file(sp[SP_HDR_SIZE + sp_file_offset :], sp_file_count)


for file in jar_all_files:
    file_in = jar_in.read(file) if file in jar_in_files else None
    file_out = jar_out.read(file) if file in jar_out_files else None
    patch_filename = None
    patch_file = None

    if file.endswith(".jar"):
        file_in = unpack_file(file_in) if file_in else None
        file_out = unpack_file(file_out) if file_out else None
    else:
        file_in = UnpackedFile(file_in) if file_in else None
        file_out = UnpackedFile(file_out) if file_out else None

    print(f"Handling jar://{file}")
    crc_in = crc32.iso_hdlc(file_in.data) if file_in else None
    crc_out = crc32.iso_hdlc(file_out.data) if file_out else None

    if file_in and not file_out:
        action = "remove"
    elif not file_in and file_out:
        action = "add"
    elif file_in == file_out:
        action = "copy"
    elif (
        file.endswith(".class")
        or file.endswith("/e.jar")
        or file.endswith("/m.dat")
        or (file.endswith("/s.jar") and jp)
    ):
        action = "bsdiff"
    elif file.endswith("/s.dat") and jp:
        file_in = unpack_file(file_in.data) if file_in else None
        file_out = unpack_file(file_out.data) if file_out else None
        crc_in = crc32.iso_hdlc(file_in.data) if file_in else None
        crc_out = crc32.iso_hdlc(file_out.data) if file_out else None
        action = "unpack_bsdiff"
        min_patcher_version = max(min_patcher_version, (1, 1, 0))
    elif (
        (file.endswith("/s.jar") and not jp)
        or (file.endswith("/s.dat") and not jp)
        or file.endswith("/t.dat")
        or file.endswith("_mes.dat")
        or file.endswith("_mes2.dat")
        or file.endswith("/quest.dat")
        or file.endswith(".gif")
    ):
        action = "replace"
    else:
        print(f"Cannot handle {file}")
        exit_code = 1
        break

    match action:
        case "remove":
            crc_out = None
        case "add":
            crc_in = None
            patch_file = file_out.data
            patch_filename = file
        case "copy":
            pass
            # crc_out = None
        case "replace":
            patch_file = file_out.data
            patch_filename = file
            # crc_in = None
        case "bsdiff" | "unpack_bsdiff":
            patch_file = bsdiff4.diff(file_in.data, file_out.data)
            patch_filename = f"{file}.bsdiff"

    patch = {
        "file": f"jar://{file}",
        "action": action,
    }
    if patch_filename:
        patch["patch"] = patch_filename
    if crc_in:
        patch["crc_in"] = crc_in
    if crc_out:
        patch["crc_out"] = crc_out
    if patch_file:
        patch_zip.writestr(patch_filename, patch_file)
    patches.append(patch)


sp_in_files = unpack_sp(sp_in)
sp_out_files = unpack_sp(sp_out)

for i in range(sp_file_count):
    file_in = sp_in_files[i]
    file_out = sp_out_files[i]
    patch_filename = None
    patch_file = None

    file = f"sp://{i}"
    file_in_unpack = unpack_jar(file_in)
    if file_in_unpack:
        file_in = file_in_unpack
        file_out = unpack_jar(file_out)
        file_type = ".jar"
    else:
        file_type = ".dat"
    file += file_type

    print(f"Handling {file}")
    crc_in = crc32.iso_hdlc(file_in)
    crc_out = crc32.iso_hdlc(file_out)

    if file_in == file_out:
        action = "copy"
    else:
        if i in [0, 2, 3, 14, 15, 23, 34] or jp:
            action = "bsdiff"
        elif i in [9, 10, 11, 12, 13, 19, 22, 29, 35, 37, 38, 40]:
            action = "replace"
        else:
            assert False

    match action:
        case "copy":
            pass
            # crc_out = None
        case "replace":
            patch_file = file_out
            patch_filename = f"sp/{i}.dat"
            # crc_in = None
        case "bsdiff":
            patch_file = bsdiff4.diff(file_in, file_out)
            patch_filename = f"sp/{i}.dat.bsdiff"

    patch = {
        "file": file,
        "action": action,
    }
    if patch_filename:
        patch["patch"] = patch_filename
    if crc_in:
        patch["crc_in"] = crc_in
    if crc_out:
        patch["crc_out"] = crc_out
    if patch_file:
        patch_zip.writestr(patch_filename, patch_file)
    patches.append(patch)


jam["AppSize"] = 0
jam_out = "".join([f"{k} = {v}\n" for k, v in jam.items()])
jam_name: str = app_name
jam_name = jam_name.rsplit(".", maxsplit=1)[0] + ".jam"
print(f"Adding {jam_name}")
patch_zip.writestr(jam_name, jam_out.encode("cp932"))

manifest = {
    "name": "Japanese Upgrade Patch" if jp else "English Localization",
    "game": (
        "Rockman EXE: Phantom of Network" if pon else "Rockman EXE: Legend of Network"
    ),
    "author": "The Rockman EXE Zone",
    "version": version,
    "patcher_version": f"{min_patcher_version[0]}.{min_patcher_version[1]}.{min_patcher_version[2]}",
    "url": "https://forums.therockmanexezone.com/rockman-exe-phantom-of-network-legend-of-network-t-t16777.html",
    "patch": patches,
}
manifest_toml = toml.dumps(manifest)
patch_zip.writestr("manifest.toml", manifest_toml)

if license:
    patch_zip.writestr("license.txt", license)

patch_zip.close()
path_patch.write_bytes(patch_zip_buffer.getvalue())

sys.exit(exit_code)
