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

num_cols = 14
num_battles = 9
maps = Constants.PON.map_cyber_name if pon else Constants.LON.map_cyber_name

cols: list[int] = []
map_cols: list[int] = []
map_rates: list[int] = []

for i in range(num_cols):
	col, = struct.unpack("<I", dat_io.read(4))
	col >>= 8
	cols.append(col)
	print(f"color {i:2} = #{col:06X}")

for i in range(len(maps)):
	p_pat, = struct.unpack(">I", dat_io.read(4))
	col = p_pat & 15
	rate = (p_pat >> 8) & 255
	map_cols.append(col)
	map_rates.append(rate)
	#print(f"{maps[i]:32s}color #{cols[col]:06X} rate {rate}")

for i in range(len(maps)):
	ene_set = list(struct.unpack(">III", dat_io.read(12)))
	ene = []
	for j in range(num_battles):
		ene.append((ene_set[j // 3] >> (j % 3) * 10) & 1023)
	print(f"{maps[i]:32s}color=#{cols[map_cols[i]]:06X}", end="")
	if pon:
		print(f"  rate={map_rates[i]:2}", end="")
	print(f"  battles={ene}")
