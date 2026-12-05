import struct
import sys
from argparse import ArgumentParser
from pathlib import Path

from common import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("file", type=Path)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_file: Path = args.file
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

dat = path_file.read_bytes()

chips = Constants.PON.chip_ids if pon else Constants.LON.chip_ids
trader_len = 283 if pon else 544
traders = ["Chip Trader", "Chip Trader Special", "BugFrag Trader"]

i = 0
for trader_list in struct.iter_unpack(f">{trader_len}I", dat):
	print(traders[i])
	for c in trader_list:
		print(f"\t{chips[c].replace("_", " ")}")
	print()
	i += 1
