import copy
import re
import sys
import traceback
from dataclasses import dataclass, field
from enum import Enum

from common import *


class CommandType(Enum):
    msg = 0
    efc = 1
    cmd = 2
    end = 3


@dataclass
class Parameter:
    slot: int
    name: str
    enum: dict[int, str] | list[str] = field(default_factory=list)
    rev_enum: dict[str, int] = field(init=False, default_factory=dict)
    value: int = 0

    def __post_init__(self):
        if isinstance(self.enum, list):
            enum_list = self.enum
            self.enum = {}
            for x in range(len(enum_list)):
                self.enum[x] = enum_list[x]
        for x, y in self.enum.items():
            self.rev_enum[y] = x

    def get_value(self) -> int | str:
        return self.enum.get(self.value, self.value)

    def set_value(self, value):
        self.value = int(self.rev_enum.get(value, value))


@dataclass
class Command:
    type: CommandType
    idA: int | None
    name: str
    params: list[Parameter] = field(default_factory=list)
    idB: int | None = None
    idC: int | None = None
    idD: int | None = None
    is_msg: bool = False
    msg_type_slot: int | None = None
    msg_id_slot: int | None = None
    msg: str | None = None

    def copy(self):
        cmd = copy.copy(self)
        cmd.params = []
        for i in range(len(self.params)):
            cmd.params.append(copy.copy(self.params[i]))
        return cmd

    def __repr__(self) -> str:
        tpl = self.name
        for param in self.params:
            tpl += f" {param.name}={param.get_value()}"
        if self.is_msg:
            tpl += " " + self.msg.replace("\n", "\\n")
        return tpl

    def to_tpl(self) -> str:
        tpl = f"\t{self.name}"
        for param in self.params:
            tpl += f"\n\t\t{param.name} = {param.get_value()}"
        return tpl


@dataclass
class Script:
    game: str | None = None
    elems: list[Command | str] = field(default_factory=list)

    def to_tpl(self) -> str:
        tpl = ""
        for elem in self.elems:
            if len(tpl) > 0:
                tpl += "\n"
            if isinstance(elem, str):
                if "\n" in elem:
                    lines = elem.splitlines()
                    tpl += '\t"""'
                    for line in lines:
                        tpl += f"\t{line}"
                    tpl += '\t"""'
                else:
                    tpl += f'\t"{elem}"'
            else:
                tpl += elem.to_tpl()
        return tpl


@dataclass
class TextArchive:
    name: str | None = None
    scripts: list[Script | None] = field(default_factory=list)

    def to_tpl(self) -> str:
        tpl = f"@archive {self.name}"
        tpl += f"\n@size {len(self.scripts)}"
        first = True
        for i in range(len(self.scripts)):
            script: Script | None = self.scripts[i]
            if script is not None:
                if first:
                    tpl += "\n"
                    first = False
                tpl += f"\nscript {i}"
                if script.game is not None:
                    tpl += f" {script.game}"
                tpl += f" {{\n{script.to_tpl()}\n}}"
        return tpl


