class_name LoginTest extends Node

func _ready() -> void:
	Login()
	
func _exit_tree() -> void:
	Logout()

func Login(_usr:String="username", _pwd:String="123456")-> void:
	print("connect to server...(Login...)")
	KBEEvent.Event.login.emit(_usr, _pwd, KBETools.stringToUTF8Bytes("data"))

func Logout()-> void:
	KBEEvent.Event.logout.emit()
