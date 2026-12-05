@archive quest_54
@size 9

script 3 exepon {
	msg
		face = none
	"""
	ワタシハ、電脳世界ノ穴1ノ
	安定化プログラムデス。
	"""
	msg
		face = none
	"""
	ソレデハ、作業ヲ開始シマス。
	安定化プログラム、起動…！
	"""
	msg
		face = none
	"ガガガガガガガガ…………"
	msg
		face = MegaMan
	"""
	熱斗くん、ウイルスたちが
	集まってきたよ！
	"""
	cmdSetGauntletBattle
		gauntlet = 0
		num = 0
		battle = 165
	cmdSetGauntletBattle
		gauntlet = 0
		num = 1
		battle = 166
	cmdSetGauntletBattle
		gauntlet = 0
		num = 2
		battle = 168
	cmdSetGauntletBattle
		gauntlet = 0
		num = 3
		battle = 0
	cmdStartBattleGauntlet
		gauntlet = 0
		canLose = 0
	msg
		face = none
	"""
	…安定化作業、完了シマシタ。
	コレヨリ帰還シマス。
	"""
	efcFadeOutBlack
		start = 0
	cmdNetFlagSet
		net = CyberworldHoleComp1
		id = NPCFlag3
		value = 0
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	cmdQuestVarInc
	cmdJumpIfQuestVarEquals
		value = 4
		script = 7
	msg
		face = MegaMan
	"""
	よし、それじゃ次の安定化
	プログラムのところへ行こう！
	"""
	endToField
}
script 4 exepon {
	msg
		face = none
	"""
	ワタシハ、電脳世界ノ穴2ノ
	安定化プログラムデス。
	"""
	msg
		face = none
	"""
	ソレデハ、作業ヲ開始シマス。
	安定化プログラム、起動…！
	"""
	msg
		face = none
	"ガガガガガガガガ…………"
	msg
		face = MegaMan
	"""
	熱斗くん、ウイルスたちが
	集まってきたよ！
	"""
	cmdSetGauntletBattle
		gauntlet = 0
		num = 0
		battle = 181
	cmdSetGauntletBattle
		gauntlet = 0
		num = 1
		battle = 182
	cmdSetGauntletBattle
		gauntlet = 0
		num = 2
		battle = 183
	cmdSetGauntletBattle
		gauntlet = 0
		num = 3
		battle = 0
	cmdStartBattleGauntlet
		gauntlet = 0
		canLose = 0
	msg
		face = none
	"""
	…安定化作業、完了シマシタ。
	コレヨリ帰還シマス。
	"""
	efcFadeOutBlack
		start = 0
	cmdNetFlagSet
		net = CyberworldHoleComp2
		id = NPCFlag3
		value = 0
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	cmdQuestVarInc
	cmdJumpIfQuestVarEquals
		value = 4
		script = 7
	msg
		face = MegaMan
	"""
	よし、それじゃ次の安定化
	プログラムのところへ行こう！
	"""
	endToField
}
script 5 exepon {
	msg
		face = none
	"""
	ワタシハ、電脳世界ノ穴3ノ
	安定化プログラムデス。
	"""
	msg
		face = none
	"""
	ソレデハ、作業ヲ開始シマス。
	安定化プログラム、起動…！
	"""
	msg
		face = none
	"ガガガガガガガガ…………"
	msg
		face = MegaMan
	"""
	熱斗くん、ウイルスたちが
	集まってきたよ！
	"""
	cmdSetGauntletBattle
		gauntlet = 0
		num = 0
		battle = 194
	cmdSetGauntletBattle
		gauntlet = 0
		num = 1
		battle = 195
	cmdSetGauntletBattle
		gauntlet = 0
		num = 2
		battle = 196
	cmdSetGauntletBattle
		gauntlet = 0
		num = 3
		battle = 0
	cmdStartBattleGauntlet
		gauntlet = 0
		canLose = 0
	msg
		face = none
	"""
	…安定化作業、完了シマシタ。
	コレヨリ帰還シマス。
	"""
	efcFadeOutBlack
		start = 0
	cmdNetFlagSet
		net = CyberworldHoleComp3
		id = NPCFlag3
		value = 0
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	cmdQuestVarInc
	cmdJumpIfQuestVarEquals
		value = 4
		script = 7
	msg
		face = MegaMan
	"""
	よし、それじゃ次の安定化
	プログラムのところへ行こう！
	"""
	endToField
}
script 6 exepon {
	msg
		face = none
	"""
	ワタシハ、電脳世界ノ穴4ノ
	安定化プログラムデス。
	"""
	msg
		face = none
	"""
	ソレデハ、作業ヲ開始シマス。
	安定化プログラム、起動…！
	"""
	msg
		face = none
	"ガガガガガガガガ…………"
	msg
		face = MegaMan
	"""
	熱斗くん、ウイルスたちが
	集まってきたよ！
	"""
	cmdSetGauntletBattle
		gauntlet = 0
		num = 0
		battle = 205
	cmdSetGauntletBattle
		gauntlet = 0
		num = 1
		battle = 208
	cmdSetGauntletBattle
		gauntlet = 0
		num = 2
		battle = 209
	cmdSetGauntletBattle
		gauntlet = 0
		num = 3
		battle = 0
	cmdStartBattleGauntlet
		gauntlet = 0
		canLose = 0
	msg
		face = none
	"""
	…安定化作業、完了シマシタ。
	コレヨリ帰還シマス。
	"""
	efcFadeOutBlack
		start = 0
	cmdNetFlagSet
		net = CyberworldHoleComp4
		id = NPCFlag3
		value = 0
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	cmdQuestVarInc
	cmdJumpIfQuestVarEquals
		value = 4
		script = 7
	msg
		face = MegaMan
	"""
	よし、それじゃ次の安定化
	プログラムのところへ行こう！
	"""
	endToField
}
