@archive quest_44
@size 6

script 4 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = ShadyGuy
		face3 = none
	msg
		face = ShadyGuy
	"""
	正解！
	ぐぅ…まさかこのオレが全問正解
	されるなんて…。
	"""
	msg
		face = ShadyGuy
	"""
	なかなかやるな、お前。
	へっ、これは景品だ。
	受け取りやがれ。
	"""
	efcAudioPlay
		id = 22
	msg
		face = none
	"""
	「バグのカケラ 10個」
	をゲットした！
	"""
	cmdGiveBugFrags
		amount = 10
	efcAudioPlay
		id = 22
	msg
		face = none
	"""
	「予備フォルダ」
	をゲットした！
	"""
	cmdGiveFolder
	msg
		face = ShadyGuy
	"""
	でも、戦いはこれで終わりじゃ
	ないぜ。クイズあるところに
	クイズ一族あり、だからな。
	"""
	msg
		face = ShadyGuy
	"""
	必ずやまた、新しい挑戦状を
	目にすることになるはずだ…。
	"""
	msg
		face = ShadyGuy
	"""
	それまでに、もっとクイズの腕を
	鍛えておくことだな！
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
		face = Lan
	"""
	クイズキング…キングの割に
	あんまり威厳がなかったな。
	"""
	msg
		face = MegaMan
	"""
	そうだね。
	きっと、クイーンの尻に
	敷かれるタイプだよ。
	"""
	msg
		face = MegaMan
	"""
	次に出てくる相手は
	どんななんだろうね。
	予測不可能だよ。
	"""
	msg
		face = Lan
	"""
	クイズ一族…
	相変わらずクイズ以上に
	謎が多いからな…。
	"""
	msg
		face = MegaMan
	"""
	ま、挑戦状が来ればわかるよね。
	それじゃ、行こうか。
	"""
	cmdTalkFlagSet
		map = SinkIsland
		npc = 2
		flag = 0
	cmdClearQuest
	endToField
}