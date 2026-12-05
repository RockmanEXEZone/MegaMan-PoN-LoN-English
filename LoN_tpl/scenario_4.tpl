@archive scenario_4
@size 182

script 127 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	cmdJumpIfYes
		script = 178
		options = 0
	msg
		face = SciLabWoman
	"""
	トマホークアームの説明を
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
script 178 exelon {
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
		script = 179
		options = 3
	msg
		face = SciLabWoman
	"""
	  Thunder      Aqua
	  Tomahawk
	"""
	endToTalk1
}
script 179 exelon {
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
script 180 exelon {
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
script 181 exelon {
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