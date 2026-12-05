import math
import struct
import sys
import zipfile
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("s_file", type=Path)
arg_parser.add_argument("name", type=str)
arg_parser.add_argument("--line-split", type=int, default=30)
arg_parser.add_argument("--line-count", type=int, default=3)
arg_parser.add_argument("--box-count", type=int, default=1)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_s: Path = args.s_file
name: str = args.name
line_split: int = args.line_split
line_count: int = args.line_count
box_count: int = args.box_count
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

# Read strings
s_sizes = []
s_full = path_s.read_bytes()
s = BytesIO(s_full)
if path_s.suffix == ".jar":
    with zipfile.ZipFile(s) as zip_file:
        s_full = zip_file.read("data.dat")
elif path_s.suffix == ".dat" and s_full[5*4:5*4+2] == b"PK":
    s_full = b""
    for i in range(5):
        s_sizes.append(struct.unpack(">I", s.read(4))[0])
    for i in range(5):
        s_sub = BytesIO(s.read(s_sizes[i]))
        with zipfile.ZipFile(s_sub) as zip_file:
            s_full += zip_file.read("data.dat")

dump = []

script_num = 0
box_num = 0
script_empty = True
while s.tell() < len(s_full):
    string = s.read(line_split * line_count)
    if len(string) == 0:
        break

    lines = [
        string[i * line_split : (i + 1) * line_split] for i in range(line_count)
    ]
    lines = [
        l.decode("cp932").replace("\0", "")
        for l in lines
    ]

    for i in reversed(range(line_count)):
        if len(lines[i]) == 0:
            lines.pop()
        else:
            break
    if len(lines) > 0:
        script_empty = False
        if box_num == 0:
            dump.append(f"script {script_num} {"exepon" if pon else "exelon"} {{")
        dump.append(f"\tmsg")
        dump.append(f'\t"""')
        for l in lines:
            dump.append(f"\t{l}")
        dump.append(f'\t"""')
    box_num += 1
    if box_num >= box_count:
        if not script_empty:
            dump.append("}")
        box_num = 0
        script_num += 1
        script_empty = True

print(f"@archive {name}")
print(f"@size {math.ceil(len(s_full) / (line_split * line_count * box_count))}")
print()
for d in dump:
    print(d)
