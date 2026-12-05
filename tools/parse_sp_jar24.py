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

i = 0
for data in struct.iter_unpack(">II", dat):
	if pon:
		move_id = (data[0] >> 0) & 255
		eff_id = (data[0] >> 8) & 255
		hit_id = (data[0] >> 16) & 255
		wait_cnt = (data[0] >> 24) & 63
		yokoku = (data[0] >> 30) & 3
		noke_pt = (data[1] >> 3) & 3
		kan = (data[1] >> 2) & 1
		ana = (data[1] >> 1) & 1
		bure = (data[1] >> 0) & 1
		waza_kou = (data[1] >> 8) & 255
		stop_time = (data[1] >> 16) & 255
	if lon:
		move_id = (data[0] >> 0) & 511
		eff_id = (data[0] >> 9) & 511
		hit_id = (data[0] >> 18) & 511
		wait_cnt = (data[1] >> 0) & 31
		yokoku = (data[1] >> 5) & 3
		noke_pt = (data[1] >> 7) & 3
		kan = (data[1] >> 9) & 1
		ana = (data[1] >> 10) & 1
		bure = (data[1] >> 11) & 1
		waza_kou = (data[1] >> 12) & 511
		stop_time = (data[1] >> 21) & 767

	print(f"waza {i:3} : move_id={move_id:3}, eff_id={eff_id:3}, hit_id={hit_id:2}, wait_cnt={wait_cnt:2}, yokoku={yokoku}, noke_pt={noke_pt}, kan={kan}, ana={ana}, bure={bure}, waza_kou={waza_kou:3}, stop_time={stop_time:3}")
	i += 1
