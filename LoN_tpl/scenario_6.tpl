@archive scenario_6
@size 182

script 173 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	cmdJumpIfYes
		script = 176
		options = 0
	msg
		face = SciLabWoman
	"""
	ブルースアームの説明を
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
script 176 exelon {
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
		script = 177
		options = 5
	msg
		face = SciLabWoman
	"""
	  Thunder      Aqua
	  Tomahawk     Search
	  Proto
	"""
	endToTalk1
}
script 177 exelon {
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
script 178 exelon {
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
script 179 exelon {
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
script 180 exelon {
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
script 181 exelon {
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