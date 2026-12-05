@archive quest_63
@size 13

script 2 exelon {
	cmdJumpIfQuestVarEquals
		value = 1
		script = 3
	cmdJumpIfQuestVarEquals
		value = 2
		script = 4
	cmdJumpIfQuestVarEquals
		value = 3
		script = 5
	cmdJumpIfQuestVarEquals
		value = 4
		script = 6
	msg
		face = none
	"""
	ええい黙れい！
	今すぐ、秋原エリア3に
	向かうのだ！
	"""
	msg
		face = none
	"""
	悪の組織の手先が、いよいよ
	作戦を実行しようとしておる！
	"""
	msg
		face = none
	"""
	さぁ、行け！
	この電脳世界を、また一歩
	平和に近づけるために！
	"""
	endToField
}