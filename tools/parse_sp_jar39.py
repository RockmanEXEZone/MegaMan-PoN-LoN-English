import struct
import sys
from argparse import ArgumentParser
from pathlib import Path

from common import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("file", type=Path)
args = arg_parser.parse_args()
path_file: Path = args.file
dat = path_file.read_bytes()

i = 0
for data in struct.iter_unpack(">II", dat):
	kidou_x_sp = (data[0] >> 0) & 63
	kidou_y_sp = (data[0] >> 6) & 63
	tuika_waza1 = (data[0] >> 12) & 511
	tuika_waza2 = (data[0] >> 21) & 511
	ata_hit = (data[1] >> 0) & 3
	kidou_param1 = (data[1] >> 3) & 511
	kidou_param2 = (data[1] >> 12) & 511

	print(f"kidou {i:3} : kidou_x_sp={kidou_x_sp:2}, kidou_y_sp={kidou_y_sp:2}, tuika_waza1={tuika_waza1:3}, tuika_waza2={tuika_waza2:3}, ata_hit={ata_hit}, kidou_param1={kidou_param1:3}, kidou_param2={kidou_param2:3}")
	i += 1
