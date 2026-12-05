import sys
from argparse import ArgumentParser
from pathlib import Path

from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
arg_parser.add_argument("s_file", type=Path)
arg_parser.add_argument("--line-length", type=int, default=30)
arg_parser.add_argument("--line-count", type=int, default=None)
arg_parser.add_argument("--box-count", type=int, default=None)
args = arg_parser.parse_args()
path_txt: Path = args.txt_file
path_s: Path = args.s_file
line_length: int = args.line_length
line_count: int | None = args.line_count
box_count: int | None = args.box_count

txt = path_txt.read_text(encoding="utf-8").splitlines()
tas = parse_text_boxes(txt)
assert len(tas) == 1
ta = tas[0]

max_box_count = 0
max_line_count = 0
for script in ta.scripts:
	if script is None:
		continue
	max_box_count = max(max_box_count, len(script.elems))
	for elem in script.elems:
		max_line_count = max(max_line_count, len(elem.splitlines()))

if line_count is None:
	line_count = max_line_count
else:
	assert max_line_count <= line_count

if box_count is None:
	box_count = max_box_count
else:
	assert max_box_count <= box_count

s = b""
for script in ta.scripts:
	for b in range(box_count):
		lines = []
		if script is not None and b < len(script.elems):
			lines = script.elems[b].splitlines()
		for l in range(line_count):
			line = b""
			if l < len(lines):
				try:
					line = lines[l].encode("cp932")
				except Exception as ex:
					print(ex)
					print(lines[l])
			while len(line) < line_length:
				line += b"\0"
			s += line

path_s.write_bytes(s)
