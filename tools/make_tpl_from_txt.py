import re
import sys
from argparse import ArgumentParser
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
arg_parser.add_argument("name", type=str)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_txt: Path = args.txt_file
name: str = args.name
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

lines = path_txt.read_text("cp932").splitlines()
for i in range(len(lines) - 1, -1, -1):
	if len(lines[i]) == 0:
		del lines[i]
	else:
		break

print(f"@archive {name}")
print(f"@size {len(lines)}")
print()

for i in range(len(lines)):
	if lines[i]:
		print(f"script {i} {"exepon" if pon else "exelon"} {{")
		print(f'\t"{lines[i]}"')
		print("}")
