@archive scenario_7
@size 224

script 120 exelon {
	cmdSetTalkFaces
		face1 = Lan
		face2 = SciLabWoman
		face3 = none
	cmdJumpIfYes
		script = 218
	msg
		face = SciLabWoman
	"""
	Want me to explain a
	TransArm's abilities?
	  Yes          No
	"""
	msg
		face = SciLabWoman
	"""
	Okay then.
	Let me know if you
	change your mind.
	"""
	endToTalk1
}
script 218 exelon {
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
		script = 219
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
script 219 exelon {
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
script 220 exelon {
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
script 221 exelon {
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
script 222 exelon {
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
script 223 exelon {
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