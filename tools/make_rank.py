import re
import sys
from argparse import ArgumentParser
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

from common import *


@dataclass
class Enemy:
	type: int
	level: int
	x: int
	y: int
	line_num: int

	def __repr__(self) -> str:
		return f"{Constants.PON.enemies[self.type][self.level]} @ {self.x},{self.y}"


@dataclass
class Panel:
	type: int

	def __repr__(self) -> str:
		return Constants.PON.panels[self.type]


@dataclass
class Battle:
	enemies: list[Enemy] = field(default_factory=list)
	panels: list[list[Panel]] = field(default_factory=list)
	has_cache_2nd: bool = False


@dataclass
class ParseError(Exception):
	message: str


arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
args = arg_parser.parse_args()
path_txt: Path = args.txt_file

lines: list[str] = path_txt.read_text().splitlines()

battles: list[Battle | None] = [None for _ in range(10)]
battle: Battle | None = None


def finish_battle(battle: Battle):
	if len(battle.panels) == 0:
		for _ in range(3):
			battle.panels = [
				[Panel(Constants.PON.panels.index("normal"))] * 6 for _ in range(3)
			]
	if len(battle.panels) != 3:
		ParseError("Too few field rows; need 3")
	if len(battle.enemies) < 1:
		ParseError("No enemies in battle")
	for e in battle.enemies:
		panel_name: str = Constants.PON.panels[battle.panels[e.y - 1][e.x - 1].type]
		if panel_name.startswith("rockcube"):
			raise ParseError(
				f"RockCube @ {e.x},{e.y} overlaps enemy on line {e.line_num}"
			)
	if battle.has_cache_2nd:
		for i in range(5):
			(x, y) = [(5, 1), (5, 3), (6, 1), (6, 2), (6, 3)][i]
			p = [11, 12, 13, 14, 15][i]
			if Constants.PON.panels[battle.panels[y - 1][x - 1].type] != "normal":
				ParseError(f"Failed to set special panel @ {x},{y} for Cache2nd")
			battle.panels[y - 1][x - 1] = p


try:
	for l in range(1, len(lines) + 1):
		line = lines[l - 1]
		if line.isspace():
			continue

		m = re.match(r"\s*BATTLE\s+(\d+):?", line)
		if m:
			if battle:
				finish_battle(battle)
			battle = Battle()
			battle_idx = int(m[1]) - 1
			if battle_idx < 0 or battle_idx >= 10:
				raise Exception(f"Battle index {battle_idx} invalid")
			if battles[battle_idx]:
				raise Exception(f"Duplicate battle {battle_idx}")
			battles[battle_idx] = battle
			rockcube_id = 2
			continue
		elif not battle:
			continue

		m = re.match(r"\s*(\w+)\s*@\s*\(?\s*(\d+)\s*,\s*(\d+)", line)
		if m:
			enemy_name = m[1]
			enemy_x = int(m[2])
			enemy_y = int(m[3])
			if enemy_x < 4 or enemy_x > 6:
				raise ParseError(f"Enemy x = {enemy_x} invalid")
			if enemy_y < 1 or enemy_y > 3:
				raise ParseError(f"Enemy y = {enemy_y} invalid")
			if len(battle.enemies) >= 3:
				raise ParseError(f"Too many enemies in battle")
			for e in battle.enemies:
				if e.x == enemy_x and e.y == enemy_y:
					raise ParseError(
						f"Enemy @ {enemy_x},{enemy_y} overlaps enemy on line {e.line_num}"
					)
			for enemy_type in range(len(Constants.PON.enemies)):
				try:
					enemy_level = list(
						map(str.upper, Constants.PON.enemies[enemy_type])
					).index(enemy_name.upper())
					break
				except ValueError:
					pass
			else:
				raise ParseError(f"Unknown enemy {enemy_name}")
			is_cache_2nd = Constants.PON.enemies[enemy_type][enemy_level].startswith(
				"Cache2nd"
			)
			if is_cache_2nd:
				if battle.has_cache_2nd:
					ParseError("More than one Cache2nd")
				if enemy_x != 5 or enemy_y != 2:
					ParseError("")
			enemy = Enemy(enemy_type, enemy_level, enemy_x, enemy_y, l)
			for e in battle.enemies:
				if e.type == enemy_type and enemy_type <= 20 and e.level != enemy_level:
					raise ParseError(
						f"Different level of same virus type on line {e.line_num}"
					)
			battle.enemies.append(enemy)
			battle.has_cache_2nd = is_cache_2nd
			continue

		m = re.match(
			r"\s*\[(.)\]\s*\[(.)\]\s*\[(.)\]\s*\[(.)\]\s*\[(.)\]\s*\[(.)\]", line
		)
		if m:
			if len(battle.panels) >= 3:
				raise ParseError(f"Too many field rows; need 3")
			panels = []
			for x in range(1, 6 + 1):
				try:
					panel_name = {
						" ": "normal",
						"_": "normal",
						"B": "broken",
						"C": "cracked",
						"X": "none",
						"L": "lava",
						"G": "grass",
						"I": "ice",
						"P": "poison",
						"H": "holy",
						"R": "rockcube",
					}[m[x].upper()]
				except ValueError:
					raise ParseError(f"Unknown panel type [{m[x]}]")
				if (
					len(battle.panels) + 1 == 2
					and x == 2
					and (panel_name == "none" or panel_name == "rockcube")
				):
					raise ParseError(f"MegaMan's panel obstructed")
				if panel_name == "rockcube":
					if rockcube_id == 0:
						raise ParseError(f"Max 2 RockCubes")
					panel_name += str(rockcube_id)
					rockcube_id -= 1
					panel_type = list(map(str.upper, Constants.PON.panels)).index(
						panel_name.upper()
					)
					print(panel_name, panel_type)
				panel_type = list(map(str.upper, Constants.PON.panels)).index(
					panel_name.upper()
				)
				panel = Panel(panel_type)
				panels.append(panel)
			battle.panels.append(panels)
			continue
except ParseError as e:
	sys.exit(f"Error on line {l}: {e.message}")

if battle:
	finish_battle(battle)

if len(battles) != 10:
	print("Too few battles; need 10")
print(battles)

battle_io = BytesIO()
for battle in battles:
	enemy_data = [0, 0, 0]
	for i in range(len(battle.enemies)):
		e = battle.enemies[i]
		enemy_data[i] = e.level + (e.type << 2) + ((e.y - 1) << 8) + ((e.x - 1) << 12)
	battle_io.write(struct.pack(">III", *enemy_data))
for battle in battles:
	field_data = [0, 0, 0]
	for i in range(3):
		r = battle.panels[i]
		field_data[i] = (r[0].type << 20) + (r[1].type << 16) + (r[2].type << 12) + (r[3].type << 8) + (r[4].type << 4) + r[5].type
	battle_io.write(struct.pack(">III", *field_data))

battle_data = battle_io.getvalue()
print(len(battle_data))

print(f"0x{str.join("", [f"{b:02X}" for b in battle_data])}")