COMMANDS_PON = [
    Command(
        CommandType.msg,
        None,
        "msg",
        [Parameter(0, "face", enum=Constants.PON.face_ids)],
        is_msg=True,
        msg_type_slot=1,
        msg_id_slot=2,
    ),
    Command(
        CommandType.msg,
        None,
        "msgExt",
        [
            Parameter(0, "face", enum=Constants.PON.face_ids),
            Parameter(1, "type", enum=Constants.PON.mes_types),
            Parameter(2, "id"),
        ],
    ),
    Command(CommandType.efc, 0, "efcClear", []),
    Command(CommandType.efc, 1, "efcFillHalfBlack", []),
    Command(CommandType.efc, 2, "efcFillHalfWhite", []),
    Command(CommandType.efc, 3, "efcFlashFullWhite", []),
    Command(CommandType.efc, 4, "efcFillFullBlack", []),
    Command(CommandType.efc, 5, "efcFillFullWhite", []),
    Command(CommandType.efc, 6, "efcFadeOutBlack", [Parameter(1, "start")]),
    Command(CommandType.efc, 7, "efcFadeInBlack", [Parameter(1, "start")]),
    Command(CommandType.efc, 8, "efcJackIn", []),
    Command(CommandType.efc, 9, "efcShake", []),
    Command(CommandType.efc, 10, "efcWait", [Parameter(1, "frames")]),
    Command(CommandType.efc, 11, "efcAudioStop", [], idB=0),
    Command(CommandType.efc, 11, "efcAudioPlay", [Parameter(2, "id")], idB=1),
    Command(CommandType.efc, 12, "efcNewMail", []),
    Command(CommandType.efc, 13, "efcExplode", [Parameter(1, "x"), Parameter(2, "y")]),
    Command(
        CommandType.efc,
        14,
        "efcTitleCard",
        [Parameter(1, "frames")],
        is_msg=True,
        msg_type_slot=3,
        msg_id_slot=2,
    ),
    Command(
        CommandType.efc,
        14,
        "efcTitleCardExt",
        [
            Parameter(3, "type", enum=Constants.PON.mes_types),
            Parameter(2, "id"),
            Parameter(1, "frames"),
        ],
    ),
    Command(
        CommandType.cmd,
        0,
        "cmdTalkFlagSet",
        [
            Parameter(1, "map", enum=Constants.PON.map_real_name),
            Parameter(2, "npc"),
            Parameter(3, "flag"),
        ],
    ),
    Command(
        CommandType.cmd,
        0,
        "cmdTalkFlagInc",
        [Parameter(1, "map", enum=Constants.PON.map_real_name), Parameter(2, "npc")],
        idD=10,
    ),
    Command(
        CommandType.cmd,
        1,
        "cmdNetFlagSet",
        [
            Parameter(1, "net", enum=Constants.PON.map_cyber_name),
            Parameter(2, "id", enum=Constants.PON.net_flags),
            Parameter(3, "value"),
        ],
    ),
    Command(
        CommandType.cmd,
        3,
        "cmdEnableMove",
        [
            Parameter(1, "map", enum=Constants.PON.map_real_name),
            Parameter(3, "value"),
        ],
        idC=0,
    ),
    Command(
        CommandType.cmd,
        3,
        "cmdEnableJackIn",
        [
            Parameter(1, "map", enum=Constants.PON.map_real_name),
            Parameter(3, "value"),
        ],
        idC=1,
    ),
    Command(
        CommandType.cmd,
        4,
        "cmdSetTalkFaces",
        [
            Parameter(1, "face1", enum=Constants.PON.face_ids),
            Parameter(2, "face2", enum=Constants.PON.face_ids),
            Parameter(3, "face3", enum=Constants.PON.face_ids),
        ],
    ),
    Command(
        CommandType.cmd,
        5,
        "cmdJumpIfYes",
        [
            Parameter(2, "script"),
        ],
    ),
    Command(
        CommandType.cmd,
        6,
        "cmdGiveChip",
        [Parameter(2, "chip", enum=Constants.PON.chip_ids)],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        6,
        "cmdTakeChip",
        [Parameter(2, "chip", enum=Constants.PON.chip_ids)],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        7,
        "cmdGiveZenny",
        [Parameter(2, "amountTimes100")],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        7,
        "cmdTakeZenny",
        [Parameter(2, "amountTimes100")],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        8,
        "cmdGiveBugFrags",
        [Parameter(2, "amount")],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        8,
        "cmdTakeBugFrags",
        [Parameter(2, "amount")],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        9,
        "cmdGiveSkill",
        [Parameter(2, "skill", enum=Constants.PON.skill_ids)],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        9,
        "cmdTakeSkill",
        [Parameter(2, "skill", enum=Constants.PON.skill_ids)],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        10,
        "cmdSetPlayerPos",
        [Parameter(1, "x"), Parameter(2, "y"), Parameter(3, "direction")],
    ),
    Command(
        CommandType.cmd,
        11,
        "cmdJump",
        [Parameter(2, "script")],
    ),
    Command(
        CommandType.cmd,
        12,
        "cmdGiveRegMem",
        [Parameter(1, "mb")],
    ),
    Command(
        CommandType.cmd,
        13,
        "cmdReceiveMail",
        [Parameter(1, "mail")],
    ),
    Command(
        CommandType.cmd,
        14,
        "cmdNaviFlagInc",
        [Parameter(1, "flag")],
    ),
    Command(
        CommandType.cmd,
        15,
        "cmdEnableSkillEditor",
    ),
    Command(
        CommandType.cmd,
        16,
        "cmdGiveHPMem",
    ),
    Command(
        CommandType.cmd,
        17,
        "cmdGiveSkillSlot",
    ),
    Command(
        CommandType.cmd,
        18,
        "cmdGiveFolder",
    ),
    Command(
        CommandType.cmd,
        19,
        "cmdClearQuest",
    ),
    Command(
        CommandType.cmd,
        20,
        "cmdClearScenario",
    ),
    Command(
        CommandType.cmd,
        21,
        "cmdJackOut",
    ),
    Command(
        CommandType.cmd,
        22,
        "cmdSetSprite0",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        23,
        "cmdSetSprite1",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        24,
        "cmdSetSprite2",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        25,
        "cmdSetSprite3",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        26,
        "cmdStartBattle",
        [Parameter(2, "battle"), Parameter(1, "navi"), Parameter(3, "canLose")],
    ),
    Command(
        CommandType.cmd,
        27,
        "cmdStartBattleGauntlet",
        [Parameter(1, "gauntlet"), Parameter(3, "canLose")],
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfZennyAtLeast",
        [Parameter(2, "amountTimes100"), Parameter(1, "script")],
        idD=0,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=1,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfStandardLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=2,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfMegaLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=3,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfGigaLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=4,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfBugFragsAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=5,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfNaviFlag",
        [Parameter(2, "flagPacked"), Parameter(1, "script")],
        idD=6,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfBattleWon",
        [Parameter(1, "script")],
        idD=7,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfChipInPack",
        [Parameter(2, "chip", enum=Constants.PON.chip_ids), Parameter(1, "script")],
        idD=8,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVarAtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=9,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestVarAtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=10,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVarEquals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=11,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestVarEquals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=12,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfStoryComplete",
        [Parameter(1, "script")],
        idD=13,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestComplete",
        [Parameter(1, "script")],
        idD=14,
    ),
    Command(
        CommandType.cmd,
        29,
        "cmdChangeRealWorld",
        [Parameter(1, "map", enum=Constants.PON.map_real_name)],
        idC=0,
    ),
    Command(
        CommandType.cmd,
        29,
        "cmdChangeRealWorldAndContinue",
        [Parameter(1, "map", enum=Constants.PON.map_real_name)],
        idC=1,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarInc",
        idB=0,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarDec",
        idB=1,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarSet",
        [Parameter(2, "value")],
        idB=2,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarInc",
        idB=0,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarDec",
        idB=1,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarSet",
        [Parameter(2, "value")],
        idB=2,
    ),
    Command(
        CommandType.cmd,
        32,
        "cmdSetGauntletBattle",
        [Parameter(1, "gauntlet"), Parameter(3, "num"), Parameter(2, "battle")],
    ),
    Command(CommandType.end, 0, "endToField", idB=0),
    Command(CommandType.end, 0, "endToTalk1", idB=1),
    Command(CommandType.end, 0, "endToTalk2", idB=2),
    Command(CommandType.end, 0, "endChapter", idB=3),
    Command(CommandType.end, 1, "endToShop", [Parameter(1, "shop")]),
    Command(CommandType.end, 2, "endToChipTrader", [Parameter(1, "trader")]),
    Command(CommandType.end, 3, "endToTraderResult", [Parameter(1, "trader")]),
    Command(CommandType.end, 4, "endToRanking"),
    Command(CommandType.end, 5, "endToSkillElementChanger"),
]

