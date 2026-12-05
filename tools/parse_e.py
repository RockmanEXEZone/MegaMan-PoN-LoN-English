import struct
import sys
from argparse import ArgumentParser
from io import BytesIO
from pathlib import Path

from common import *
from text_archive import *

sys.stdout.reconfigure(encoding="utf-8")

arg_parser = ArgumentParser()
arg_parser.add_argument("e_file", type=Path)
arg_parser.add_argument("s_file", type=Path)
arg_parser.add_argument("name", type=str)
arg_parser.add_argument("--scenario", action="store_true")
arg_parser.add_argument("--quest", action="store_true")
arg_parser.add_argument("--mail", action="store_true")
arg_parser.add_argument("--common", action="store_true")
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
arg_parser.add_argument("--replace_mail_ext", action="store_true")
arg_parser.add_argument("--replace_options", action="store_true")
args = arg_parser.parse_args()
path_e: Path = args.e_file
path_s: Path = args.s_file
name: str = args.name
is_scenario: bool = args.scenario
is_quest: bool = args.quest
is_mail: bool = args.mail
is_common: bool = args.common
replace_mail_ext: bool = args.replace_mail_ext
replace_options: bool = args.replace_options
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

script_game = "exepon" if pon else "exelon"
commands = COMMANDS_PON if pon else COMMANDS_LON
constants = Constants.PON if pon else Constants.LON

# Unpack .jar in memory
e = path_e.read_bytes()
if path_e.suffix == ".jar":
    e = unpack_file(e).data
e = BytesIO(e)

# Read strings
s_sizes = []
s = path_s.read_bytes()
if path_s.suffix == ".jar" or (path_s.suffix == ".dat" and s[0] == 0):
    s = s = unpack_file(s).data
else:
    s = s

strings = []
for i in range(len(s) // 90):
    lines = s[i * 90 : (i + 1) * 90]
    lines = lines[:30], lines[30:60], lines[60:]
    lines = [l.decode("cp932").replace("\0", "") for l in lines]
    for i in reversed(range(3)):
        if len(lines[i]) == 0:
            lines.pop()
        else:
            break
    strings.append(lines)


(event_cnt,) = struct.unpack(">I", e.read(4))
event_siz = []
for _ in range(event_cnt):
    event_siz.append(struct.unpack(">I", e.read(4))[0])

print(f"@archive {name}")
print(f"@size {event_cnt+1}")
print()
for i in range(event_cnt):
    print(f"script {i+1} {script_game} {{")
    for _ in range(event_siz[i]):
        if pon:
            (event_dat,) = struct.unpack(">I", e.read(4))
            a = event_dat >> 2 & 63
            b = event_dat >> 8 & 255
            c = event_dat >> 16 & 1023
            d = event_dat >> 26 & 31
            e_set = event_dat & 3
        elif lon:
            (event_dat1, event_dat2) = struct.unpack(">II", e.read(8))
            a = event_dat1 >> 10 & 1023
            b = event_dat1 >> 20 & 2047
            c = event_dat2 >> 0 & 32767
            d = event_dat2 >> 15 & 65535
            e_set = event_dat1 & 1023
        abcd = [a, b, c, d]

        found_cmd = None
        for cmd in commands:
            if e_set != cmd.type.value: continue
            if cmd.idA is not None and cmd.idA != a: continue
            if cmd.idB is not None and cmd.idB != b: continue
            if cmd.idC is not None and cmd.idC != c: continue
            if cmd.idD is not None and cmd.idD != d: continue
            if cmd.name.endswith("Ext"): continue
            found_cmd = cmd
        cmd = found_cmd

        # Clone command
        cmd = cmd.copy()
        for param in cmd.params:
            param.value = abcd[param.slot]
            if replace_options and cmd.name == "cmdJumpIfYes" and param.name == "options":
                param.value = 0
        if cmd.is_msg:
            mes_type = abcd[cmd.msg_type_slot]
            mes_id = abcd[cmd.msg_id_slot]
            if (
                (constants.mes_types[mes_type] == "scenario" and is_scenario)
                or (constants.mes_types[mes_type] == "quest" and is_quest)
                or (constants.mes_types[mes_type] == "mail" and is_mail)
                or (constants.mes_types[mes_type] == "common" and is_common)
            ):
                print(cmd.to_tpl())
                if len(strings[mes_id]) > 1:
                    print('\t"""')
                    for line in strings[mes_id]:
                        print(f"\t{line}")
                    print('\t"""')
                else:
                    print(f'\t"{strings[mes_id][0]}"')
            elif replace_mail_ext and constants.mes_types[mes_type] == "mail":
                print(cmd.to_tpl())
                print(f"\t\"Placeholder {constants.mes_types[mes_type]} {mes_id}\"")
            else:
                cmd.name += "Ext"
                print(cmd.to_tpl())
                print(f"\t\ttype = {constants.mes_types[mes_type]}")
                print(f"\t\tid = {mes_id}")
        else:
            print(cmd.to_tpl())
    print("}")
