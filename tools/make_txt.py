import sys
from argparse import ArgumentParser
from pathlib import Path

from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
arg_parser.add_argument("dat_file", type=Path)
args = arg_parser.parse_args()
path_txt: Path = args.txt_file
path_dat: Path = args.dat_file

txt = path_txt.read_text(encoding="utf-8").splitlines()
tas = parse_text_boxes(txt)
assert len(tas) == 1
ta = tas[0]

dat = b""
for script in ta.scripts:
	assert len(script.elems) <= 1
	if len(script.elems) == 1:
		line = script.elems[0]
	else:
		line = ""
	lines = line.splitlines()
	assert len(lines) <= 1
	if len(lines) == 1:
		line = lines[0]
	else:
		line = ""
	line = line.encode("cp932")
	line += b"\r\n"
	dat += line

path_dat.write_bytes(dat)