COMMANDS_LON = [
    Command(
        CommandType.msg,
        None,
        "msg",
        [Parameter(0, "face", enum=Constants.LON.face_ids)],
        is_msg=True,
        msg_type_slot=1,
        msg_id_slot=2,
    ),
    Command(
        CommandType.msg,
        None,
        "msgExt",
        [
            Parameter(0, "face", enum=Constants.LON.face_ids),
            Parameter(1, "type", enum=Constants.LON.mes_types),
            Parameter(2, "id"),
        ],
    ),
    Command(CommandType.efc, 0, "efcClear", []),
    Command(CommandType.efc, 1, "efcFillHalfBlack", []),
    Command(CommandType.efc, 2, "efcFillHalfWhite", []),
    Command(CommandType.efc, 3, "efcFlashFullWhite", []),
    Command(CommandType.efc, 4, "efcFillFullBlack", []),
    Command(CommandType.efc, 5, "efcFillFullWhite", []),
    Command(CommandType.efc, 6, "efcFadeOutBlack", [Parameter(1, "start")]),
    Command(CommandType.efc, 7, "efcFadeInBlack", [Parameter(1, "start")]),
    Command(CommandType.efc, 8, "efcJackIn", []),
    Command(CommandType.efc, 9, "efcShake", []),
    Command(CommandType.efc, 10, "efcWait", [Parameter(1, "frames")]),
    Command(CommandType.efc, 11, "efcAudioStop", [], idB=0),
    Command(CommandType.efc, 11, "efcAudioPlay", [Parameter(2, "id")], idB=1),
    Command(CommandType.efc, 12, "efcNewMail", []),
    Command(CommandType.efc, 13, "efcExplode", [Parameter(1, "x"), Parameter(2, "y")]),
    Command(
        CommandType.efc,
        14,
        "efcTitleCard",
        [Parameter(1, "frames")],
        is_msg=True,
        msg_type_slot=3,
        msg_id_slot=2,
    ),
    Command(
        CommandType.efc,
        14,
        "efcTitleCardExt",
        [
            Parameter(3, "type", enum=Constants.LON.mes_types),
            Parameter(2, "id"),
            Parameter(1, "frames"),
        ],
    ),
    Command(
        CommandType.efc,
        15,
        "efcWarp",
        [
            Parameter(1, "x"),
            Parameter(2, "y"),
        ],
    ),
    Command(
        CommandType.cmd,
        0,
        "cmdTalkFlagSet",
        [
            Parameter(1, "map", enum=Constants.LON.map_real_name),
            Parameter(2, "npc"),
            Parameter(3, "flag"),
        ],
    ),
    Command(
        CommandType.cmd,
        0,
        "cmdTalkFlagInc",
        [Parameter(1, "map", enum=Constants.LON.map_real_name), Parameter(2, "npc")],
        idD=10,
    ),
    Command(
        CommandType.cmd,
        1,
        "cmdNetFlagSet",
        [
            Parameter(1, "net", enum=Constants.LON.map_cyber_name),
            Parameter(2, "id", enum=Constants.LON.net_flags),
            Parameter(3, "value"),
        ],
    ),
    Command(
        CommandType.cmd,
        3,
        "cmdEnableMove",
        [
            Parameter(1, "map", enum=Constants.LON.map_real_name),
            Parameter(3, "value"),
        ],
        idC=0,
    ),
    Command(
        CommandType.cmd,
        3,
        "cmdEnableJackIn",
        [
            Parameter(1, "map", enum=Constants.LON.map_real_name),
            Parameter(3, "value"),
        ],
        idC=1,
    ),
    Command(
        CommandType.cmd,
        4,
        "cmdSetTalkFaces",
        [
            Parameter(1, "face1", enum=Constants.LON.face_ids),
            Parameter(2, "face2", enum=Constants.LON.face_ids),
            Parameter(3, "face3", enum=Constants.LON.face_ids),
        ],
    ),
    Command(
        CommandType.cmd,
        5,
        "cmdJumpIfYes",
        [
            Parameter(2, "script"),
            Parameter(1, "options"), # Added in TL
        ],
    ),
    Command(
        CommandType.cmd,
        6,
        "cmdGiveChip",
        [Parameter(2, "chip", enum=Constants.LON.chip_ids)],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        6,
        "cmdTakeChip",
        [Parameter(2, "chip", enum=Constants.LON.chip_ids)],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        7,
        "cmdGiveZenny",
        [Parameter(2, "amountTimes100")],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        7,
        "cmdTakeZenny",
        [Parameter(2, "amountTimes100")],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        8,
        "cmdGiveBugFrags",
        [Parameter(2, "amount")],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        8,
        "cmdTakeBugFrags",
        [Parameter(2, "amount")],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        9,
        "cmdGiveSkill",
        [Parameter(2, "skill", enum=Constants.LON.skill_ids)],
        idB=0,
    ),
    Command(
        CommandType.cmd,
        9,
        "cmdTakeSkill",
        [Parameter(2, "skill", enum=Constants.LON.skill_ids)],
        idB=1,
    ),
    Command(
        CommandType.cmd,
        10,
        "cmdSetPlayerPos",
        [Parameter(1, "x"), Parameter(2, "y"), Parameter(3, "direction")],
    ),
    Command(
        CommandType.cmd,
        11,
        "cmdJump",
        [Parameter(2, "script")],
    ),
    Command(
        CommandType.cmd,
        12,
        "cmdGiveRegMem",
        [Parameter(1, "mb")],
    ),
    Command(
        CommandType.cmd,
        14,
        "cmdNaviFlagInc",
        [Parameter(1, "flag")],
    ),
    Command(
        CommandType.cmd,
        15,
        "cmdEnableSkillEditor",
    ),
    Command(
        CommandType.cmd,
        16,
        "cmdGiveHPMem",
    ),
    Command(
        CommandType.cmd,
        17,
        "cmdGiveSkillSlot",
    ),
    Command(
        CommandType.cmd,
        18,
        "cmdGiveFolder",
    ),
    Command(
        CommandType.cmd,
        19,
        "cmdClearQuest",
    ),
    Command(
        CommandType.cmd,
        20,
        "cmdClearScenario",
    ),
    Command(
        CommandType.cmd,
        21,
        "cmdJackOut",
    ),
    Command(
        CommandType.cmd,
        22,
        "cmdSetSprite0",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        23,
        "cmdSetSprite1",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        24,
        "cmdSetSprite2",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        25,
        "cmdSetSprite3",
        [Parameter(1, "sprite"), Parameter(2, "x"), Parameter(3, "y")],
    ),
    Command(
        CommandType.cmd,
        26,
        "cmdStartBattle",
        [Parameter(2, "battle"), Parameter(1, "navi"), Parameter(3, "canLose")],
    ),
    Command(
        CommandType.cmd,
        27,
        "cmdStartBattleGauntlet",
        [Parameter(1, "gauntlet"), Parameter(3, "canLose")],
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfZennyAtLeast",
        [Parameter(2, "amountTimes100"), Parameter(1, "script")],
        idD=0,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=1,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfStandardLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=2,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfMegaLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=3,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfGigaLibraryAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=4,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfBugFragsAtLeast",
        [Parameter(2, "amount"), Parameter(1, "script")],
        idD=5,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfNaviFlag",
        [Parameter(2, "flagPacked"), Parameter(1, "script")],
        idD=6,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfBattleWon",
        [Parameter(1, "script")],
        idD=7,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfChipInPack",
        [Parameter(2, "chip", enum=Constants.LON.chip_ids), Parameter(1, "script")],
        idD=8,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfChipInPackOrFolder",
        [Parameter(2, "chip", enum=Constants.LON.chip_ids), Parameter(1, "script")],
        idD=9,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfChipInLibrary",
        [Parameter(2, "chip", enum=Constants.LON.chip_ids), Parameter(1, "script")],
        idD=10,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar1AtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=11,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar1Equals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=12,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar2AtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=13,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar2Equals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=14,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar3AtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=15,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar3Equals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=16,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar4AtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=17,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfScenarioVar4Equals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=18,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestVarAtLeast",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=19,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestVarEquals",
        [Parameter(2, "value"), Parameter(1, "script")],
        idD=20,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfHaveUnlocker",
        [Parameter(1, "script")],
        idD=21,
    ),
    Command(
        CommandType.cmd,
        28,
        "cmdJumpIfQuestComplete",
        [Parameter(1, "script")],
        idD=22,
    ),
    Command(
        CommandType.cmd,
        29,
        "cmdChangeRealWorld",
        [Parameter(1, "map", enum=Constants.LON.map_real_name)],
        idC=0,
    ),
    Command(
        CommandType.cmd,
        29,
        "cmdChangeRealWorldAndContinue",
        [Parameter(1, "map", enum=Constants.LON.map_real_name)],
        idC=1,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarInc",
        [Parameter(1, "var")],
        idC=0,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarDec",
        [Parameter(1, "var")],
        idC=1,
    ),
    Command(
        CommandType.cmd,
        30,
        "cmdScenarioVarSet",
        [Parameter(1, "var"), Parameter(3, "value")],
        idC=2,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarInc",
        idB=0,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarDec",
        idB=1,
    ),
    Command(
        CommandType.cmd,
        31,
        "cmdQuestVarSet",
        [Parameter(2, "value")],
        idB=2,
    ),
    Command(
        CommandType.cmd,
        32,
        "cmdSetGauntletBattle",
        [Parameter(1, "gauntlet"), Parameter(3, "num"), Parameter(2, "battle")],
    ),
    Command(
        CommandType.cmd,
        34,
        "cmdGetTransArm",
        [Parameter(1, "arm")],
    ),
    Command(CommandType.end, 0, "endToField", idB=0),
    Command(CommandType.end, 0, "endToTalk1", idB=1),
    Command(CommandType.end, 0, "endToTalk2", idB=2),
    Command(CommandType.end, 0, "endChapter", idB=3),
    Command(CommandType.end, 1, "endToShop", [Parameter(1, "shop")]),
    Command(CommandType.end, 2, "endToChipTrader", [Parameter(1, "trader")]),
    Command(CommandType.end, 3, "endToTraderResult", [Parameter(1, "trader")]),
    Command(CommandType.end, 4, "endToUnlocker"),
]


