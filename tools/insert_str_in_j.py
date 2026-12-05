import re
import sys
from argparse import ArgumentParser
from pathlib import Path

from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("txt_file", type=Path)
arg_parser.add_argument("j_file_in", type=Path)
arg_parser.add_argument("j_file_out", type=Path)
args = arg_parser.parse_args()
path_txt: Path = args.txt_file
path_j_in: Path = args.j_file_in
path_j_out: Path = args.j_file_out

txt = path_txt.read_text(encoding="utf-8").splitlines()
tas = parse_text_boxes(txt)
assert len(tas) == 1
ta = tas[0]


lines = path_j_in.read_text(encoding="utf-8").splitlines()
for l in range(len(lines)):
	line = lines[l]
	match = re.match(r"^\.const\s*\[(\d+)\]\s*=\s*Utf8\s(.+)$", line)
	if match:
		const_num = int(match[1])
		if const_num < len(ta.scripts):
			script = ta.scripts[const_num]
			if script is not None:
				if match[2].startswith('"') or re.search(r"\s", script.elems[0]) is not None:
					line = f'.const [{const_num}] = Utf8 "{script.elems[0]}"'
				else:
					line = f'.const [{const_num}] = Utf8 {script.elems[0]}'
			else:
				continue
		else:
			continue
		line = line.encode("unicode_escape").decode()
		# super janky replace \uabcd with \uABCD
		while True:
			match = re.search(r"\\u([a-f][0-9a-f]{3}|[0-9a-f]{1}[a-f][0-9a-f]{2}|[0-9a-f]{2}[a-f][0-9a-f]{1}|[0-9a-f]{3}[a-f])", line)
			if match is not None:
				line = line.replace(match[0], f"\\u{match[1].upper()}")
			else:
				break
		# janky hotfix
		line = line.replace(r"%%", r"\\")
	lines[l] = line

path_j_out.write_text(str.join("\n", lines) + "\n", encoding="utf-8")
