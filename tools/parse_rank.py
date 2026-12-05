import struct
from argparse import ArgumentParser
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from common import *


@dataclass
class Enemy:
	type: int
	level: int
	x: int
	y: int


arg_parser = ArgumentParser()
arg_parser.add_argument("file", type=Path)
args = arg_parser.parse_args()
path_file: Path = args.file

dat = path_file.read_bytes()
dat_io = BytesIO(dat)

enemies = Constants.PON.enemies
panels = Constants.PON.panels
num_battles = 10

battles = []

print("[ ] = Normal Panel")
print("[C] = Cracked Panel")
print("[B] = Broken Panel")
print("[X] = Hole Panel")
print("[L] = Lava Panel")
print("[G] = Grass Panel")
print("[I] = Ice Panel")
print("[P] = Poison Panel")
print("[S] = Holy Panel")
print("[R] = RockCube")

for i in range(num_battles):
	enemy_data = list(struct.unpack(">III", dat_io.read(12)))
	battle = []
	for j in range(len(enemy_data)):
		if enemy_data[j] == 0:
			break
		e = Enemy(
			level=enemy_data[j] & 3,
			type=(enemy_data[j] >> 2) & 63,
			x=((enemy_data[j] >> 12) & 15) + 1,
			y=((enemy_data[j] >> 8) & 15) + 1,
		)
		battle.append(e)
	battles.append(battle)

for i in range(num_battles):
	field_data = list(struct.unpack(">III", dat_io.read(12)))

	print()
	print()
	print(f"BATTLE {i+1}:")
	print()
	for e in battles[i]:
		print(f"{enemies[e.type][e.level]} @ {e.x},{e.y}")

	print()
	for y in range(3):
		for x in range(6):
			p = (field_data[y] >> (20 - 4 * x)) & 15
			p = panels[p]
			p = {
				"normal": " ",
				"broken": "B",
				"cracked": "C",
				"none": "X",
				"lava": "L",
				"grass": "G",
				"ice": "I",
				"poison": "P",
				"holy": "H",
				"rockcube1": "R",
				"rockcube2": "R",
				"cache2nd1": " ",
				"cache2nd2": " ",
				"cache2nd3": " ",
				"cache2nd4": " ",
				"cache2nd5": " ",
			}[p]
			print(f"[{p}]", end="")
		print()
print()