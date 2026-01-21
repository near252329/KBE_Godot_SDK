class_name Account extends AccountBase

var stringAccount:String
var stringPasswd:String
var startRelogin:bool
var ui_state:int


func __init__()-> void:

	# 注册事件
	#Event.registerIn("reqCreateAvatar(this, "reqCreateAvatar")
	#Event.registerIn("reqRemoveAvatar(this, "reqRemoveAvatar")
	#Event.registerIn("selectAvatarGame(this, "selectAvatarGame")

	# 触发登陆成功事件
	RegisterSignal()
	self.onLoginSuccessfully(KBEngine.app.entity_uuid, self.id, self)

func onDestroy()-> void:
	KBEEvent.Event.deregister(self)

func err(_s:String)-> void:
	printerr(_s)

func info(_s:String)-> void:
	print(_s)

func RegisterSignal()-> void:
	# common
	KBEEvent.Event.onKicked.connect(onKicked)
	KBEEvent.Event.onDisconnected.connect(onDisconnected)
	KBEEvent.Event.onConnectionState.connect(onConnectionState)
	# login
	KBEEvent.Event.onCreateAccountResult.connect(onCreateAccountResult)
	KBEEvent.Event.onLoginFailed.connect(onLoginFailed)
	KBEEvent.Event.onVersionNotMatch.connect(onVersionNotMatch)
	KBEEvent.Event.onScriptVersionNotMatch.connect(onScriptVersionNotMatch)
	KBEEvent.Event.onLoginBaseappFailed.connect(onLoginBaseappFailed)
	KBEEvent.Event.onReloginBaseappFailed.connect(onReloginBaseappFailed)
	KBEEvent.Event.onReloginBaseappSuccessfully.connect(onReloginBaseappSuccessfully)
	KBEEvent.Event.onLoginBaseapp.connect(onLoginBaseapp)
	#KBEEvent.Event.Loginapp_importClientMessages(Loginapp_importClientMessages)
	#KBEEvent.Event.Baseapp_importClientMessages(Baseapp_importClientMessages)
	#KBEEvent.Event.Baseapp_importClientEntityDef(Baseapp_importClientEntityDef)


func onCreateAccountResult(_retcode:int, _datas:PackedByteArray)-> void:
	if _retcode != 0:
		err("createAccount is error(注册账号错误)! err=" + KBEngine.app.serverErr(_retcode))
		return
	if KBETools.validEmail(self.stringAccount):
		info("createAccount is successfully, Please activate your Email!(注册账号成功，请激活Email!)")
	else:
		info("createAccount is successfully!(注册账号成功!)")

func onLoginFailed(_failedcode:int, _serverdatas:PackedByteArray)-> void:
	err("login is failed(登陆失败), err=" + KBEngine.app.serverErr(_failedcode))

func onVersionNotMatch(_verInfo:String, _serVerInfo:String)-> void:

	err("onVersionNotMatch  _verInfo:" + _verInfo + "  _serVerInfo:" + _serVerInfo)

func onScriptVersionNotMatch(_verInfo:String, _serVerInfo:String)-> void:
	err("onScriptVersionNotMatch  _verInfo:" + _verInfo + "  _serVerInfo:" + _serVerInfo)

func onLoginBaseappFailed(_failedcode:int)-> void:
	err("loginBaseapp is failed(登陆网关失败), err=" + KBEngine.app.serverErr(_failedcode))

func onLoginBaseapp()-> void:
	info("connect to loginBaseapp, please wait...(连接到网关， 请稍后...)")

func onReloginBaseappFailed(_failedcode:int)-> void:
	err("relogin is failed(重连网关失败), err=" + KBEngine.app.serverErr(_failedcode))
	startRelogin = false

func onReloginBaseappSuccessfully()-> void:
	info("relogin is successfully!(重连成功!)")
	startRelogin = false

func onLoginSuccessfully(_rndUUID:int, _eid:int, _accountEntity:Entity)-> void:
	info("login is successfully!(登陆成功!)")
	ui_state = 1
	# TODO ：登录成功开始建角色

func onKicked(_failedcode:int)-> void:
	err("kick, disconnect!, reason=" + KBEngine.app.serverErr(_failedcode))
	#SceneManager.LoadScene("login")
	ui_state = 0

func Loginapp_importClientMessages()-> void:
	info("Loginapp_importClientMessages ...")

func Baseapp_importClientMessages()-> void:
	info("Baseapp_importClientMessages ...")

func Baseapp_importClientEntityDef()-> void:
	info("importClientEntityDef ...")

func onDisconnected()-> void:
	err("disconnect! will try to reconnect...(你已掉线，尝试重连中!)")
	startRelogin = true
	await KbeMain.create_timer(1.0).timeout
	onReloginBaseappTimer()

func onConnectionState(_success:bool)-> void:
	if not _success:
		info("connect(" + KBEngine.app.getInitArgs().ip + ":" + str(KBEngine.app.getInitArgs().port) + ") is error! (连接错误)")
		err("connect(" + KBEngine.app.getInitArgs().ip + ":" + str(KBEngine.app.getInitArgs().port) + ") is error! (连接错误)")
	else:
		info("connect successfully, please wait...(连接成功，请等候...)")

func onReloginBaseappTimer()-> void:
	if ui_state == 0:
		err("disconnect! (你已掉线!)")
		return
	KBEngine.app.reloginBaseapp()
	if startRelogin:
		await KbeMain.create_timer(3.0).timeout
		onReloginBaseappTimer()

func Login(_usr:String, _pwd:String)-> void:
	self.stringAccount = _usr
	self.stringPasswd = _pwd
	info("connect to server...(Login...)")
	KBEEvent.Event.login.emit(self.stringAccount, self.stringPasswd, KBETools.stringToUTF8Bytes("kbengine_unity3d_demo"))

func CreateAccount(_usr:String, _pwd:String)-> void:
	self.stringAccount = _usr
	self.stringPasswd = _pwd
	info("connect to server...(CreateAccount...)")
	KBEEvent.Event.createAccount.emit(self.stringAccount, self.stringPasswd, KBETools.stringToUTF8Bytes("kbengine_unity3d_demo"))
