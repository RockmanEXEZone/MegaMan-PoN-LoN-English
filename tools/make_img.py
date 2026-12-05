import re
import struct
import sys
from argparse import ArgumentParser
from pathlib import Path


arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
arg_parser.add_argument("img_file", type=Path)
args = arg_parser.parse_args()
path_txt: Path = args.txt_file
path_img: Path = args.img_file

lines = path_txt.read_text().splitlines()

imgs: list[tuple[int, int, int, int, int, int]] = []
for line in lines:
	line_strip = re.sub(r"\s|//.*", "", line)
	if len(line_strip) == 0:
		continue
	
	match = re.match(r"id=(\d+),x=(\d+),y=(\d+),w=(\d+),h=(\d+),dx=(-?\d+),dy=(-?\d+)", line_strip)
	if match is None:
		print(f"cannot parse: {line}")
		sys.exit(1)

	id = int(match[1])
	x = int(match[2])
	y = int(match[3])
	w = int(match[4])
	h = int(match[5])
	dx = int(match[6])
	dy = int(match[7])
	
	if id != len(imgs):
		print(f"expected id={len(imgs)}, got id={id}")
		sys.exit(1)
	imgs.append((x, y, w, h, dx, dy))

img = struct.pack(">I", len(imgs))
for i in imgs:
	img += struct.pack(">IIIIii", *i)

path_img.write_bytes(img)
