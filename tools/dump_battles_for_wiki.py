import struct
import sys
from argparse import ArgumentParser
from decimal import Decimal
from io import BytesIO
from pathlib import Path

from common import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("jar7", type=Path)
arg_parser.add_argument("jar31", type=Path)
arg_parser.add_argument("jar32", type=Path)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_jar7: Path = args.jar7
path_jar31: Path = args.jar31
path_jar32: Path = args.jar32
jar7 = path_jar7.read_bytes()
jar31 = path_jar31.read_bytes()
jar32 = path_jar32.read_bytes()
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

jar7_io: BytesIO = BytesIO(jar7)

enemies = Constants.PON.enemies if pon else Constants.LON.enemies
enemies_hp = Constants.PON.enemies_hp if pon else Constants.LON.enemies_hp
enemies_obj = Constants.PON.enemies_obj if pon else Constants.LON.enemies_obj
maps = Constants.PON.map_cyber_name if pon else Constants.LON.map_cyber_name
panels = Constants.PON.panels if pon else Constants.LON.panels
ghost_areas = Constants.PON.ghost_areas if pon else Constants.LON.ghost_areas

num_cols = 14
num_battles = 9

fields = []
battles = []
battles_fields = []
map_battles = []

i = 0
for field in struct.iter_unpack(">III", jar32):
    field11 = (field[0] >> 20) & 15
    field12 = (field[1] >> 20) & 15
    field13 = (field[2] >> 20) & 15
    field21 = (field[0] >> 16) & 15
    field22 = (field[1] >> 16) & 15
    field23 = (field[2] >> 16) & 15
    field31 = (field[0] >> 12) & 15
    field32 = (field[1] >> 12) & 15
    field33 = (field[2] >> 12) & 15
    field41 = (field[0] >> 8) & 15
    field42 = (field[1] >> 8) & 15
    field43 = (field[2] >> 8) & 15
    field51 = (field[0] >> 4) & 15
    field52 = (field[1] >> 4) & 15
    field53 = (field[2] >> 4) & 15
    field61 = (field[0] >> 0) & 15
    field62 = (field[1] >> 0) & 15
    field63 = (field[2] >> 0) & 15

    print(f"field {i:3}  :  [{field11:2}][{field21:2}][{field31:2}][{field41:2}][{field51:2}][{field61:2}]")
    print(f"           :  [{field12:2}][{field22:2}][{field32:2}][{field42:2}][{field52:2}][{field62:2}]")
    print(f"           :  [{field13:2}][{field23:2}][{field33:2}][{field43:2}][{field53:2}][{field63:2}]")

    fields.append([
        field11, field21, field31, field41, field51, field61,
        field12, field22, field32, field42, field52, field62,
        field13, field23, field33, field43, field53, field63,
    ])
    i += 1
print()

i = 0
for battle in struct.iter_unpack(">IIII", jar31):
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
	b = []
	if battle[1] != 0:
		b.append(enemy1_x)
		b.append(enemy1_y)
		b.append(enemy1_type)
		b.append(enemy1_level)
		print(f":  ({enemy1_x}, {enemy1_y}) {enemies[enemy1_type][enemy1_level]:12}", end="")
	if battle[2] != 0:
		b.append(enemy2_x)
		b.append(enemy2_y)
		b.append(enemy2_type)
		b.append(enemy2_level)
		print(f":  ({enemy2_x}, {enemy2_y}) {enemies[enemy2_type][enemy2_level]:12}", end="")
	if battle[3] != 0:
		b.append(enemy3_x)
		b.append(enemy3_y)
		b.append(enemy3_type)
		b.append(enemy3_level)
		print(f":  ({enemy3_x}, {enemy3_y}) {enemies[enemy3_type][enemy3_level]:12}", end="")
	print()
	battles.append(b)
	battles_fields.append(field)
	i += 1
print()

cols: list[int] = []
map_cols: list[int] = []
map_rates: list[int] = []

for i in range(num_cols):
	col, = struct.unpack("<I", jar7_io.read(4))
	col >>= 8
	cols.append(col)
	#print(f"color {i:2} = #{col:06X}")

for i in range(len(maps)):
	p_pat, = struct.unpack(">I", jar7_io.read(4))
	col = p_pat & 15
	rate = (p_pat >> 8) & 255
	map_cols.append(col)
	map_rates.append(rate)
	#print(f"{maps[i]:32s}color #{cols[col]:06X} rate {rate}")

