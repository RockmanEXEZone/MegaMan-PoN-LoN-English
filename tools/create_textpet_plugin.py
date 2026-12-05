from argparse import ArgumentParser
from pathlib import Path

from common import *
from text_archive import *

arg_parser = ArgumentParser()
arg_parser.add_argument("--pon", "--PoN", action="store_true")
arg_parser.add_argument("--lon", "--LoN", action="store_true")
args = arg_parser.parse_args()
pon: bool = args.pon
lon: bool = args.lon
assert pon ^ lon

game = "exepon" if pon else "exelon"
full = "Rockman EXE: Phantom of Network" if pon else "Rockman EXE: Legend of Network"
commands = COMMANDS_PON if pon else COMMANDS_LON
constants = Constants.PON if pon else Constants.LON
enums = {}

print("[CommandDatabase]")
print(f"name = {game}")
print("splt = msg")

for cmd in commands:
    print()
    print()
    print()
    print("[Command]")
    print(f"name = {cmd.name}")
    if pon:
        mask = 3
        base = cmd.type.value
        if cmd.idA is not None:
            mask |= 0x3F << 2
            base |= cmd.idA << 2
        if cmd.idB is not None:
            mask |= 0xFF << 8
            base |= cmd.idB << 8
        if cmd.idC is not None:
            mask |= 0x3FF << 16
            base |= cmd.idC << 16
        if cmd.idD is not None:
            mask |= 0x1F << 26
            base |= cmd.idD << 26
        print(
            f"mask = {(mask >> 24) & 0xFF:02X} {(mask >> 16) & 0xFF:02X} {(mask >> 8) & 0xFF:02X} {(mask >> 0) & 0xFF:02X}"
        )
        print(
            f"base = {(base >> 24) & 0xFF:02X} {(base >> 16) & 0xFF:02X} {(base >> 8) & 0xFF:02X} {(base >> 0) & 0xFF:02X}"
        )
    elif lon:
        mask1 = 1023
        mask2 = 0
        base1 = cmd.type.value
        base2 = 0
        if cmd.idA is not None:
            mask1 |= 1023 << 10
            base1 |= cmd.idA << 10
        if cmd.idB is not None:
            mask1 |= 2047 << 20
            base1 |= cmd.idB << 20
        if cmd.idC is not None:
            mask2 |= 32767 << 0
            base2 |= cmd.idC << 0
        if cmd.idD is not None:
            mask2 |= 65535 << 15
            base2 |= cmd.idD << 15
        print(
            f"mask = {(mask1 >> 24) & 0xFF:02X} {(mask1 >> 16) & 0xFF:02X} {(mask1 >> 8) & 0xFF:02X} {(mask1 >> 0) & 0xFF:02X} {(mask2 >> 24) & 0xFF:02X} {(mask2 >> 16) & 0xFF:02X} {(mask2 >> 8) & 0xFF:02X} {(mask2 >> 0) & 0xFF:02X}"
        )
        print(
            f"base = {(base1 >> 24) & 0xFF:02X} {(base1 >> 16) & 0xFF:02X} {(base1 >> 8) & 0xFF:02X} {(base1 >> 0) & 0xFF:02X} {(base2 >> 24) & 0xFF:02X} {(base2 >> 16) & 0xFF:02X} {(base2 >> 8) & 0xFF:02X} {(base2 >> 0) & 0xFF:02X}"
        )
    if any(p.name == "face" for p in cmd.params):
        print("mugs = face")
    elif cmd.is_msg:
        print("mugs =")

    for param in cmd.params:
        print()
        print("[Parameter]")
        print(f"name = {param.name}")
        if pon:
            match param.slot:
                case 0:
                    print(f"offs = 0.2")
                    print(f"bits = 6")
                case 1:
                    print(f"offs = 0.8")
                    print(f"bits = 8")
                case 2:
                    print(f"offs = 0.16")
                    print(f"bits = 10")
                case 3:
                    print(f"offs = 0.26")
                    print(f"bits = 31")
        elif lon:
            match param.slot:
                case 0:
                    print(f"offs = 0.10")
                    print(f"bits = 10")
                case 1:
                    print(f"offs = 0.20")
                    print(f"bits = 11")
                case 2:
                    print(f"offs = 4.0")
                    print(f"bits = 15")
                case 3:
                    print(f"offs = 4.15")
                    print(f"bits = 16")
        if param.enum is not None:
            for name in constants.__dict__:
                x = getattr(constants, name)
                if isinstance(x, list):
                    x = {k: v for k, v in enumerate(x)}
                if x == param.enum:
                    name = game + "-" + name.replace("_", "-").lower()
                    print(f"valn = {name}")
                    if name not in enums:
                         enums[name] = x
                    break

for name, enum in enums.items():
    print()
    print()
    print()
    print(f"[TableFile]")
    print(f"name={name}")
    for k, v in enum.items():
        if max(enum.keys()) > 0xFF:
            print(f"{(int(k) >> 0) & 0xFF:02X}{(int(k) >> 8) & 0xFF:02X}={v}")
        else:
            print(f"{int(k):02X}={v}")


print()
print()
print()
print("[Game]")
print(f"name = {game}")
print(f"full = {full}")
print(f"cdbs = {game}")
print("tblf = cp932")
if len(enums) > 0:
    print("vals = " + str.join(",", enums.keys()))
