@archive scenario_8
@size 168

script 25 exepon {
	efcFadeOutBlack
		start = 0
	cmdSetPlayerPos
		x = 2
		y = 12
		direction = 1
	efcWait
		frames = 10
	efcFadeInBlack
		start = 10
	efcWait
		frames = 5
	efcFlashFullWhite
	efcWait
		frames = 5
	efcFillHalfWhite
	cmdSetSprite0
		sprite = 17
		x = 2
		y = 10
	efcWait
		frames = 3
	efcClear
	msg
		face = MegaMan
	"""
	次はシャドーマンか…。
	熱斗くん、お願い！
	"""
	msg
		face = Lan
	"""
	ああ！
	バトルオペレーション、
	セット！
	"""
	msg
		face = MegaMan
	"イン！"
	cmdStartBattle
		battle = 294
		navi = 0
		canLose = 0
	efcShake
	efcWait
		frames = 5
	efcFlashFullWhite
	efcWait
		frames = 5
	efcExplode
		x = 2
		y = 10
	cmdSetSprite0
		sprite = 31
		x = 0
		y = 0
	efcExplode
		x = 2
		y = 10
	efcWait
		frames = 10
	msg
		face = Lan
	"""
	よし、ロックマン、
	先に進もうぜ！
	"""
	msg
		face = MegaMan
	"うわっ！"
	efcFlashFullWhite
	efcWait
		frames = 5
	efcFillHalfWhite
	cmdSetSprite0
		sprite = 12
		x = 2
		y = 10
	efcWait
		frames = 3
	efcClear
	msg
		face = MegaMan
	"ブ、ブルース！"
	msg
		face = Lan
	"""
	そうか…キャッシュデータなら
	当然ブルースだって生成する
	ことができるんだ…。
	"""
	msg
		face = MegaMan
	"""
	手強い相手だけど…
	戦うしかないね！
	"""
	msg
		face = Lan
	"""
	もちろんだ！いくぞ！
	バトルオペレーション、
	セット！
	"""
	msg
		face = MegaMan
	"イン！"
	cmdStartBattle
		battle = 295
		navi = 0
		canLose = 0
	efcShake
	efcWait
		frames = 5
	efcFlashFullWhite
	efcWait
		frames = 5
	efcExplode
		x = 2
		y = 10
	cmdSetSprite0
		sprite = 31
		x = 0
		y = 0
	efcExplode
		x = 2
		y = 10
	efcWait
		frames = 10
	msg
		face = MegaMan
	"…熱斗くん。"
	msg
		face = MegaMan
	"""
	もしもロールちゃんのキャッシュ
	データが現れたら、ボク、
	自信ないかも…。
	"""
	msg
		face = Lan
	"""
	…ああ、オレも自信ないな…。
	って、冗談は置いといて、
	今度こそ早く先へ行こうぜ！
	"""
	msg
		face = MegaMan
	"""
	あはは。
	了解！
	"""
	cmdNetFlagSet
		net = CacheServerComp3
		id = NPCFlag0
		value = 0
	endToField
}

