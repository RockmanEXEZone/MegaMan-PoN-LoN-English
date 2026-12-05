import re
import sys
from argparse import ArgumentParser
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("j_file", type=Path)
arg_parser.add_argument("name", type=str)
arg_parser.add_argument('--const_ids', nargs="+", type=int)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_j: Path = args.j_file
name: str = args.name
const_ids: list[int] = args.const_ids
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

const_count = 0
for line in path_j.read_text().splitlines():
	match = re.match(r"^\.const\s*\[(\d+)\]\s*=\s*Utf8\s(.+)$", line)
	if match:
		const_num = int(match[1])
		const_count = max(const_num+1, const_count)

print(f"@archive {name}")
print(f"@size {const_count}")
print()

for line in path_j.read_text().splitlines():
	match = re.match(r"^\.const\s*\[(\d+)\]\s*=\s*Utf8\s(.+)$", line)
	if match:
		const_num = int(match[1])
		string = match[2]
		if string[0] == '"' and string[-1] == '"':
			string = string[1:-1]
		if const_num in const_ids:
			print(f"script {const_num} {"exepon" if pon else "exelon"} {{")
			print(f'\t"{string.encode().decode("unicode-escape")}"')
			print("}")
