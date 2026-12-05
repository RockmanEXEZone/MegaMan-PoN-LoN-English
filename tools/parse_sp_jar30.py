import struct
import sys
from argparse import ArgumentParser
from decimal import Decimal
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
chips = Constants.PON.chip_ids if pon else Constants.LON.chip_ids
first_navi = 21

enemies_hp = []

e_data = []
for x in struct.iter_unpack(">5I" if pon else ">6I", dat):
	e_data.append(list(x))

for i in range(len(enemies)):
	enemies_hp.append([])
	for j in range(4):
		data = e_data[i * 4 + j]
		hp = (data[0] & 511) * 10
		enemies_hp[i].append(hp)
		waza_zoku = [
			(data[0] >> 9) & 7,
			(data[0] >> 12) & 7,
			(data[0] >> 15) & 7,
			(data[0] >> 18) & 7,
		]
		zenny = (data[0] >> 21) * 10
		zoku = data[1] & 7
		pow = [
			((data[1] >> 3) & 63) * 10,
			((data[1] >> 9) & 63) * 10,
			((data[1] >> 15) & 63) * 10,
			((data[1] >> 21) & 63) * 10,
		]
		if pon:
			waza_id = [
				(data[2] >> 0) & 255,
				(data[2] >> 8) & 255,
				(data[2] >> 16) & 255,
				(data[2] >> 24) & 255,
			]
		if lon:
			waza_id = [
				((data[2] >> 0) & 255) + 50,
				((data[2] >> 8) & 255) + 50,
				((data[2] >> 16) & 255) + 50,
				((data[2] >> 24) & 255) + 50,
			]
		if pon:
			drop_tip = [
				(data[3] >> 0) & 511,
				(data[3] >> 9) & 511,
				(data[4] >> 0) & 511,
				(data[4] >> 9) & 511,
			]
		if lon:
			drop_tip = [
				(data[3] >> 0) & 1023,
				(data[3] >> 10) & 1023,
				(data[4] >> 0) & 1023,
				(data[4] >> 10) & 1023,
			]
		if lon:
			motion = [
				((data[5] >> 0) & 255) + 100,
				((data[5] >> 8) & 255) + 100,
				((data[5] >> 16) & 255) + 100,
				((data[5] >> 24) & 255) + 100,
			]
		if pon:
			print(f"[{i:2}][{j}] {enemies[i][j]:14}\t: hp={hp}, waza_zoku={waza_zoku}, zoku={zoku}, pow={pow}, waza_id={waza_id}, drop_tip={drop_tip}")
		if lon:
			print(f"[{i:2}][{j}] {enemies[i][j]:14}\t: hp={hp}, waza_zoku={waza_zoku}, zoku={zoku}, pow={pow}, waza_id={waza_id}, drop_tip={drop_tip}, motion={motion}")

print(f"{"Enemy":16}{"Reward":16}{"Busting LV.":16}{"Chance"}")
for i in range(len(enemies)):
	for j in range(4):
		print("-"*16 + "-"*16 + "-"*16 + "-"*8)
		data = e_data[i * 4 + j]
		zenny = (data[0] >> 21) * 10
		if pon:
			drop_chip = [
				(data[3] >> 0) & 511,
				(data[3] >> 9) & 511,
				(data[4] >> 0) & 511,
				(data[4] >> 9) & 511,
			]
		if lon:
			drop_chip = [
				(data[3] >> 0) & 1023,
				(data[3] >> 10) & 1023,
				(data[4] >> 0) & 1023,
				(data[4] >> 10) & 1023,
			]
		print(f"{enemies[i][j]:16}{f"{zenny}z":16}{"1 - S":16}100%")
		print(f"{"":16}{"1 BugFrag":16}{"1 - S":16}{min(Decimal(100), Decimal((9 + enemies_hp[i][j]//10) * 100)/Decimal(80))}%")
		if i >= first_navi:
			if pon:
				ranges = [[11, 11], [10, 10], [8, 9], [6, 7]]
			if lon:
				ranges = [[11, 11], [9, 10], [7, 8], [5, 6]]
			if j < 3 and drop_chip[0] != 0:
				ranges = [[1, 11], [1, 11], [1, 11], [1, 11]]
				drop_chip[1] = 0
				drop_chip[2] = 0
				drop_chip[3] = 0

			# print(drop_chip, ranges)
			for k in range(4-1):
				if drop_chip[k] == 0:
					continue
				if drop_chip[k] == drop_chip[k+1]:
					ranges[k+1] = [ranges[k+1][0], ranges[k][1]]
					drop_chip[k] = 0
			# print(drop_chip, ranges)
			for k in range(4):
				for l in range(2):
					ranges[k][l] = "S" if ranges[k][l] >= 11 else str(ranges[k][l])
				if ranges[k][0] == ranges[k][1]:
					ranges[k] = ranges[k][0]
				else:
					ranges[k] = f"{ranges[k][0]} - {ranges[k][1]}"
			for k in range(4-1, -1, -1):
				if drop_chip[k] != 0:
					print(f"{"":16}{chips[drop_chip[k]].replace("_", " "):16}{ranges[k]:16}100%")
		else:
			# print(drop_chip)
			for k in range(4-1):
				if drop_chip[k] == 0:
					continue
				if drop_chip[k] == drop_chip[k+1]:
					drop_chip[k] = 0
			# print(drop_chip)
			first_chip = True
			for k in range(1, 12):
				lv = str(k)
				pct = 45 + k*5
				chip = ""
				match k:
					case 5:
						if lon:
							chip = chips[drop_chip[3]] if drop_chip[3] != 0 else ""
					case 6:
						if pon:
							chip = chips[drop_chip[3]] if drop_chip[3] != 0 else ""
						if lon:
							chip = ""
					case 7:
						if pon:
							chip = ""
						if lon:
							chip = chips[drop_chip[2]] if drop_chip[2] != 0 else ""
					case 8:
						if pon:
							chip = chips[drop_chip[2]] if drop_chip[2] != 0 else ""
						if lon:
							chip = ""
					case 9:
						if pon:
							chip = ""
						if lon:
							chip = chips[drop_chip[1]] if drop_chip[1] != 0 else ""
					case 10:
						if pon:
							chip = chips[drop_chip[1]] if drop_chip[1] != 0 else ""
						if lon:
							chip = ""
					case 11:
						chip = chips[drop_chip[0]] if drop_chip[0] != 0 else ""
						lv = "S"
				if first_chip and (chip == chips[0] or chip == ""):
					continue
				first_chip = False
				print(f"{"":16}{chip.replace("_", " "):16}{lv:16}{pct}%")

		#print(f"\tzenny: {zenny}")
		#print(f"\tchip 0: {chips[drop_chip[0]].replace("_", " ") if drop_chip[0] > 0 else "-"}")
		#print(f"\tchip 1: {chips[drop_chip[1]].replace("_", " ") if drop_chip[1] > 0 else "-"}")
		#print(f"\tchip 2: {chips[drop_chip[2]].replace("_", " ") if drop_chip[2] > 0 else "-"}")
		#print(f"\tchip 3: {chips[drop_chip[3]].replace("_", " ") if drop_chip[3] > 0 else "-"}")