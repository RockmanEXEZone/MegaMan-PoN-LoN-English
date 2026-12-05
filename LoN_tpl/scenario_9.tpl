@archive scenario_9
@size 192

script 28 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	科学省内は今回の事件で
	ドタバタしていてアームの説明
	どころじゃない感じで…。
	"""
	cmdJumpIfYes
		script = 185
		options = 0
	msg
		face = SciLabWoman
	"""
	それでもフレイムアームの説明を
	お聞きになりますか？
	　はい　　　　　　いいえ　　
	"""
	msg
		face = SciLabWoman
	"""
	そうですか。
	いつでも声をかけてくださいね。
	外にいますから、こうして。
	"""
	endToTalk1
}
script 165 exelon {
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 11
		y = 4
		direction = 1
	cmdNetFlagSet
		net = AncientUnderArea2
		id = ItemFlag1
		value = 1
	efcAudioStop
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	msg
		face = TrojanHorse
	"グルルルルルルルル…！！"
	msg
		face = MegaMan
	"トロイの木馬…！"
	msg
		face = TrojanHorse
	"グオオオオオオオオオン！！！"
	msg
		face = MegaMan
	"来るよ、熱斗くん！"
	msg
		face = Lan
	"ああ、いくぜ！"
	msg
		face = Lan
	"バトルオペレーション、セット！"
	msg
		face = MegaMan
	"イン！"
	cmdStartBattle
		battle = 342
		navi = 10
		canLose = 0
	efcAudioStop
	efcShake
	efcWait
		frames = 15
	efcFlashFullWhite
	efcWait
		frames = 10
	efcExplode
		x = 11
		y = 1
	efcExplode
		x = 11
		y = 2
	efcExplode
		x = 11
		y = 1
	msg
		face = TrojanHorse
	"グオオオオオオアアアアア！！！"
	efcShake
	efcWait
		frames = 20
	efcFlashFullWhite
	efcWait
		frames = 15
	efcFillFullWhite
	cmdNetFlagSet
		net = AncientUnderArea2
		id = ItemFlag1
		value = 0
	efcWait
		frames = 15
	efcClear
	msg
		face = Lan
	"""
	何度甦っても、
	オレとロックマンがいる限り
	世界は滅ぼさせはしないぜ！
	"""
	msg
		face = MegaMan
	"""
	うん！
	絶対にね！
	"""
	msg
		face = MegaMan
	"""
	それから…これは…
	バトルチップみたいだ。
	"""
	efcAudioPlay
		id = 22
	msg
		face = none
	"""
	バトルチップ
	「オリジナルトロイ　O」
	をゲットした！
	"""
	cmdGiveChip
		chip = OrigTrjn_O
	msg
		face = Lan
	"よし、それじゃ行こうか！"
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 11
		y = 6
		direction = 3
	cmdNetFlagSet
		net = AncientUnderArea2
		id = ItemFlag0
		value = 3
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	efcAudioPlay
		id = 4
	endToField
}
script 181 exelon {
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 11
		y = 4
		direction = 1
	cmdNetFlagSet
		net = AncientUnderArea2
		id = ItemFlag1
		value = 1
	efcAudioStop
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	msg
		face = TrojanHorse
	"グルルルルルルルル…！！"
	msg
		face = MegaMan
	"トロイの木馬…！"
	msg
		face = TrojanHorse
	"グオオオオオオオオオン！！！"
	msg
		face = MegaMan
	"来るよ、熱斗くん！"
	msg
		face = Lan
	"ああ、いくぜ！"
	msg
		face = Lan
	"バトルオペレーション、セット！"
	msg
		face = MegaMan
	"イン！"
	cmdStartBattle
		battle = 343
		navi = 10
		canLose = 0
	efcAudioStop
	efcShake
	efcWait
		frames = 15
	efcFlashFullWhite
	efcWait
		frames = 10
	efcExplode
		x = 11
		y = 1
	efcExplode
		x = 11
		y = 2
	efcExplode
		x = 11
		y = 1
	msg
		face = TrojanHorse
	"グオオオオオオアアアアア！！！"
	efcShake
	efcWait
		frames = 20
	efcFlashFullWhite
	efcWait
		frames = 15
	efcFillFullWhite
	cmdNetFlagSet
		net = AncientUnderArea2
		id = ItemFlag1
		value = 0
	efcWait
		frames = 15
	efcClear
	msg
		face = Lan
	"""
	何度甦っても、
	オレとロックマンがいる限り
	世界は滅ぼさせはしないぜ！
	"""
	msg
		face = MegaMan
	"""
	うん！
	絶対にね！
	"""
	msg
		face = Lan
	"よし、それじゃ行こうか！"
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 11
		y = 6
		direction = 3
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	endToField
}
script 185 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	Which TransArm would
	you like me to explain?
	"""
	cmdJumpIfYes
		script = 186
		options = 6
	msg
		face = SciLabWoman
	"""
	  Thunder      Aqua
	  Tomahawk     Search
	  Proto        Flame
	"""
	endToTalk1
}
script 186 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	ThunderArm
	explanation
	"""
	endToTalk1
}
script 187 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	AquaArm
	explanation
	"""
	endToTalk1
}
script 188 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	TomahawkArm
	explanation
	"""
	endToTalk1
}
script 189 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	SearchArm
	explanation
	"""
	endToTalk1
}
script 190 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	ProtoArm
	explanation
	"""
	endToTalk1
}
script 191 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	msg
		face = SciLabWoman
	"""
	FlameArm
	explanation
	"""
	endToTalk1
}