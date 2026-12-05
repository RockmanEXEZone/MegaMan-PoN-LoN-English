@archive scenario_3
@size 153

script 104 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	cmdJumpIfYes
		script = 150
		options = 0
	msg
		face = SciLabWoman
	"""
	アクアアームの説明を
	お聞きになりますか？
	　はい　　　　　　いいえ　　
	"""
	msg
		face = SciLabWoman
	"""
	そうですか。
	いつでも声をかけてくださいね。
	"""
	endToTalk1
}
script 150 exelon {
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
		script = 151
		options = 2
	msg
		face = SciLabWoman
	"""
	  Thunder      Aqua
	"""
	endToTalk1
}
script 151 exelon {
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
script 152 exelon {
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