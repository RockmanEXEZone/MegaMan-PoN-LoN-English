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
for data in struct.iter_unpack(">III", dat):
	if pon:
		param = [
			(data[0] >> 0) & 255,
			(data[0] >> 8) & 255,
			(data[0] >> 16) & 255,
			(data[0] >> 24) & 255,
			(data[1] >> 0) & 255,
			(data[1] >> 8) & 255,
			(data[1] >> 16) & 255,
			(data[1] >> 24) & 255,
			(data[2] >> 0) & 255,
			(data[2] >> 8) & 255,
			(data[2] >> 16) & 255,
			(data[2] >> 24) & 255,
		]
	if lon:
		param = [
			(data[0] >> 0) & 31,
			(data[0] >> 5) & 31,
			(data[0] >> 10) & 31,
			(data[0] >> 15) & 15,
			(data[0] >> 19) & 3,
			(data[1] >> 0) & 255,
			(data[1] >> 8) & 255,
			(data[1] >> 16) & 63,
			(data[2] >> 0) & 511,
			(data[2] >> 9) & 63,
			(data[2] >> 15) & 127,
			(data[2] >> 22) & 511,
		]

	print(f"kou {i:3} : param[0]={param[0]:2}, param[1]={param[1]:2}, param[2]={param[2]}, param[3]={param[3]}, param[4]={param[4]}, param[5]={param[5]:3}, param[6]={param[6]:2}, param[7]={param[7]:2}, param[8]={param[8]:3}, param[9]={param[9]:2}, param[10]={param[10]}, param[11]={param[11]:3}")
	i += 1
