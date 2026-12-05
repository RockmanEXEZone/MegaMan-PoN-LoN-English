import struct
import sys
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("m_file", type=Path)
arg_parser.add_argument("--overlay", type=Path)
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
path_m: Path = args.m_file
path_overlay: Path = args.overlay
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

chips = Constants.PON.chip_ids if pon else Constants.LON.chip_ids
maps_real = Constants.PON.map_real_name if pon else Constants.LON.map_real_name
maps_cyber = Constants.PON.map_cyber_name if pon else Constants.LON.map_cyber_name
skills = Constants.PON.skill_ids if pon else Constants.LON.skill_ids

m = path_m.read_bytes()
m_io = BytesIO(m)

if pon and path_overlay:
	m_overlay = path_overlay.read_bytes()
	m_overlay_io = BytesIO(m_overlay)
	for i in range(len(maps_cyber)):
		m_io.seek(836 + i * 48 + 32)
		m_overlay_io.seek(836 + i * 12)
		m_io.write(m_overlay_io.read(12))

if pon:
	item_flg = []
	for i in range(len(maps_cyber)):
		print(f"{maps_cyber[i]}:")

		m_io.seek(4148 + i * 4)
		flg, = struct.unpack(">I", m_io.read(4))
		item_flg = [
			(flg >> 0) & 1,
			(flg >> 1) & 1,
			(flg >> 2) & 1,
			(flg >> 3) & 1,
		]
		tobi_flg = [
			(flg >> 4) & 3,
			(flg >> 6) & 3,
		]
		chara_flg = [
			(flg >> 8) & 3,
			(flg >> 10) & 3,
			(flg >> 12) & 3,
			(flg >> 14) & 3,
		]

		if path_overlay:
			for j in range(4):
				m_overlay_io.seek(1664 + j)
				map_idx, = struct.unpack(">B", m_overlay_io.read(1))
				if map_idx == i:
					item_flg[3] = 1

		m_io.seek(836 + i * 48)

		m_warp = [0] * 4
		m_warp[1], m_warp[0], m_warp[3], m_warp[2] = struct.unpack(">HHHH", m_io.read(8))
		if m_warp[0] < 100 and (m_warp[0] != 0 or i == 15):
			print(f"\twarp {0} -> {maps_real[m_warp[0]]}, jack out")
			pass
		for j in range(0, 4):
			if j == 0 and m_warp[j] < 100:
				continue
			if m_warp[j] == 0:
				continue
			warp_idx = m_warp[j] >> 8
			warp_map = m_warp[j] & 255
			if j == 0:
				warp_map -= 100
			print(f"\twarp {j} -> {maps_cyber[warp_map]}, warp {warp_idx}")

		for j in range(4):
			item, = struct.unpack(">I", m_io.read(4))
			if item == 0:
				continue
			item = [
				item & 31,
				(item >> 5) & 511,
				(item >> 14) & 31,
				(item >> 19) & 31,
			]
			match item[0]:
				case 0:
					item_str = chips[item[1]].replace("_", " ")
				case 1:
					item_str = f"{item[1] * 10} Zennys"
				case 2:
					item_str = f"{item[1]} BugFrags"
				case 3:
					item_str = f"{skills[item[1] * 5]}"
				case 4:
					item_str = f"FullEnergy"
				case 5:
					item_str = f"RegUP{item[1]}"
				case 6:
					item_str = f"HP Memory"
				case 7:
					item_str = f"SkillSlot+3"
				case _:
					item_str = f"type {item[0]}, value {item[1]}"
			if item_flg[j] == 0:
				flag_str = "inactive"
			else:
				flag_str = "active"
			print(f"\titem {j} -> {item_str} @ ({item[2]},{item[3]}) [{flag_str}]")
