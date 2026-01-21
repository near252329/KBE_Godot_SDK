class_name KBEEvent
## 事件模块: KBEngine插件层与Unity3D表现层通过事件来交互，特别是在多线程模式下较方便

static var m_event:KBEEvent
static var mutex: Mutex = Mutex.new()

static var Event:KBEEvent:
	get:
		if (not m_event) or (not is_instance_valid(m_event)):
			mutex.lock() # 线程锁
			m_event = KBEEvent.new()
			mutex.unlock()
		return m_event


## KBE-Plugin fire-out events(KBE => Godot):

# ------------------------------------账号相关------------------------------------

## Create account feedback results.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
## [color=aqua] param2(bytes): datas. // If you use third-party account system, the system may fill some of the third-party additional datas. [/color]
signal onCreateAccountResult(_retcode:int, _datas:PackedByteArray)

## Response from binding account Email request.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onBindAccountEmail(_retcode:int)

## Response from a new password request.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onNewPassword(_retcode:int)

## Response from a reset password request.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onResetPassword(_retcode:int)
## ------------------------------------连接相关------------------------------------

## Kicked of the current server.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onKicked(_retcode:int)

## Disconnected from the server.
signal onDisconnected()

## Status of connection server.
## [color=aqua] param1(bool): success or fail[/color]
signal onConnectionState(_bSuccess:bool)

# ------------------------------------logon相关------------------------------------

## Engine version mismatch.
## [color=aqua] param1(string): clientVersion[/color]
## [color=aqua] param2(string): serverVersion[/color]
signal onVersionNotMatch(_clientVersion:String, _serverVersion:String)

## script version mismatch.
## [color=aqua] param1(string): clientScriptVersion[/color]
## [color=aqua] param2(string): serverScriptVersion[/color]
signal onScriptVersionNotMatch(_clientScriptVersion:String, _serverScriptVersion:String)

## Login failed.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onLoginFailed(_retcode:int)

## Login to baseapp.
signal onLoginBaseapp()

## Login baseapp failed.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onLoginBaseappFailed(_retcode:int)

## Relogin to baseapp.
signal onReloginBaseapp()

## Relogin baseapp success.
signal onReloginBaseappSuccessfully()

## Relogin baseapp failed.
## [color=aqua] param1(uint16): retcode. // server_errors[/color]
signal onReloginBaseappFailed(_retcode:int)


# ------------------------------------实体cell相关事件------------------------------------

## Entity enter the client-world.
## [color=aqua] param1: Entity[/color]
signal onEnterWorld(_entity:Entity)

## Entity leave the client-world.
## [color=aqua] param1: Entity[/color]
signal onLeaveWorld(_entity:Entity)

## Player enter the new space.
## [color=aqua] param1: Entity[/color]
signal onEnterSpace(_entity:Entity)

## Player leave the space.
## [color=aqua] param1: Entity[/color]
signal onLeaveSpace(_entity:Entity)

## Sets the current position of the entity.
## [color=aqua] param1: Entity[/color]
signal set_position(_entity:Entity)

## Sets the current direction of the entity.
## [color=aqua] param1: Entity[/color]
signal set_direction(_entity:Entity)

## The entity position is updated, you can smooth the moving entity to new location.
## [color=aqua] param1: Entity[/color]
signal updatePosition(_entity:Entity)

## The current space is specified by the geometry mapping.
## Popular said is to load the specified Map Resources.
## [color=aqua] param1(string): resPath[/color]
signal addSpaceGeometryMapping(_resPath:String)

## Server spaceData set data.
## [color=aqua] param1(int32): spaceID[/color]
## [color=aqua] param2(string): key[/color]
## [color=aqua] param3(string): value[/color]
signal onSetSpaceData(_spaceID:int, _key:String, _value:String)

## Start downloading data.
## [color=aqua] param1(int32): rspaceID[/color]
## [color=aqua] param2(string): key[/color]
signal onDelSpaceData(_spaceID:int, _key:String)

## Triggered when the entity is controlled or out of control.
## [color=aqua] param1: Entity[/color]
## [color=aqua] param2(bool): isControlled[/color]
signal onControlled(_entity:Entity, _isControlled:bool)

## Lose controlled entity.
## [color=aqua] param1: Entity[/color]
signal onLoseControlledEntity(_entity:Entity)

# ------------------------------------数据下载相关------------------------------------

## Start downloading data.
## [color=aqua] param1(uint16): resouce id[/color]
## [color=aqua] param2(uint32): data size[/color]
## [color=aqua] param3(string): description[/color]
signal onStreamDataStarted(_resourceID:int, _dataSize:int, _description:String)

## Receive data.
## [color=aqua] param1(uint16): resouce id[/color]
## [color=aqua] param2(bytes): datas[/color]
signal onStreamDataRecv(_resourceID:int, _datas:PackedByteArray)


## The downloaded data is completed.
## [color=aqua] param1(uint16): resouce id[/color]
signal onStreamDataCompleted(_resourceID:int)


## KBE-Plugin fire-in events(Godot => KBE):

## Create new account.
## [color=aqua] param1(string): accountName[/color]
## [color=aqua] param2(string): password[/color]
## [color=aqua] param3(bytes): datas // Datas by user defined. Data will be recorded into the KBE account database, you can access the datas through the script layer. If you use third-party account system, datas will be submitted to the third-party system.[/color]
signal createAccount(_accountName:String, _password:String, _datas:PackedByteArray)

## Login to server.
## [color=aqua] param1(string): accountName[/color]
## [color=aqua] param2(string): password[/color]
## [color=aqua] param3(bytes): datas // Datas by user defined. Data will be recorded into the KBE account database, you can access the datas through the script layer. If you use third-party account system, datas will be submitted to the third-party system.[/color]
signal login(_accountName:String, _password:String, _datas:PackedByteArray)

## Logout to baseapp, called when exiting the client.
signal logout()

## Relogin to baseapp.
signal reloginBaseapp()

## Reset password.
## [color=aqua] param1(string): accountName[/color]
signal resetPassword(_accountName:String)

## Request to set up a new password for the account. Note: account must be online.
## [color=aqua] param1(string): old_password[/color]
## [color=aqua] param2(string): new_password[/color]
signal newPassword(_oldPassword:String, _newPassword:String)

## Request server binding account Email.
## [color=aqua] param1(string): emailAddress[/color]
signal bindAccountEmail(_emailAddress:String)

signal closeNetwork
signal onImportClientSDK


## 解除所有信号链接，开销较大，慎用
func clearFiredEvents()-> void:
	mutex.lock()
	for _conn:Dictionary in self.get_signal_list():
		var _signalName:StringName = _conn["name"]
		if self.has_connections(_signalName):
			for _signalInfo:Dictionary in self.get_signal_connection_list(_signalName):
				var cb:Callable = _signalInfo.get("callable")
				self.disconnect(_signalName, cb)
	mutex.unlock()

## 遍历所有注册的信号，解除与_obj相关的连接，开销较大，慎用
func deregister(_obj:Object)-> void:
	if not _obj:
		return
	mutex.lock()
	for _conn:Dictionary in self.get_signal_list():
		var _signalName:StringName = _conn["name"]
		if self.has_connections(_signalName):
			for _signalInfo:Dictionary in self.get_signal_connection_list(_signalName):
				var cb:Callable = _signalInfo.get("callable")
				if _obj == cb.get_object():
					self.disconnect(_signalName, cb)
	mutex.unlock()
