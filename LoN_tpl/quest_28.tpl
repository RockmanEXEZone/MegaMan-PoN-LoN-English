@archive quest_28
@size 7

script 5 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = YoungWoman
		face3 = none
	msg
		face = YoungWoman
	"""
	正解！
	まぁ…まさかこの私が全問正解
	されるなんて…。
	"""
	msg
		face = YoungWoman
	"""
	なかなかやるわね、キミ。
	フフ、これが景品よ。
	受け取ってくれるかしら？
	"""
	efcAudioPlay
		id = 22
	msg
		face = none
	"""
	「予備フォルダ」
	をゲットした！
	"""
	cmdGiveFolder
	efcAudioPlay
		id = 22
	msg
		face = none
	"""
	バトルチップ
	「カウントボム1　H」
	をゲットした！
	"""
	cmdGiveChip
		chip = TimeBom1_H
	msg
		face = YoungWoman
	"""
	でも、戦いはこれで終わりじゃ
	ないわよ。クイズあるところに
	クイズ一族あり、だからね。
	"""
	msg
		face = YoungWoman
	"""
	きっとまた、新しい挑戦状を
	目にすることになるわ。
	"""
	msg
		face = YoungWoman
	"""
	それまでに、もっとクイズの腕を
	鍛えておいてね。
	"""
	efcFadeOutBlack
		start = 0
	cmdSetTalkFaces
		face1 = Lan
		face2 = none
		face3 = none
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	msg
		face = MegaMan
	"""
	クイズクイーン…
	クイズマスターのお姉さんかな？
	"""
	msg
		face = Lan
	"""
	クイズくんのお姉さんかも
	知れないぞ。
	"""
	msg
		face = MegaMan
	"""
	いや、そもそも血縁関係が
	あるのかどうかも怪しいね。
	"""
	msg
		face = Lan
	"""
	クイズ一族…
	相変わらずクイズ以上に
	謎が多いぜ…。
	"""
	cmdTalkFlagSet
		map = DenShrinePrecinct
		npc = 2
		flag = 0
	cmdClearQuest
	endToField
}