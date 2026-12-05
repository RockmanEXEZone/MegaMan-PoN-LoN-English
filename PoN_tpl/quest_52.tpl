@archive quest_52
@size 5

script 2 exepon {
	cmdSetSprite0
		sprite = 13
		x = 20
		y = 0
	efcExplode
		x = 20
		y = 0
	efcExplode
		x = 20
		y = 0
	msg
		face = none
	"""
	ちっ…！
	オレの負けか…。
	"""
	msg
		face = none
	"""
	まぁいい。
	そのうち、この新生ファイアマン
	でちゃんと戦いを挑みに行くぜ。
	"""
	msg
		face = none
	"""
	その時はこうはいかないからな。
	覚悟しておけよ。
	"""
	msg
		face = Lan
	"オレだって負けないぜ！"
	msg
		face = none
	"""
	はっ、口の減らないガキだぜ。
	ああ、そうだ。
	これはさっき言ってた礼だ。
	"""
	msg
		face = none
	"""
	HPメモリ
	をゲットした！
	"""
	cmdGiveHPMem
	msg
		face = none
	"""
	じゃあな。
	通信を切るぜ。
	"""
	efcFadeOutBlack
		start = 0
	cmdSetSprite0
		sprite = 31
		x = 0
		y = 0
	cmdNetFlagSet
		net = BattleMachineComp3
		id = NPCFlag3
		value = 0
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	efcWait
		frames = 10
	msg
		face = Lan
	"""
	まさかヒノケンに、依頼掲示板で
	呼び出されるとは思わなかった
	よなぁ。
	"""
	msg
		face = MegaMan
	"""
	ボクもビックリしたよ。
	依頼はこれで完了でいいのかな？
	"""
	msg
		face = Lan
	"""
	いいんじゃないか？
	バトルにも勝ったしな。
	それじゃ、行こうぜ。
	"""
	cmdClearQuest
	endToField
}
script 4 exepon {
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 20
		y = 2
		direction = 1
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	efcFlashFullWhite
	efcWait
		frames = 8
	efcFillFullWhite
	cmdNetFlagSet
		net = BattleMachineComp3
		id = NPCFlag3
		value = 0
	cmdSetSprite0
		sprite = 13
		x = 20
		y = 0
	efcWait
		frames = 10
	efcClear
	msg
		face = none
	"""
	なんだ、ファイアマンと
	バトルするのか？
	"""
	cmdJumpIfYes
		script = 3
	msg
		face = MegaMan
	"""
	熱斗くん、ネットバトルする？
	
	　はい　　　　　　いいえ　　　
	"""
	msg
		face = none
	"""
	ま、いつでも相手してやるよ。
	かかってきな。
	"""
	efcFlashFullWhite
	efcWait
		frames = 8
	efcFillFullWhite
	cmdNetFlagSet
		net = BattleMachineComp3
		id = NPCFlag3
		value = 2
	cmdSetSprite0
		sprite = 31
		x = 0
		y = 0
	efcWait
		frames = 10
	efcClear
	endToField
}
