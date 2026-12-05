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
for field in struct.iter_unpack(">III", dat):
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
	i += 1
