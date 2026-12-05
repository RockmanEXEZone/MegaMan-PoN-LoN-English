import sys
from argparse import ArgumentParser
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("quest_txt_file", type=Path)
arg_parser.add_argument("id", type=int)
arg_parser.add_argument("t_file", type=Path)
args = arg_parser.parse_args()
path_quest_txt: Path = args.quest_txt_file
quest_id: int = args.id
path_t: Path = args.t_file

quest_txt = path_quest_txt.read_text(encoding="utf-8").splitlines()
quest_tas = parse_text_boxes(quest_txt)
script = quest_tas[0].scripts[quest_id - 1]

t = b""

quest_name = script.elems[0].splitlines()[2].encode("cp932")
while len(quest_name) < 30:
	quest_name += b"\0"
t += quest_name

quest_desc = script.elems[1:]
for i in range(len(quest_desc)):
	q = quest_desc[i]
	q = q.replace("[", "")
	q = q.replace("]", "")
	lines = q.splitlines()
	while len(lines) < 3:
		lines.append("")
	for j in range(len(lines)):
		lines[j] = lines[j].encode("cp932")
		while len(lines[j]) < 30:
			lines[j] += b"\0"
		t += lines[j]

while len(t) < 0x186:
	l = "\uff04".encode("cp932")
	while len(l) < 90:
		l += b"\0"
	t += l

path_t.write_bytes(t)
