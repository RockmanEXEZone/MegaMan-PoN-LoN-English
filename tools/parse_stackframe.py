import ast
import struct
from argparse import ArgumentParser
from io import BytesIO

from common import *

arg_parser = ArgumentParser()
arg_parser.add_argument("attr_bytes")
args = arg_parser.parse_args()
stackmap_bytes: bytes = ast.literal_eval(args.attr_bytes)
stackmap_io = BytesIO(stackmap_bytes)

num_entries, = struct.unpack(">h", stackmap_io.read(2))
entries: list[dict] = []
for i in range(num_entries):
	entry = {
		"code_offset": 0,
		"locals": [],
		"stack": [],
	}
	entry["code_offset"], = struct.unpack(">h", stackmap_io.read(2))
	for x in ["locals", "stack"]:
		num, = struct.unpack(">h", stackmap_io.read(2))
		for j in range(num):
			tag, = struct.unpack(">b", stackmap_io.read(1))
			tag = StackMapEntryTypeTag(tag)
			tagtype = {
				"tag": tag.name
			}
			if tag == StackMapEntryTypeTag.OBJECT or tag == StackMapEntryTypeTag.NEWOBJECT:
				tagtype["index"], = struct.unpack(">h", stackmap_io.read(2))
			entry[x].append(tagtype)
	entries.append(entry)

print(entries)
