class_name Messages

class Message:
	var handleMessageFunc:Callable
	var id:int
	var name:String
	var msglen:int = -1
	# var argtypes:PackedByteArray  # 没有什么用
	# var argsType  # 没有什么用

	func _init(_handle:Callable, _msgid:int, _msgname:String, _length:int)-> void:
		self.handleMessageFunc = _handle
		self.id = _msgid
		self.name = _msgname
		self.msglen = _length
		# self.argsType = _argstype
		# self.argtypes = _msgargtypes
		# Dbg.DEBUG_MSG("Message::Message() : (%s / %s / %s)!" % [_msgname, _msgid, _length])

	func handleMessage(_msgstream:MemoryStream)-> void:
		self.handleMessageFunc.call(_msgstream)

static var loginappMessages:Dictionary[int, Message] = {}
static var baseappMessages:Dictionary[int, Message] = {}
static var clientMessages:Dictionary[int, Message] = {}
static var messages:Dictionary[String, Message] = {}

static func clear()-> void:
	loginappMessages = {}
	baseappMessages = {}
	clientMessages = {}
	messages = {}
	init()

static func Message_Client_onReloginBaseappFailed(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onReloginBaseappFailed(arg1)

static func Message_Client_onEntityLeaveWorldOptimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onEntityLeaveWorldOptimized(_msgstream)

static func Message_Client_onRemoteMethodCallOptimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onRemoteMethodCallOptimized(_msgstream)

static func Message_Client_onUpdatePropertysOptimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdatePropertysOptimized(_msgstream)

static func Message_Client_onSetEntityPosAndDir(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onSetEntityPosAndDir(_msgstream)

static func Message_Client_onUpdateBasePos(_msgstream:MemoryStream)-> void:
	var arg1:float = _msgstream.readFloat()
	var arg2:float = _msgstream.readFloat()
	var arg3:float = _msgstream.readFloat()
	KBEngine.app.Client_onUpdateBasePos(arg1, arg2, arg3)

static func Message_Client_onUpdateBaseDir(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateBaseDir(_msgstream)

static func Message_Client_onUpdateBasePosXZ(_msgstream:MemoryStream)-> void:
	var arg1:float = _msgstream.readFloat()
	var arg2:float = _msgstream.readFloat()
	KBEngine.app.Client_onUpdateBasePosXZ(arg1, arg2)

static func Message_Client_onUpdateData(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData(_msgstream)

static func Message_Client_onUpdateData_ypr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_ypr(_msgstream)

static func Message_Client_onUpdateData_yp(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_yp(_msgstream)

static func Message_Client_onUpdateData_yr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_yr(_msgstream)

static func Message_Client_onUpdateData_pr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_pr(_msgstream)

static func Message_Client_onUpdateData_y(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_y(_msgstream)

static func Message_Client_onUpdateData_p(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_p(_msgstream)

static func Message_Client_onUpdateData_r(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_r(_msgstream)

static func Message_Client_onUpdateData_xz(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz(_msgstream)

static func Message_Client_onUpdateData_xz_ypr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_ypr(_msgstream)

static func Message_Client_onUpdateData_xz_yp(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_yp(_msgstream)

static func Message_Client_onUpdateData_xz_yr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_yr(_msgstream)

static func Message_Client_onUpdateData_xz_pr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_pr(_msgstream)

static func Message_Client_onUpdateData_xz_y(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_y(_msgstream)

static func Message_Client_onUpdateData_xz_p(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_p(_msgstream)

static func Message_Client_onUpdateData_xz_r(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_r(_msgstream)

static func Message_Client_onUpdateData_xyz(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz(_msgstream)

static func Message_Client_onUpdateData_xyz_ypr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_ypr(_msgstream)

static func Message_Client_onUpdateData_xyz_yp(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_yp(_msgstream)

static func Message_Client_onUpdateData_xyz_yr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_yr(_msgstream)

static func Message_Client_onUpdateData_xyz_pr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_pr(_msgstream)

static func Message_Client_onUpdateData_xyz_y(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_y(_msgstream)

static func Message_Client_onUpdateData_xyz_p(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_p(_msgstream)

static func Message_Client_onUpdateData_xyz_r(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_r(_msgstream)

static func Message_Client_onUpdateData_ypr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_ypr_optimized(_msgstream)

static func Message_Client_onUpdateData_yp_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_yp_optimized(_msgstream)

static func Message_Client_onUpdateData_yr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_yr_optimized(_msgstream)

static func Message_Client_onUpdateData_pr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_pr_optimized(_msgstream)

static func Message_Client_onUpdateData_y_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_y_optimized(_msgstream)

static func Message_Client_onUpdateData_p_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_p_optimized(_msgstream)

static func Message_Client_onUpdateData_r_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_r_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_ypr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_ypr_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_yp_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_yp_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_yr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_yr_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_pr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_pr_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_y_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_y_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_p_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_p_optimized(_msgstream)

static func Message_Client_onUpdateData_xz_r_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xz_r_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_ypr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_ypr_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_yp_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_yp_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_yr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_yr_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_pr_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_pr_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_y_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_y_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_p_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_p_optimized(_msgstream)

static func Message_Client_onUpdateData_xyz_r_optimized(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdateData_xyz_r_optimized(_msgstream)

static func Message_Client_onImportServerErrorsDescr(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onImportServerErrorsDescr(_msgstream)

static func Message_Client_onImportClientSDK(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onImportClientSDK(_msgstream)

static func Message_Client_initSpaceData(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_initSpaceData(_msgstream)

static func Message_Client_setSpaceData(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint32()
	var arg2:String = _msgstream.readString()
	var arg3:String = _msgstream.readString()
	KBEngine.app.Client_setSpaceData(arg1, arg2, arg3)

static func Message_Client_delSpaceData(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint32()
	var arg2:String = _msgstream.readString()
	KBEngine.app.Client_delSpaceData(arg1, arg2)

static func Message_Client_onReqAccountResetPasswordCB(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onReqAccountResetPasswordCB(arg1)

static func Message_Client_onReqAccountBindEmailCB(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onReqAccountBindEmailCB(arg1)

static func Message_Client_onReqAccountNewPasswordCB(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onReqAccountNewPasswordCB(arg1)

static func Message_Client_onReloginBaseappSuccessfully(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onReloginBaseappSuccessfully(_msgstream)

static func Message_Client_onAppActiveTickCB(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onAppActiveTickCB()

static func Message_Client_onCreateAccountResult(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onCreateAccountResult(_msgstream)

static func Message_Client_onLoginSuccessfully(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onLoginSuccessfully(_msgstream)

static func Message_Client_onLoginFailed(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onLoginFailed(_msgstream)

static func Message_Client_onCreatedProxies(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint64()
	var arg2:int = _msgstream.readInt32()
	var arg3:String = _msgstream.readString()
	KBEngine.app.Client_onCreatedProxies(arg1, arg2, arg3)

static func Message_Client_onLoginBaseappFailed(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onLoginBaseappFailed(arg1)

static func Message_Client_onRemoteMethodCall(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onRemoteMethodCall(_msgstream)

static func Message_Client_onEntityEnterWorld(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onEntityEnterWorld(_msgstream)

static func Message_Client_onEntityLeaveWorld(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt32()
	KBEngine.app.Client_onEntityLeaveWorld(arg1)

static func Message_Client_onEntityEnterSpace(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onEntityEnterSpace(_msgstream)

static func Message_Client_onEntityLeaveSpace(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt32()
	KBEngine.app.Client_onEntityLeaveSpace(arg1)

static func Message_Client_onUpdatePropertys(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onUpdatePropertys(_msgstream)

static func Message_Client_onEntityDestroyed(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt32()
	KBEngine.app.Client_onEntityDestroyed(arg1)
	
static func Message_Client_onStreamDataStarted(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt16()
	var arg2:int = _msgstream.readUint32()
	var arg3:String = _msgstream.readString()
	KBEngine.app.Client_onStreamDataStarted(arg1, arg2, arg3)

static func Message_Client_onStreamDataRecv(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onStreamDataRecv(_msgstream)

static func Message_Client_onStreamDataCompleted(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt16()
	KBEngine.app.Client_onStreamDataCompleted(arg1)

static func Message_Client_onKicked(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readUint16()
	KBEngine.app.Client_onKicked(arg1)

static func Message_Client_onImportClientMessages(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onImportClientMessages(_msgstream)

static func Message_Client_onImportClientEntityDef(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onImportClientEntityDef(_msgstream)

static func Message_Client_onHelloCB(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onHelloCB(_msgstream)

static func Message_Client_onScriptVersionNotMatch(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onScriptVersionNotMatch(_msgstream)

static func Message_Client_onVersionNotMatch(_msgstream:MemoryStream)-> void:
	KBEngine.app.Client_onVersionNotMatch(_msgstream)

static func Message_Client_onControlEntity(_msgstream:MemoryStream)-> void:
	var arg1:int = _msgstream.readInt32()
	var arg2:int = _msgstream.readInt8()
	KBEngine.app.Client_onControlEntity(arg1, arg2)

static func Message_Loginapp_reqCreateAccount(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_login(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_hello(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_importClientMessages(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_reqCreateMailAccount(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_importClientSDK(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_importServerErrorsDescr(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_onClientActiveTick(_msgstream:MemoryStream)-> void:
	pass


static func Message_Loginapp_reqAccountResetPassword(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_logoutBaseapp(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_onUpdateDataFromClient(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_onUpdateDataFromClientForControlledEntity(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_reqAccountBindEmail(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_reqAccountNewPassword(_msgstream:MemoryStream)-> void:
	pass


static func Message_Entity_forwardEntityMessageToCellappFromClient(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_hello(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_loginBaseapp(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_reloginBaseapp(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_onRemoteCallCellMethodFromClient(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_onClientActiveTick(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_importClientMessages(_msgstream:MemoryStream)-> void:
	pass


static func Message_Baseapp_importClientEntityDef(_msgstream:MemoryStream)-> void:
	pass


static func Message_Entity_onRemoteMethodCall(_msgstream:MemoryStream)-> void:
	pass



static func init()-> bool:
	Messages.messages["Client_onReloginBaseappFailed"] = Message.new(Message_Client_onReloginBaseappFailed, 8, "Client_onReloginBaseappFailed", 2)
	Messages.clientMessages[8] = Messages.messages["Client_onReloginBaseappFailed"]

	Messages.messages["Client_onEntityLeaveWorldOptimized"] = Message.new(Message_Client_onEntityLeaveWorldOptimized, 9, "Client_onEntityLeaveWorldOptimized", -1)
	Messages.clientMessages[9] = Messages.messages["Client_onEntityLeaveWorldOptimized"]

	Messages.messages["Client_onRemoteMethodCallOptimized"] = Message.new(Message_Client_onRemoteMethodCallOptimized, 10, "Client_onRemoteMethodCallOptimized", -1)
	Messages.clientMessages[10] = Messages.messages["Client_onRemoteMethodCallOptimized"]

	Messages.messages["Client_onUpdatePropertysOptimized"] = Message.new(Message_Client_onUpdatePropertysOptimized, 11, "Client_onUpdatePropertysOptimized", -1)
	Messages.clientMessages[11] = Messages.messages["Client_onUpdatePropertysOptimized"]

	Messages.messages["Client_onSetEntityPosAndDir"] = Message.new(Message_Client_onSetEntityPosAndDir, 12, "Client_onSetEntityPosAndDir", -1)
	Messages.clientMessages[12] = Messages.messages["Client_onSetEntityPosAndDir"]

	Messages.messages["Client_onUpdateBasePos"] = Message.new(Message_Client_onUpdateBasePos, 13, "Client_onUpdateBasePos", 12)
	Messages.clientMessages[13] = Messages.messages["Client_onUpdateBasePos"]

	Messages.messages["Client_onUpdateBaseDir"] = Message.new(Message_Client_onUpdateBaseDir, 14, "Client_onUpdateBaseDir", -1)
	Messages.clientMessages[14] = Messages.messages["Client_onUpdateBaseDir"]

	Messages.messages["Client_onUpdateBasePosXZ"] = Message.new(Message_Client_onUpdateBasePosXZ, 15, "Client_onUpdateBasePosXZ", 8)
	Messages.clientMessages[15] = Messages.messages["Client_onUpdateBasePosXZ"]

	Messages.messages["Client_onUpdateData"] = Message.new(Message_Client_onUpdateData, 16, "Client_onUpdateData", -1)
	Messages.clientMessages[16] = Messages.messages["Client_onUpdateData"]

	Messages.messages["Client_onUpdateData_ypr"] = Message.new(Message_Client_onUpdateData_ypr, 17, "Client_onUpdateData_ypr", -1)
	Messages.clientMessages[17] = Messages.messages["Client_onUpdateData_ypr"]

	Messages.messages["Client_onUpdateData_yp"] = Message.new(Message_Client_onUpdateData_yp, 18, "Client_onUpdateData_yp", -1)
	Messages.clientMessages[18] = Messages.messages["Client_onUpdateData_yp"]

	Messages.messages["Client_onUpdateData_yr"] = Message.new(Message_Client_onUpdateData_yr, 19, "Client_onUpdateData_yr", -1)
	Messages.clientMessages[19] = Messages.messages["Client_onUpdateData_yr"]

	Messages.messages["Client_onUpdateData_pr"] = Message.new(Message_Client_onUpdateData_pr, 20, "Client_onUpdateData_pr", -1)
	Messages.clientMessages[20] = Messages.messages["Client_onUpdateData_pr"]

	Messages.messages["Client_onUpdateData_y"] = Message.new(Message_Client_onUpdateData_y, 21, "Client_onUpdateData_y", -1)
	Messages.clientMessages[21] = Messages.messages["Client_onUpdateData_y"]

	Messages.messages["Client_onUpdateData_p"] = Message.new(Message_Client_onUpdateData_p, 22, "Client_onUpdateData_p", -1)
	Messages.clientMessages[22] = Messages.messages["Client_onUpdateData_p"]

	Messages.messages["Client_onUpdateData_r"] = Message.new(Message_Client_onUpdateData_r, 23, "Client_onUpdateData_r", -1)
	Messages.clientMessages[23] = Messages.messages["Client_onUpdateData_r"]

	Messages.messages["Client_onUpdateData_xz"] = Message.new(Message_Client_onUpdateData_xz, 24, "Client_onUpdateData_xz", -1)
	Messages.clientMessages[24] = Messages.messages["Client_onUpdateData_xz"]

	Messages.messages["Client_onUpdateData_xz_ypr"] = Message.new(Message_Client_onUpdateData_xz_ypr, 25, "Client_onUpdateData_xz_ypr", -1)
	Messages.clientMessages[25] = Messages.messages["Client_onUpdateData_xz_ypr"]

	Messages.messages["Client_onUpdateData_xz_yp"] = Message.new(Message_Client_onUpdateData_xz_yp, 26, "Client_onUpdateData_xz_yp", -1)
	Messages.clientMessages[26] = Messages.messages["Client_onUpdateData_xz_yp"]

	Messages.messages["Client_onUpdateData_xz_yr"] = Message.new(Message_Client_onUpdateData_xz_yr, 27, "Client_onUpdateData_xz_yr", -1)
	Messages.clientMessages[27] = Messages.messages["Client_onUpdateData_xz_yr"]

	Messages.messages["Client_onUpdateData_xz_pr"] = Message.new(Message_Client_onUpdateData_xz_pr, 28, "Client_onUpdateData_xz_pr", -1)
	Messages.clientMessages[28] = Messages.messages["Client_onUpdateData_xz_pr"]

	Messages.messages["Client_onUpdateData_xz_y"] = Message.new(Message_Client_onUpdateData_xz_y, 29, "Client_onUpdateData_xz_y", -1)
	Messages.clientMessages[29] = Messages.messages["Client_onUpdateData_xz_y"]

	Messages.messages["Client_onUpdateData_xz_p"] = Message.new(Message_Client_onUpdateData_xz_p, 30, "Client_onUpdateData_xz_p", -1)
	Messages.clientMessages[30] = Messages.messages["Client_onUpdateData_xz_p"]

	Messages.messages["Client_onUpdateData_xz_r"] = Message.new(Message_Client_onUpdateData_xz_r, 31, "Client_onUpdateData_xz_r", -1)
	Messages.clientMessages[31] = Messages.messages["Client_onUpdateData_xz_r"]

	Messages.messages["Client_onUpdateData_xyz"] = Message.new(Message_Client_onUpdateData_xyz, 32, "Client_onUpdateData_xyz", -1)
	Messages.clientMessages[32] = Messages.messages["Client_onUpdateData_xyz"]

	Messages.messages["Client_onUpdateData_xyz_ypr"] = Message.new(Message_Client_onUpdateData_xyz_ypr, 33, "Client_onUpdateData_xyz_ypr", -1)
	Messages.clientMessages[33] = Messages.messages["Client_onUpdateData_xyz_ypr"]

	Messages.messages["Client_onUpdateData_xyz_yp"] = Message.new(Message_Client_onUpdateData_xyz_yp, 34, "Client_onUpdateData_xyz_yp", -1)
	Messages.clientMessages[34] = Messages.messages["Client_onUpdateData_xyz_yp"]

	Messages.messages["Client_onUpdateData_xyz_yr"] = Message.new(Message_Client_onUpdateData_xyz_yr, 35, "Client_onUpdateData_xyz_yr", -1)
	Messages.clientMessages[35] = Messages.messages["Client_onUpdateData_xyz_yr"]

	Messages.messages["Client_onUpdateData_xyz_pr"] = Message.new(Message_Client_onUpdateData_xyz_pr, 36, "Client_onUpdateData_xyz_pr", -1)
	Messages.clientMessages[36] = Messages.messages["Client_onUpdateData_xyz_pr"]

	Messages.messages["Client_onUpdateData_xyz_y"] = Message.new(Message_Client_onUpdateData_xyz_y, 37, "Client_onUpdateData_xyz_y", -1)
	Messages.clientMessages[37] = Messages.messages["Client_onUpdateData_xyz_y"]

	Messages.messages["Client_onUpdateData_xyz_p"] = Message.new(Message_Client_onUpdateData_xyz_p, 38, "Client_onUpdateData_xyz_p", -1)
	Messages.clientMessages[38] = Messages.messages["Client_onUpdateData_xyz_p"]

	Messages.messages["Client_onUpdateData_xyz_r"] = Message.new(Message_Client_onUpdateData_xyz_r, 39, "Client_onUpdateData_xyz_r", -1)
	Messages.clientMessages[39] = Messages.messages["Client_onUpdateData_xyz_r"]

	Messages.messages["Client_onUpdateData_ypr_optimized"] = Message.new(Message_Client_onUpdateData_ypr_optimized, 40, "Client_onUpdateData_ypr_optimized", -1)
	Messages.clientMessages[40] = Messages.messages["Client_onUpdateData_ypr_optimized"]

	Messages.messages["Client_onUpdateData_yp_optimized"] = Message.new(Message_Client_onUpdateData_yp_optimized, 41, "Client_onUpdateData_yp_optimized", -1)
	Messages.clientMessages[41] = Messages.messages["Client_onUpdateData_yp_optimized"]

	Messages.messages["Client_onUpdateData_yr_optimized"] = Message.new(Message_Client_onUpdateData_yr_optimized, 42, "Client_onUpdateData_yr_optimized", -1)
	Messages.clientMessages[42] = Messages.messages["Client_onUpdateData_yr_optimized"]

	Messages.messages["Client_onUpdateData_pr_optimized"] = Message.new(Message_Client_onUpdateData_pr_optimized, 43, "Client_onUpdateData_pr_optimized", -1)
	Messages.clientMessages[43] = Messages.messages["Client_onUpdateData_pr_optimized"]

	Messages.messages["Client_onUpdateData_y_optimized"] = Message.new(Message_Client_onUpdateData_y_optimized, 44, "Client_onUpdateData_y_optimized", -1)
	Messages.clientMessages[44] = Messages.messages["Client_onUpdateData_y_optimized"]

	Messages.messages["Client_onUpdateData_p_optimized"] = Message.new(Message_Client_onUpdateData_p_optimized, 45, "Client_onUpdateData_p_optimized", -1)
	Messages.clientMessages[45] = Messages.messages["Client_onUpdateData_p_optimized"]

	Messages.messages["Client_onUpdateData_r_optimized"] = Message.new(Message_Client_onUpdateData_r_optimized, 46, "Client_onUpdateData_r_optimized", -1)
	Messages.clientMessages[46] = Messages.messages["Client_onUpdateData_r_optimized"]

	Messages.messages["Client_onUpdateData_xz_optimized"] = Message.new(Message_Client_onUpdateData_xz_optimized, 47, "Client_onUpdateData_xz_optimized", -1)
	Messages.clientMessages[47] = Messages.messages["Client_onUpdateData_xz_optimized"]

	Messages.messages["Client_onUpdateData_xz_ypr_optimized"] = Message.new(Message_Client_onUpdateData_xz_ypr_optimized, 48, "Client_onUpdateData_xz_ypr_optimized", -1)
	Messages.clientMessages[48] = Messages.messages["Client_onUpdateData_xz_ypr_optimized"]

	Messages.messages["Client_onUpdateData_xz_yp_optimized"] = Message.new(Message_Client_onUpdateData_xz_yp_optimized, 49, "Client_onUpdateData_xz_yp_optimized", -1)
	Messages.clientMessages[49] = Messages.messages["Client_onUpdateData_xz_yp_optimized"]

	Messages.messages["Client_onUpdateData_xz_yr_optimized"] = Message.new(Message_Client_onUpdateData_xz_yr_optimized, 50, "Client_onUpdateData_xz_yr_optimized", -1)
	Messages.clientMessages[50] = Messages.messages["Client_onUpdateData_xz_yr_optimized"]

	Messages.messages["Client_onUpdateData_xz_pr_optimized"] = Message.new(Message_Client_onUpdateData_xz_pr_optimized, 51, "Client_onUpdateData_xz_pr_optimized", -1)
	Messages.clientMessages[51] = Messages.messages["Client_onUpdateData_xz_pr_optimized"]

	Messages.messages["Client_onUpdateData_xz_y_optimized"] = Message.new(Message_Client_onUpdateData_xz_y_optimized, 52, "Client_onUpdateData_xz_y_optimized", -1)
	Messages.clientMessages[52] = Messages.messages["Client_onUpdateData_xz_y_optimized"]

	Messages.messages["Client_onUpdateData_xz_p_optimized"] = Message.new(Message_Client_onUpdateData_xz_p_optimized, 53, "Client_onUpdateData_xz_p_optimized", -1)
	Messages.clientMessages[53] = Messages.messages["Client_onUpdateData_xz_p_optimized"]

	Messages.messages["Client_onUpdateData_xz_r_optimized"] = Message.new(Message_Client_onUpdateData_xz_r_optimized, 54, "Client_onUpdateData_xz_r_optimized", -1)
	Messages.clientMessages[54] = Messages.messages["Client_onUpdateData_xz_r_optimized"]

	Messages.messages["Client_onUpdateData_xyz_optimized"] = Message.new(Message_Client_onUpdateData_xyz_optimized, 55, "Client_onUpdateData_xyz_optimized", -1)
	Messages.clientMessages[55] = Messages.messages["Client_onUpdateData_xyz_optimized"]

	Messages.messages["Client_onUpdateData_xyz_ypr_optimized"] = Message.new(Message_Client_onUpdateData_xyz_ypr_optimized, 56, "Client_onUpdateData_xyz_ypr_optimized", -1)
	Messages.clientMessages[56] = Messages.messages["Client_onUpdateData_xyz_ypr_optimized"]

	Messages.messages["Client_onUpdateData_xyz_yp_optimized"] = Message.new(Message_Client_onUpdateData_xyz_yp_optimized, 57, "Client_onUpdateData_xyz_yp_optimized", -1)
	Messages.clientMessages[57] = Messages.messages["Client_onUpdateData_xyz_yp_optimized"]

	Messages.messages["Client_onUpdateData_xyz_yr_optimized"] = Message.new(Message_Client_onUpdateData_xyz_yr_optimized, 58, "Client_onUpdateData_xyz_yr_optimized", -1)
	Messages.clientMessages[58] = Messages.messages["Client_onUpdateData_xyz_yr_optimized"]

	Messages.messages["Client_onUpdateData_xyz_pr_optimized"] = Message.new(Message_Client_onUpdateData_xyz_pr_optimized, 59, "Client_onUpdateData_xyz_pr_optimized", -1)
	Messages.clientMessages[59] = Messages.messages["Client_onUpdateData_xyz_pr_optimized"]

	Messages.messages["Client_onUpdateData_xyz_y_optimized"] = Message.new(Message_Client_onUpdateData_xyz_y_optimized, 60, "Client_onUpdateData_xyz_y_optimized", -1)
	Messages.clientMessages[60] = Messages.messages["Client_onUpdateData_xyz_y_optimized"]

	Messages.messages["Client_onUpdateData_xyz_p_optimized"] = Message.new(Message_Client_onUpdateData_xyz_p_optimized, 61, "Client_onUpdateData_xyz_p_optimized", -1)
	Messages.clientMessages[61] = Messages.messages["Client_onUpdateData_xyz_p_optimized"]

	Messages.messages["Client_onUpdateData_xyz_r_optimized"] = Message.new(Message_Client_onUpdateData_xyz_r_optimized, 62, "Client_onUpdateData_xyz_r_optimized", -1)
	Messages.clientMessages[62] = Messages.messages["Client_onUpdateData_xyz_r_optimized"]

	Messages.messages["Client_onImportServerErrorsDescr"] = Message.new(Message_Client_onImportServerErrorsDescr, 63, "Client_onImportServerErrorsDescr", -1)
	Messages.clientMessages[63] = Messages.messages["Client_onImportServerErrorsDescr"]

	Messages.messages["Client_onImportClientSDK"] = Message.new(Message_Client_onImportClientSDK, 64, "Client_onImportClientSDK", -1)
	Messages.clientMessages[64] = Messages.messages["Client_onImportClientSDK"]

	Messages.messages["Client_initSpaceData"] = Message.new(Message_Client_initSpaceData, 65, "Client_initSpaceData", -1)
	Messages.clientMessages[65] = Messages.messages["Client_initSpaceData"]

	Messages.messages["Client_setSpaceData"] = Message.new(Message_Client_setSpaceData, 66, "Client_setSpaceData", -1)
	Messages.clientMessages[66] = Messages.messages["Client_setSpaceData"]

	Messages.messages["Client_delSpaceData"] = Message.new(Message_Client_delSpaceData, 67, "Client_delSpaceData", -1)
	Messages.clientMessages[67] = Messages.messages["Client_delSpaceData"]

	Messages.messages["Client_onReqAccountResetPasswordCB"] = Message.new(Message_Client_onReqAccountResetPasswordCB, 68, "Client_onReqAccountResetPasswordCB", 2)
	Messages.clientMessages[68] = Messages.messages["Client_onReqAccountResetPasswordCB"]

	Messages.messages["Client_onReqAccountBindEmailCB"] = Message.new(Message_Client_onReqAccountBindEmailCB, 69, "Client_onReqAccountBindEmailCB", 2)
	Messages.clientMessages[69] = Messages.messages["Client_onReqAccountBindEmailCB"]

	Messages.messages["Client_onReqAccountNewPasswordCB"] = Message.new(Message_Client_onReqAccountNewPasswordCB, 70, "Client_onReqAccountNewPasswordCB", 2)
	Messages.clientMessages[70] = Messages.messages["Client_onReqAccountNewPasswordCB"]

	Messages.messages["Client_onReloginBaseappSuccessfully"] = Message.new(Message_Client_onReloginBaseappSuccessfully, 71, "Client_onReloginBaseappSuccessfully", -1)
	Messages.clientMessages[71] = Messages.messages["Client_onReloginBaseappSuccessfully"]

	Messages.messages["Client_onAppActiveTickCB"] = Message.new(Message_Client_onAppActiveTickCB, 72, "Client_onAppActiveTickCB", 0)
	Messages.clientMessages[72] = Messages.messages["Client_onAppActiveTickCB"]

	Messages.messages["Client_onCreateAccountResult"] = Message.new(Message_Client_onCreateAccountResult, 501, "Client_onCreateAccountResult", -1)
	Messages.clientMessages[501] = Messages.messages["Client_onCreateAccountResult"]

	Messages.messages["Client_onLoginSuccessfully"] = Message.new(Message_Client_onLoginSuccessfully, 502, "Client_onLoginSuccessfully", -1)
	Messages.clientMessages[502] = Messages.messages["Client_onLoginSuccessfully"]

	Messages.messages["Client_onLoginFailed"] = Message.new(Message_Client_onLoginFailed, 503, "Client_onLoginFailed", -1)
	Messages.clientMessages[503] = Messages.messages["Client_onLoginFailed"]

	Messages.messages["Client_onCreatedProxies"] = Message.new(Message_Client_onCreatedProxies, 504, "Client_onCreatedProxies", -1)
	Messages.clientMessages[504] = Messages.messages["Client_onCreatedProxies"]

	Messages.messages["Client_onLoginBaseappFailed"] = Message.new(Message_Client_onLoginBaseappFailed, 505, "Client_onLoginBaseappFailed", 2)
	Messages.clientMessages[505] = Messages.messages["Client_onLoginBaseappFailed"]

	Messages.messages["Client_onRemoteMethodCall"] = Message.new(Message_Client_onRemoteMethodCall, 506, "Client_onRemoteMethodCall", -1)
	Messages.clientMessages[506] = Messages.messages["Client_onRemoteMethodCall"]

	Messages.messages["Client_onEntityEnterWorld"] = Message.new(Message_Client_onEntityEnterWorld, 507, "Client_onEntityEnterWorld", -1)
	Messages.clientMessages[507] = Messages.messages["Client_onEntityEnterWorld"]

	Messages.messages["Client_onEntityLeaveWorld"] = Message.new(Message_Client_onEntityLeaveWorld, 508, "Client_onEntityLeaveWorld", 4)
	Messages.clientMessages[508] = Messages.messages["Client_onEntityLeaveWorld"]

	Messages.messages["Client_onEntityEnterSpace"] = Message.new(Message_Client_onEntityEnterSpace, 509, "Client_onEntityEnterSpace", -1)
	Messages.clientMessages[509] = Messages.messages["Client_onEntityEnterSpace"]

	Messages.messages["Client_onEntityLeaveSpace"] = Message.new(Message_Client_onEntityLeaveSpace, 510, "Client_onEntityLeaveSpace", 4)
	Messages.clientMessages[510] = Messages.messages["Client_onEntityLeaveSpace"]

	Messages.messages["Client_onUpdatePropertys"] = Message.new(Message_Client_onUpdatePropertys, 511, "Client_onUpdatePropertys", -1)
	Messages.clientMessages[511] = Messages.messages["Client_onUpdatePropertys"]

	Messages.messages["Client_onEntityDestroyed"] = Message.new(Message_Client_onEntityDestroyed, 512, "Client_onEntityDestroyed", 4)
	Messages.clientMessages[512] = Messages.messages["Client_onEntityDestroyed"]

	Messages.messages["Client_onStreamDataStarted"] = Message.new(Message_Client_onStreamDataStarted, 514, "Client_onStreamDataStarted", -1)
	Messages.clientMessages[514] = Messages.messages["Client_onStreamDataStarted"]

	Messages.messages["Client_onStreamDataRecv"] = Message.new(Message_Client_onStreamDataRecv, 515, "Client_onStreamDataRecv", -1)
	Messages.clientMessages[515] = Messages.messages["Client_onStreamDataRecv"]

	Messages.messages["Client_onStreamDataCompleted"] = Message.new(Message_Client_onStreamDataCompleted, 516, "Client_onStreamDataCompleted", 2)
	Messages.clientMessages[516] = Messages.messages["Client_onStreamDataCompleted"]

	Messages.messages["Client_onKicked"] = Message.new(Message_Client_onKicked, 517, "Client_onKicked", 2)
	Messages.clientMessages[517] = Messages.messages["Client_onKicked"]

	Messages.messages["Client_onImportClientMessages"] = Message.new(Message_Client_onImportClientMessages, 518, "Client_onImportClientMessages", -1)
	Messages.clientMessages[518] = Messages.messages["Client_onImportClientMessages"]

	Messages.messages["Client_onImportClientEntityDef"] = Message.new(Message_Client_onImportClientEntityDef, 519, "Client_onImportClientEntityDef", -1)
	Messages.clientMessages[519] = Messages.messages["Client_onImportClientEntityDef"]

	Messages.messages["Client_onHelloCB"] = Message.new(Message_Client_onHelloCB, 521, "Client_onHelloCB", -1)
	Messages.clientMessages[521] = Messages.messages["Client_onHelloCB"]

	Messages.messages["Client_onScriptVersionNotMatch"] = Message.new(Message_Client_onScriptVersionNotMatch, 522, "Client_onScriptVersionNotMatch", -1)
	Messages.clientMessages[522] = Messages.messages["Client_onScriptVersionNotMatch"]

	Messages.messages["Client_onVersionNotMatch"] = Message.new(Message_Client_onVersionNotMatch, 523, "Client_onVersionNotMatch", -1)
	Messages.clientMessages[523] = Messages.messages["Client_onVersionNotMatch"]

	Messages.messages["Client_onControlEntity"] = Message.new(Message_Client_onControlEntity, 524, "Client_onControlEntity", 5)
	Messages.clientMessages[524] = Messages.messages["Client_onControlEntity"]

	Messages.messages["Loginapp_reqCreateAccount"] = Message.new(Message_Loginapp_reqCreateAccount, 2, "Loginapp_reqCreateAccount", -1)
	Messages.loginappMessages[2] = Messages.messages["Loginapp_reqCreateAccount"]

	Messages.messages["Loginapp_login"] = Message.new(Message_Loginapp_login, 3, "Loginapp_login", -1)
	Messages.loginappMessages[3] = Messages.messages["Loginapp_login"]

	Messages.messages["Loginapp_hello"] = Message.new(Message_Loginapp_hello, 4, "Loginapp_hello", -1)
	Messages.loginappMessages[4] = Messages.messages["Loginapp_hello"]

	Messages.messages["Loginapp_importClientMessages"] = Message.new(Message_Loginapp_importClientMessages, 5, "Loginapp_importClientMessages", 0)
	Messages.loginappMessages[5] = Messages.messages["Loginapp_importClientMessages"]

	Messages.messages["Loginapp_reqCreateMailAccount"] = Message.new(Message_Loginapp_reqCreateMailAccount, 6, "Loginapp_reqCreateMailAccount", -1)
	Messages.loginappMessages[6] = Messages.messages["Loginapp_reqCreateMailAccount"]

	Messages.messages["Loginapp_importClientSDK"] = Message.new(Message_Loginapp_importClientSDK, 7, "Loginapp_importClientSDK", -1)
	Messages.loginappMessages[7] = Messages.messages["Loginapp_importClientSDK"]

	Messages.messages["Loginapp_importServerErrorsDescr"] = Message.new(Message_Loginapp_importServerErrorsDescr, 8, "Loginapp_importServerErrorsDescr", 0)
	Messages.loginappMessages[8] = Messages.messages["Loginapp_importServerErrorsDescr"]

	Messages.messages["Loginapp_onClientActiveTick"] = Message.new(Message_Loginapp_onClientActiveTick, 11, "Loginapp_onClientActiveTick", 0)
	Messages.loginappMessages[11] = Messages.messages["Loginapp_onClientActiveTick"]

	Messages.messages["Loginapp_reqAccountResetPassword"] = Message.new(Message_Loginapp_reqAccountResetPassword, 12, "Loginapp_reqAccountResetPassword", -1)
	Messages.loginappMessages[12] = Messages.messages["Loginapp_reqAccountResetPassword"]

	Messages.messages["Baseapp_logoutBaseapp"] = Message.new(Message_Baseapp_logoutBaseapp, 24, "Baseapp_logoutBaseapp", 12)
	Messages.baseappMessages[24] = Messages.messages["Baseapp_logoutBaseapp"]

	Messages.messages["Baseapp_onUpdateDataFromClient"] = Message.new(Message_Baseapp_onUpdateDataFromClient, 27, "Baseapp_onUpdateDataFromClient", -1)
	Messages.baseappMessages[27] = Messages.messages["Baseapp_onUpdateDataFromClient"]

	Messages.messages["Baseapp_onUpdateDataFromClientForControlledEntity"] = Message.new(Message_Baseapp_onUpdateDataFromClientForControlledEntity, 28, "Baseapp_onUpdateDataFromClientForControlledEntity", -1)
	Messages.baseappMessages[28] = Messages.messages["Baseapp_onUpdateDataFromClientForControlledEntity"]

	Messages.messages["Baseapp_reqAccountBindEmail"] = Message.new(Message_Baseapp_reqAccountBindEmail, 51, "Baseapp_reqAccountBindEmail", -1)
	Messages.baseappMessages[51] = Messages.messages["Baseapp_reqAccountBindEmail"]

	Messages.messages["Baseapp_reqAccountNewPassword"] = Message.new(Message_Baseapp_reqAccountNewPassword, 54, "Baseapp_reqAccountNewPassword", -1)
	Messages.baseappMessages[54] = Messages.messages["Baseapp_reqAccountNewPassword"]

	Messages.messages["Entity_forwardEntityMessageToCellappFromClient"] = Message.new(Message_Entity_forwardEntityMessageToCellappFromClient, 58, "Entity_forwardEntityMessageToCellappFromClient", -1)
	Messages.baseappMessages[58] = Messages.messages["Entity_forwardEntityMessageToCellappFromClient"]

	Messages.messages["Baseapp_hello"] = Message.new(Message_Baseapp_hello, 200, "Baseapp_hello", -1)
	Messages.baseappMessages[200] = Messages.messages["Baseapp_hello"]

	Messages.messages["Baseapp_loginBaseapp"] = Message.new(Message_Baseapp_loginBaseapp, 202, "Baseapp_loginBaseapp", -1)
	Messages.baseappMessages[202] = Messages.messages["Baseapp_loginBaseapp"]

	Messages.messages["Baseapp_reloginBaseapp"] = Message.new(Message_Baseapp_reloginBaseapp, 204, "Baseapp_reloginBaseapp", -1)
	Messages.baseappMessages[204] = Messages.messages["Baseapp_reloginBaseapp"]

	Messages.messages["Baseapp_onRemoteCallCellMethodFromClient"] = Message.new(Message_Baseapp_onRemoteCallCellMethodFromClient, 205, "Baseapp_onRemoteCallCellMethodFromClient", -1)
	Messages.baseappMessages[205] = Messages.messages["Baseapp_onRemoteCallCellMethodFromClient"]

	Messages.messages["Baseapp_onClientActiveTick"] = Message.new(Message_Baseapp_onClientActiveTick, 206, "Baseapp_onClientActiveTick", 0)
	Messages.baseappMessages[206] = Messages.messages["Baseapp_onClientActiveTick"]

	Messages.messages["Baseapp_importClientMessages"] = Message.new(Message_Baseapp_importClientMessages, 207, "Baseapp_importClientMessages", 0)
	Messages.baseappMessages[207] = Messages.messages["Baseapp_importClientMessages"]

	Messages.messages["Baseapp_importClientEntityDef"] = Message.new(Message_Baseapp_importClientEntityDef, 208, "Baseapp_importClientEntityDef", 0)
	Messages.baseappMessages[208] = Messages.messages["Baseapp_importClientEntityDef"]

	Messages.messages["Entity_onRemoteMethodCall"] = Message.new(Message_Entity_onRemoteMethodCall, 302, "Entity_onRemoteMethodCall", -1)
	Messages.baseappMessages[302] = Messages.messages["Entity_onRemoteMethodCall"]

	return true