def parse_text_boxes(txt_lines: list[str]) -> list[TextArchive]:
    # Parse text boxes
    tas: list[TextArchive] = []
    ta: TextArchive | None = None
    script: Script | None = None
    msg: str | None = None
    for l in range(len(txt_lines)):
        t = txt_lines[l]
        # Start of text archive
        match = re.match(r"###TextArchive\s*:\s*(.+)\s*", t)
        if match is not None:
            if msg is not None and script is not None:
                script.append(msg)
            script = None
            msg = None
            ta = TextArchive(match[1])
            tas.append(ta)
            continue
        # Start of script
        match = re.match(r"###Script\s*:\s*(.+)\s*", t)
        if match is not None:
            if msg is not None and script is not None:
                script.append(msg)
            assert ta is not None
            script_num = int(match[1])
            while len(ta.scripts) <= script_num:
                ta.scripts.append(None)
            assert ta.scripts[script_num] is None
            script = Script()
            ta.scripts[script_num] = script
            msg = None
            continue
        # End of text box
        match = re.match(r"###(-+|\++)\s*", t)
        if match is not None:
            assert script is not None
            script.elems.append("" if msg is None else msg)
            msg = None
            continue
        # Comment
        match = re.match(r"##.+", t)
        if match is not None:
            continue
        # Line of text
        assert script is not None
        t = t.replace(r"\<", r"<").replace(r"\>", r">")
        if msg is None:
            msg = t
        else:
            msg += "\n" + t
    if msg is not None and script is not None:
        script.append(msg)
    return tas


