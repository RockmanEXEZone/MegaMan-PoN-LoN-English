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

enemies = Constants.PON.enemies if pon else Constants.LON.enemies

i = 0
for battle in struct.iter_unpack(">IIII", dat):
	field = battle[0]
	enemy1_level = battle[1] & 3
	enemy2_level = battle[2] & 3
	enemy3_level = battle[3] & 3
	enemy1_type = (battle[1] >> 2) & 63
	enemy2_type = (battle[2] >> 2) & 63
	enemy3_type = (battle[3] >> 2) & 63
	enemy1_y = ((battle[1] >> 8) & 15) + 1
	enemy2_y = ((battle[2] >> 8) & 15) + 1
	enemy3_y = ((battle[3] >> 8) & 15) + 1
	enemy1_x = ((battle[1] >> 12) & 15) + 1
	enemy2_x = ((battle[2] >> 12) & 15) + 1
	enemy3_x = ((battle[3] >> 12) & 15) + 1
	print(f"battle {i:3}  :  field {field:2}  ", end="")
	if battle[1] != 0:
		print(f":  ({enemy1_x}, {enemy1_y}) {enemies[enemy1_type][enemy1_level]:12}", end="")
	if battle[2] != 0:
		print(f":  ({enemy2_x}, {enemy2_y}) {enemies[enemy2_type][enemy2_level]:12}", end="")
	if battle[3] != 0:
		print(f":  ({enemy3_x}, {enemy3_y}) {enemies[enemy3_type][enemy3_level]:12}", end="")
	print()
	i += 1
