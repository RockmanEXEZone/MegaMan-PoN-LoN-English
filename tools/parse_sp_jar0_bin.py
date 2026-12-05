import struct
import sys
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from common import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("file", type=Path)
args = arg_parser.parse_args()
path_file: Path = args.file
dat = path_file.read_bytes()

i = 0
for sprite in struct.iter_unpack(">iiiiii", dat[4:]):
	print(f"id={i}, x={sprite[0]}, y={sprite[1]}, w={sprite[2]}, h={sprite[3]}, dx={sprite[4]}, dy={sprite[5]}")
	i += 1
