import ast
import struct
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from common import *

arg_parser = ArgumentParser()
arg_parser.add_argument("attr_py")
args = arg_parser.parse_args()

path = Path(args.attr_py)
if path.is_file():
	entries: list[dict] = ast.literal_eval(path.read_text())
else:
	entries: list[dict] = ast.literal_eval(args.attr_py)

stackmap_io = BytesIO()

stackmap_io.write(struct.pack(">h", len(entries)))
for entry in entries:
	stackmap_io.write(struct.pack(">h", entry["code_offset"]))
	for x in ["locals", "stack"]:
		stackmap_io.write(struct.pack(">h", len(entry[x])))
		for tagtype in entry[x]:
			tag = StackMapEntryTypeTag[tagtype["tag"]]
			stackmap_io.write(struct.pack(">b", tag.value))
			if "index" in tagtype:
				stackmap_io.write(struct.pack(">h", tagtype["index"]))

b = stackmap_io.getvalue()

print(f"b'{"".join([fr"\x{x:02X}" for x in b])}'")