def parse_text_archives(tpl_lines: list[str]) -> list[TextArchive]:
    # Parse TPL
    tas: list[TextArchive] = []
    ta: TextArchive | None = None
    script: Script | None = None
    cmd: Command | None = None
    commands: list[Command] | None = None
    param: Parameter | None = None
    in_str: bool = False
    in_str_first_line: bool = False
    str_indent: str = ""
    l = -1 - 1
    try:
        for l in range(len(tpl_lines)):
            t = tpl_lines[l]
            if in_str:
                # End of string
                assert t.startswith(str_indent)
                t = t[len(str_indent) :]
                match = re.match(r'^"""\s*$', t)
                if match:
                    in_str = False
                    continue
                else:
                    if not in_str_first_line:
                        t = "\n" + t
                    in_str_first_line = False
                    if cmd is not None and cmd.is_msg:
                        cmd.msg += t
                    else:
                        script.elems[-1] += t
                    continue
            if re.match(r"^\s*$", t):
                continue
            # Text archive ID
            match = re.match(r"^\s*@archive\s+(\S+)\s*$", t)
            if match:
                assert script is None
                ta = TextArchive(match[1])
                tas.append(ta)
                continue
            # Text archive size
            match = re.match(r"^\s*@size\s+(\S+)\s*$", t)
            if match:
                ta.scripts = [None for i in range(int(match[1]))]
                continue
            # Start of script
            match = re.match(r"^\s*script\s+(\d+)\s+([^\s{]+)\s*{\s*$", t)
            if match:
                assert ta is not None
                assert script is None
                assert int(match[1]) >= 1
                script = Script(match[2].lower())
                match script.game:
                    case "exepon":
                        commands = COMMANDS_PON
                    case "exelon":
                        commands = COMMANDS_LON
                    case _:
                        print(f"unknown game {script.game}")
                        sys.exit(1)
                ta.scripts[int(match[1])] = script
                continue
            # End of script
            match = re.match(r"^\s*}\s*$", t)
            if match:
                assert script is not None
                cmd = None
                in_str = False
                script = None
                continue
            if script is not None:
                # Start/end of string
                match = re.match(r'^(\s*)"""\s*$', t)
                if match:
                    in_str = True
                    in_str_first_line = True
                    str_indent = match[1]
                    if cmd is not None and cmd.is_msg:
                        assert cmd.msg is None
                        cmd.msg = ""
                    else:
                        script.elems.append("")
                    continue
                # Inline string
                match = re.match(r'^\s*"(.+)"\s*$', t)
                if match:
                    line = match[1].replace("\\n", "\n").replace('\\"', '"')
                    if cmd is not None and cmd.is_msg:
                        assert cmd.msg is None
                        cmd.msg = line
                    else:
                        script.elems.append(line)
                    continue
                # Start of command
                match = re.match(r"^\s*(\S+)\s*$", t)
                if match:
                    try:
                        cmd = next(
                            c for c in commands if c.name.lower() == match[1].lower()
                        )
                    except StopIteration:
                        print(f"unknown command {match[1]}")
                        sys.exit(1)
                    # Clone command
                    cmd = cmd.copy()
                    script.elems.append(cmd)
                    continue
                # Parameter
                match = re.match(r"^\s*([^\s=]+)\s*=\s*(\S+)\s*$", t)
                if match:
                    assert cmd is not None
                    try:
                        param = next(
                            p for p in cmd.params if p.name.lower() == match[1].lower()
                        )
                    except StopIteration:
                        print(f"unknown parameter {match[1]} for command {cmd.name}")
                        sys.exit(1)
                    param.set_value(match[2])
                    continue
            print(f"cannot parse: {t}")
            sys.exit(1)
    except:
        traceback.print_last()
        print(f"Error on line {l}")
    return tas
