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
enemies_hp = Constants.PON.enemies_hp
enemies_obj = Constants.PON.enemies_obj
panels = Constants.PON.panels
pon: bool = True
lon: bool = False
num_battles = 10

battles = []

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

	print("{{Battle")
	for k in range(len(battles[i])):
		e = battles[i][k]
		print(f"|enemy{k+1}={enemies[e.type][e.level]}")
		print(f"|enemy{k+1}hp={enemies_hp[e.type][e.level]}")

	print("|battlefield={{BattleField")
	print(f"|style={"pon" if pon else "lon"}")
	for y in range(3):
		for x in range(6):
			p = (field_data[y] >> (20 - 4 * x)) & 15
			p = panels[p]
			if p == "normal":
				continue
			elif p.startswith("rockcube"):
				print(f"|object{x+1}{y+1}=" + ("rockcube-pon" if pon else "rockcube-lon"))
			elif p == "cache2nd5":
				print(f"|object{x+1}{y+1}=cacheserver")
			elif p == "cloud":
				print(f"|object{x+1}{y+1}=thunderman-cloud-lon")
			else:
				print(f"|panel{x+1}{y+1}={p}")
	print("|object22=" + ("megaman-pon" if pon else "megaman-lon"))
	for k in range(len(battles[i])):
		e = battles[i][k]
		print(f"|object{e.x}{e.y}={enemies_obj[e.type][e.level]}")
	print("}}}}")
	print()
