@archive quest_26
@size 7

script 4 exepon {
	cmdJumpIfYes
		script = 5
	msg
		face = MegaMan
	"""
	えーと、どっちのボタンを押す？
	
	　赤のボタン　　　青のボタン　
	"""
	msg
		face = none
	"カチリ"
	msg
		face = MegaMan
	"""
	うわっ、熱斗くん、
	ウイルスが飛び出してきたよ！
	"""
	msg
		face = Lan
	"""
	なにっ！
	仕方ない、デリートするぞ！
	"""
	cmdStartBattle
		battle = 89
		navi = 0
		canLose = 0
	msg
		face = Lan
	"""
	もしかしてボタンを間違った
	のかな…。
	もう一度試してみるか。
	"""
	endToField
}
