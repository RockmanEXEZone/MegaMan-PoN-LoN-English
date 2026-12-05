import re
import struct
import sys
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

arg_parser = ArgumentParser()
arg_parser.add_argument("chip_dat_file", type=Path)
arg_parser.add_argument("abcde_txt_file", type=Path)
arg_parser.add_argument("game", type=str.lower, choices=["pon", "lon"])
args = arg_parser.parse_args()
path_chip: Path = args.chip_dat_file
path_abcde: Path = args.abcde_txt_file
pon: bool = args.game == "pon"
lon: bool = args.game == "lon"
assert pon ^ lon

chip_dat = BytesIO(path_chip.read_bytes())
txt = path_abcde.read_text(encoding="utf-8").splitlines()

abcde_id = 0
for line in txt:
	match = re.match(r"\s*(\d+)\s*(?://.+)?", line)
	if match is None:
		print(f"syntax error: {line}")
		sys.exit(1)
	chip_id = int(match[1])
	if pon:
		chip_dat.seek(chip_id * 8 + 1)
		chip_dat.write(struct.pack("B", abcde_id))
	if lon:
		chip_dat.seek(chip_id * 12)
		chip_vars = list(struct.unpack(">III", chip_dat.read(12)))
		chip_vars[1] &= ~(255 << 6)
		chip_vars[1] |= (abcde_id << 6)
		chip_dat.seek(chip_id * 12)
		chip_dat.write(struct.pack(">III", *chip_vars))
	abcde_id += 1

path_chip.write_bytes(chip_dat.getvalue())
