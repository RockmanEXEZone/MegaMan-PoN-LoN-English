import io
import struct
import sys
import zipfile
from argparse import ArgumentParser
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("tpl_file", type=Path)
arg_parser.add_argument("e_file", type=Path)
arg_parser.add_argument("s_file", type=Path)
arg_parser.add_argument("game", type=str.lower, choices=["pon", "lon"])
arg_parser.add_argument("--scenario", action="store_true")
arg_parser.add_argument("--quest", action="store_true")
arg_parser.add_argument("--mail", action="store_true")
arg_parser.add_argument("--common", action="store_true")
arg_parser.add_argument("--make-e-jar", action="store_true")
arg_parser.add_argument("--make-s-jar", action="store_true")
arg_parser.add_argument("--make-multi-s-jar", action="store_true")
args = arg_parser.parse_args()
path_tpl: Path = args.tpl_file
path_e: Path = args.e_file
path_s: Path = args.s_file
is_scenario: bool = args.scenario
is_quest: bool = args.quest
is_mail: bool = args.mail
is_common: bool = args.common
make_e_jar: bool = args.make_e_jar
make_s_jar: bool = args.make_s_jar
make_multi_s_jar: bool = args.make_multi_s_jar
assert is_scenario or is_quest or is_mail or is_common
pon: bool = args.game == "pon"
lon: bool = args.game == "lon"
assert pon ^ lon

num_files_in_s = 5 if pon else 6
num_strings_in_sub_s = 100 if pon else 120

tpl = path_tpl.read_text(encoding="utf-8").splitlines()
tas = parse_text_archives(tpl)
assert len(tas) == 1
ta = tas[0]


# Generate e and s
e = io.BytesIO()
s = io.BytesIO()
strings = []
e.write(struct.pack(">I", len(ta.scripts) - 1))
for script in ta.scripts[1:]:
    e.write(struct.pack(">I", len(script.elems)))
for script in ta.scripts:
    if script is None:
        continue
    for elem in script.elems:
        if isinstance(elem, str):
            continue  # todo
        p = [0, 0, 0, 0]
        if elem.idA is not None:
            p[0] = elem.idA
        if elem.idB is not None:
            p[1] = elem.idB
        if elem.idC is not None:
            p[2] = elem.idC
        if elem.idD is not None:
            p[3] = elem.idD
        if elem.is_msg:
            lines = elem.msg.splitlines()
            string = b""
            for l in range(3):
                line = lines[l] if l < len(lines) else ""
                try:
                    line = line.encode("cp932")
                except Exception as ex:
                    print(ex)
                    print(line)
                    sys.exit(1)
                while len(line) < 30:
                    line += b"\0"
                if len(line) > 30:
                    print(f'Line overrun: "{lines[l]}"')
                    sys.exit(1)
                string += line
            if string in strings:
                s_idx = strings.index(string)
            else:
                s_idx = len(strings)
                strings.append(string)
            if is_scenario:
                p[elem.msg_type_slot] = 0
            if is_quest:
                p[elem.msg_type_slot] = 1
            if is_mail:
                p[elem.msg_type_slot] = 2
            if is_common:
                p[elem.msg_type_slot] = 3
            p[elem.msg_id_slot] = s_idx
        event = elem.type.value
        for param in elem.params:
            p[param.slot] = param.value
        if pon:
            event |= (p[0] << 2) | (p[1] << 8) | (p[2] << 16) | (p[3] << 26)
            e.write(struct.pack(">I", event))
        elif lon:
            event |= (p[0] << 10) | (p[1] << 20)
            e.write(struct.pack(">I", event))
            event = (p[2] << 0) | (p[3] << 15)
            e.write(struct.pack(">I", event))


def build_data_jar(file: bytes) -> bytes:
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(
        zip_buffer,
        mode="a",
        compression=zipfile.ZIP_DEFLATED,
        allowZip64=False,
        compresslevel=9,
    ) as zip:
        zip.writestr("data.dat", file)
    return zip_buffer.getvalue()


if make_multi_s_jar:
    s_subs = []
    for i in range(num_files_in_s):
        if i < num_files_in_s - 1:
            strings_sub = strings[i * num_strings_in_sub_s : (i + 1) * num_strings_in_sub_s]
        else:
            strings_sub = strings[i * num_strings_in_sub_s :]
        s_sub_io = io.BytesIO()
        for line in strings_sub:
            s_sub_io.write(line)
        zip = build_data_jar(s_sub_io.getvalue())
        s_subs.append(zip)
        s.write(struct.pack(">I", len(zip)))
    for s_sub in s_subs:
        s.write(s_sub)
elif make_s_jar:
    for line in strings:
        s.write(line)
    zip = build_data_jar(s.getvalue())
    s = io.BytesIO(zip)
else:
    for line in strings:
        s.write(line)

if make_e_jar:
    e = build_data_jar(e.getvalue())
    e = io.BytesIO(e)

e = e.getvalue()
s = s.getvalue()

path_e.write_bytes(e)
if s:
    path_s.write_bytes(s)