for i in range(len(maps)):
	ene_set = list(struct.unpack(">III", jar7_io.read(12)))
	ene = []
	map_battles.append(ene)
	for j in range(num_battles):
		ene.append((ene_set[j // 3] >> (j % 3) * 10) & 1023)
	print(f"{maps[i]:32s}color=#{cols[map_cols[i]]:06X}  rate={map_rates[i]:2}  battles={ene}")
print()
print()

enemy_map_density = {}
enemy_density = {}

for enemy in enemies:
	for e in enemy:
		enemy_map_density[e] = []

def print_battle(b, rate_num, rate_denom, is_ghost):
	battle = battles[b]
	field = fields[battles_fields[b]]
	print("{{Battle")
	print(f"|chance1={rate_num}/{rate_denom}")
	if is_ghost:
		print(f"|condition1=Normal")
		print(f"|chance2=1/3")
		print(f"|condition2=GhostAntenna")
	for k in range(0, len(battle), 4):
		enemy_name = enemies[battle[k+2]][battle[k+3]]
		enemy_hp = enemies_hp[battle[k+2]][battle[k+3]]
		enemy_obj = enemies_obj[battle[k+2]][battle[k+3]]
		print(f"|enemy{k//4+1}={enemy_name}")
		print(f"|enemy{k//4+1}hp={enemy_hp}")
		if enemy_name not in enemy_density:
			enemy_density[enemy_name] = Decimal(0)
		enemy_density[enemy_name] += (Decimal(1) / Decimal(len(battle)//4)) * (Decimal(rate_num) / Decimal(rate_denom))
	print("|battlefield={{BattleField")
	print("|style=" + ("pon" if pon else "lon"))
	for k in range(3*6):
		panel = panels[field[k]]
		if panel == "normal":
			continue
		elif panel.startswith("rockcube"):
			print(f"|object{k%6+1}{k//6+1}=" + ("rockcube-pon" if pon else "rockcube-lon"))
		elif panel == "cache2nd5":
			print(f"|object{k%6+1}{k//6+1}=cacheserver")
		elif panel == "cloud":
			print(f"|object{k%6+1}{k//6+1}=thunderman-cloud-lon")
		else:
			print(f"|panel{k%6+1}{k//6+1}={panel}")
	print("|object22=" + ("megaman-pon" if pon else "megaman-lon"))
	for k in range(0, len(battle), 4):
		x = battle[k]
		y = battle[k+1]
		enemy_obj = enemies_obj[battle[k+2]][battle[k+3]]
		print(f"|object{x}{y}={enemy_obj}")
	print("}}}}")
	print()

for i in range(len(maps)):
	print(f"MAP {i} - {maps[i]}")
	print(f"{maps[i]} is a network area in [[Rockman EXE: " + ("Phantom" if pon else "Legend") + " of Network]].")
	print()
	print(f"==Random Encounters==")

	enemy_density = {}
	btls = []
	rates = []
	for b in map_battles[i]:
		if b in btls:
			rates[btls.index(b)] += 1
		else:
			btls.append(b)
			rates.append(1)
	
	if i in ghost_areas:
		ghost = ghost_areas[i]
		print("===Always===")
	else:
		ghost = None

	for j in range(len(btls)):
		b = btls[j]
		rate = rates[j]
		if ghost is None:
			print_battle(b, rate, num_battles, False)
		else:
			print_battle(b, rate*14, num_battles*15, False)

	if ghost is not None:
		print(f"===After Chapter {ghost[0]-1}===")
		print_battle(ghost[2]+1, 1, 15, True)
		print(f"===After {enemies[ghost[1]][1]}'s Ghost Data===")
		print_battle(ghost[2]+2, 1, 15, True)
		print(f"===After {enemies[ghost[1]][2]}'s Ghost Data===")
		print_battle(ghost[2]+3, 1, 15, True)
	print("[[Category:Areas in " + ("PoN" if pon else "LoN") + "]]")

	for enemy, density in enemy_density.items():
		enemy_map_density[enemy].append((maps[i], density))

	print()
	print()

for enemy, map_density in enemy_map_density.items():
	map_density: list[tuple[str, Decimal]]
	map_density.sort(key=lambda x: x[1], reverse=True)
	print(enemy)
	first = True
	for area, density in map_density:
		if not first:
			print(", ", end="")
		first = False
		print(f"[[{area}]] ({(density*100).quantize(Decimal("0.1"))}%)", end="")
	print()
	print()

for map in maps:
	print(f"[[{map}]]")