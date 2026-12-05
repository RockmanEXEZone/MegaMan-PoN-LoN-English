@archive scenario_5
@size 201

script 130 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	cmdJumpIfYes
		script = 196
		options = 0
	msg
		face = SciLabWoman
	"""
	サーチアームの説明を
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
script 196 exelon {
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
		script = 197
		options = 4
	msg
		face = SciLabWoman
	"""
	  Thunder      Aqua
	  Tomahawk     Search
	"""
	endToTalk1
}
script 197 exelon {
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
script 198 exelon {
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
script 199 exelon {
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
script 200 exelon {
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