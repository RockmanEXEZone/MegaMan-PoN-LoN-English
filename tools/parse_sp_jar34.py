import struct
import sys
from argparse import ArgumentParser
from io import BytesIO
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
dat_io = BytesIO(dat)

chips = Constants.PON.chip_ids if pon else Constants.LON.chip_ids
skills = Constants.PON.skill_ids if pon else Constants.LON.skill_ids

num_shops = 8 if pon else 9

item_count = [] * num_shops
for i in range(num_shops):
	x = [0] * 12
	x[3], x[2], x[1], x[0], x[7], x[6], x[5], x[4], x[11], x[10], x[9], x[8] = struct.unpack(">BBBBBBBBBBBB", dat_io.read(12))
	item_count.append(x)
for i in range(num_shops):
	print(f"shop {i}:")
	for j in range(12):
		x, = struct.unpack(">I", dat_io.read(4))
		type = x & 15
		value = (x >> 4) & 1023
		price = (x >> 14) & 65535
		match type:
			case 0:
				item_str = chips[value].replace("_", " ")
			case 1:
				item_str = f"{value * 10} Zennys"
			case 2:
				item_str = f"{value} BugFrags"
			case 3:
				item_str = f"{skills[value]}"
			case 4:
				item_str = f"FullEnergy"
			case 5:
				item_str = f"RegUP{value}"
			case 6:
				item_str = f"HP Memory"
			case 7:
				item_str = f"SkillSlot+3"
			case 8:
				item_str = f"Unlocker"
			case _:
				item_str = f"type {type}, value {value}"
		if (i < 6 if pon else i < 7):
			price_str = f"{price} Zennys"
		else:
			price_str = f"{price} BugFrags"
		print(f"\t{item_str} @ {price_str} x{item_count[i][j]}")
