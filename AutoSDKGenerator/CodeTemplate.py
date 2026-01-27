import xml.etree.ElementTree as ET


class CodeTemplate:
	m_Path = ""
	m_Code = ""

	def GetCode(self, *args):
		return self.m_Code


class EntityComponent(CodeTemplate):
	m_Path = "Components/EntityComponent.gd"
	m_Code = """class_name EntityComponent
## 实体组件模块基础类

var entityComponentPropertyID:int
var componentType:int
var ownerID:int
var owner:Entity
var name_:String

func onAttached(_ownerEntity:Entity)-> void:
	pass

func onDetached(_ownerEntity:Entity)-> void:
	pass

func onEnterworld()-> void:
	pass

func onLeaveworld()-> void:
	pass

func onGetBase()-> void:
	pass # 动态生成

func onGetCell()-> void:
	pass # 动态生成

func onLoseCell()-> void:
	pass # 动态生成

func getScriptModule()-> ScriptModule:
	return null # 动态生成

func onRemoteMethodCall(_methodUtype:int, _stream:MemoryStream)-> void:
	pass # 动态生成

func onUpdatePropertys(_propUtype:int, _stream:MemoryStream, _maxCount:int)-> void:
	pass # 动态生成

func callPropertysSetMethods()-> void:
	pass # 动态生成

func createFromStream(_stream:MemoryStream)-> void:
	self.componentType = _stream.readInt32()
	self.ownerID = _stream.readInt32()
	_stream.readUint16()  # UInt16 ComponentDescrsType
	var count:int = _stream.readUint16()
	if count > 0:
		onUpdatePropertys(0, _stream, count)
	"""


class Entity(CodeTemplate):
	m_Path = "Entities/Entity.gd"
	m_Code = """class_name Entity
## KBEngine逻辑层的实体基础类
## 所有扩展出的游戏实体都应该继承于该模块

#-----------------------*--------------------------------
var id:int
var className:String
var position:Vector3
var direction:Vector3
var velocity:float
var isOnGround:bool = true
var renderObj
var baseEntityCall:EntityCall
var cellEntityCall:EntityCall
var inWorld:bool = false
var inited:bool = false # __init__调用之后设置为true

# 对于玩家自身来说，它表示是否自己被其它玩家控制了；
# 对于其它entity来说，表示我本机是否控制了这个entity
var isControlled:bool = false
# 当前玩家最后一次同步到服务端的位置与朝向
# 这两个属性是给引擎KBEngine.cs用的，别的地方不要修改
var entityLastLocalPos:Vector3
var entityLastLocalDir:Vector3

func _init():
	pass

func destroy()-> void:
	detachComponents()
	onDestroy()

func onDestroy()-> void:
	pass

func isPlayer()-> bool:
	return self.id == KBEngine.app.entity_id

func onRemoteMethodCall(_stream:MemoryStream)-> void:
	pass # 动态生成

func onUpdatePropertys(_stream:MemoryStream)-> void:
	pass # 动态生成

func onGetBase()-> void:
	pass # 动态生成

func onGetCell()-> void:
	pass # 动态生成

func onLoseCell()-> void:
	pass # 动态生成

func onComponentsEnterworld()-> void:
	pass # 动态生成， 通知组件onEnterworld

func onComponentsLeaveworld()-> void:
	pass # 动态生成， 通知组件onLeaveworld

func getBaseEntityCall()-> EntityCall:
	return null # 动态生成

func getCellEntityCall()-> EntityCall:
	return null # 动态生成

## KBEngine的实体构造函数，与服务器脚本对应。
## 存在于这样的构造函数是因为KBE需要创建好实体并将属性等数据填充好才能告诉脚本层初始化
func __init__()-> void:
	pass

func callPropertysSetMethods()-> void:
	pass # 动态生成

func attachComponents()-> void:
	pass # 动态生成

func detachComponents()-> void:
	pass # 动态生成

func baseCall(_methodname:String, ..._arguments:Array)-> void:
	if KBEngine.app.currserver == "loginapp":
		Dbg.ERROR_MSG(self.className + "::baseCall(" + _methodname + "), currserver=!" + KBEngine.app.currserver)
		return
	var module:ScriptModule = EntityDef.moduledefs.get(self.className)
	if not module:
		Dbg.ERROR_MSG("entity::baseCall:  entity-module(" + self.className + ") error, can not find from EntityDef.moduledefs")
		return
	var method:Method = module.base_methods.get(_methodname)
	if not method:
		Dbg.ERROR_MSG(self.className + "::baseCall(" + _methodname + "), not found method!")
		return
	var methodID:int = method.methodUtype
	if _arguments.size() != method.args.size():
		Dbg.ERROR_MSG(self.className + "::baseCall(" + _methodname + "): args(" + str(_arguments.size()) + "!= " + str(method.args.size()) + ") size is error!")
		return

	self.baseEntityCall.newCall()
	self.baseEntityCall.bundle.writeUint16(0)
	self.baseEntityCall.bundle.writeUint16(methodID)

	for i:int in range(method.args.size()):
		if method.args[i].isSameType(_arguments[i]):
			method.args[i].addToStream(self.baseEntityCall.bundle, _arguments[i])
		else:
			Dbg.ERROR_MSG(self.className + "::baseCall(method=" + _methodname + "): args is error(arg" + str(i) + ": " + str(method.args[i]) + ")!")
			self.baseEntityCall.bundle = null
			return
	self.baseEntityCall.sendCall(null)

func cellCall(_methodname:String, ..._arguments:Array)-> void:
	if KBEngine.app.currserver == "loginapp":
		Dbg.ERROR_MSG(self.className + "::cellCall(" + _methodname + "), currserver=!" + KBEngine.app.currserver)
		return
	var module:ScriptModule = EntityDef.moduledefs.get(self.className)
	if not module:
		Dbg.ERROR_MSG("entity::cellCall:  entity-module(" + self.className + ") error, can not find from EntityDef.moduledefs!")
		return
	var method:Method = module.cell_methods.get(_methodname)
	if not method:
		Dbg.ERROR_MSG(self.className + "::cellCall(" + _methodname + "), not found method!")
		return
	var methodID:int = method.methodUtype
	if _arguments.size() != method.args.size():
		Dbg.ERROR_MSG(self.className + "::cellCall(" + _methodname + "): args(" + str(_arguments.size()) + "!= " + str(method.args.size()) + ") size is error!")
		return

	if self.cellEntityCall == null:
		Dbg.ERROR_MSG(self.className + "::cellCall(" + _methodname + "): no cell!")
		return
	self.cellEntityCall.newCall()
	self.cellEntityCall.bundle.writeUint16(0)
	self.cellEntityCall.bundle.writeUint16(methodID)

	for i:int in range(method.args.size()):
		if method.args[i].isSameType(_arguments[i]):
			method.args[i].addToStream(self.cellEntityCall.bundle, _arguments[i])
		else:
			Dbg.ERROR_MSG(self.className + "::cellCall(" + _methodname + "): args is error(arg" + str(i) + ": " + str(method.args[i]) + ")!")
			self.cellEntityCall.bundle = null
			return
	self.cellEntityCall.sendCall(null)

func enterWorld()-> void:
	Dbg.INFO_MSG(self.className + '::enterWorld: ' + str(self.id))
	self.inWorld = true
	self.onEnterWorld()
	self.onComponentsEnterworld()
	KBEEvent.Event.onEnterWorld.emit(self)

func onEnterWorld()-> void:
	pass

func leaveWorld()-> void:
	Dbg.INFO_MSG(self.className + '::leaveWorld: ' + str(self.id))
	self.inWorld = false
	self.onLeaveWorld()
	self.onComponentsLeaveworld()
	KBEEvent.Event.onLeaveWorld.emit(self)

func onLeaveWorld()-> void:
	pass

func enterSpace()-> void:
	Dbg.INFO_MSG(self.className + '::enterSpace: ' + str(self.id))
	self.inWorld = true
	self.onEnterSpace()
	KBEEvent.Event.onEnterSpace.emit(self)
	# 要立即刷新表现层对象的位置
	KBEEvent.Event.set_position.emit(self)
	KBEEvent.Event.set_direction.emit(self)

func onEnterSpace()-> void:
	pass

func leaveSpace()-> void:
	Dbg.INFO_MSG(self.className + '::leaveSpace: ' + str(self.id))
	self.inWorld = false
	self.onLeaveSpace()
	KBEEvent.Event.onLeaveSpace.emit(self)

func onLeaveSpace()-> void:
	pass

func onPositionChanged(_oldValue:Vector3)-> void:
	#Dbg.DEBUG_MSG(self.className + "::set_position: " + str(_oldValue) + " => " + str(self.position))
	if isPlayer():
		KBEngine.app.entityServerPos(position)
	if self.inWorld:
		KBEEvent.Event.set_position.emit(self)

func onUpdateVolatileData()-> void:
	pass

func onDirectionChanged(_oldValue:Vector3)-> void:
	#Dbg.DEBUG_MSG(self.className + "::set_direction: " + str(_oldValue) + " => " + str(self.direction))
	if self.inWorld:
		self.direction.x = self.direction.x * 360 / (PI * 2)
		self.direction.y = self.direction.y * 360 / (PI * 2)
		self.direction.z = self.direction.z * 360 / (PI * 2)
		KBEEvent.Event.set_direction.emit(self)
	else:
		self.direction = _oldValue

## This callback method is called when the local entity control by the client has been enabled or disabled.
## See the Entity.controlledBy() method in the CellApp server code for more infomation.
## <param name="isControlled">
## 对于玩家自身来说，它表示是否自己被其它玩家控制了；
## 对于其它entity来说，表示我本机是否控制了这个entity
## </param>
func onControlled(_bIsControlled:bool)-> void:
	pass

func getComponents(_componentName: String, _all: bool) -> Array[EntityComponent]:
	return []

## 平滑移动
# func onSmoothPositionChanged(_oldValue:Vector3)-> void:
# 	if isPlayer():
# 		KBEngine.app.entityServerPos(position)
# 	if self.inWorld:
# 		KBEEvent.Event.updatePosition.emit(self)
	"""


class EntityCall(CodeTemplate):
	m_Path = "Entities/EntityCall.gd"
	m_Code = """class_name EntityCall

enum ENTITYCALL_TYPE
{
	ENTITYCALL_TYPE_CELL = 0,		# CELL_ENTITYCALL_TYPE
	ENTITYCALL_TYPE_BASE = 1		# BASE_ENTITYCALL_TYPE
}

var id: int
var className: String
var type: ENTITYCALL_TYPE
var bundle: Bundle

func _init(_id:int, _className:String, _type:ENTITYCALL_TYPE=ENTITYCALL_TYPE.ENTITYCALL_TYPE_BASE):
	self.id = _id
	self.className = _className
	self.type = _type
	self.bundle = null

func isBase()-> bool:
	return self.type == ENTITYCALL_TYPE.ENTITYCALL_TYPE_BASE

func isCell()-> bool:
	return self.type == ENTITYCALL_TYPE.ENTITYCALL_TYPE_CELL

func newCall()-> Bundle:
	if not self.bundle:
		self.bundle = ObjectPool.createObject(Bundle)
	if self.isCell():
		self.bundle.newMessage(KBEngine.messages["Baseapp_onRemoteCallCellMethodFromClient"])
	else:
		self.bundle.newMessage(KBEngine.messages["Entity_onRemoteMethodCall"])
	self.bundle.writeInt32(self.id)
	return self.bundle

func newCallByName(_methodName:String, _entitycomponentPropertyID:int=0)-> Bundle:
	if KBEngine.app.currserver == "loginapp":
		Dbg.ERROR_MSG(self.className + "::newCall(" + _methodName + "), currserver=!" + KBEngine.app.currserver)
		return null

	var module:ScriptModule = EntityDef.moduledefs.get(self.className, null)
	if not module:
		Dbg.ERROR_MSG(self.className + "::newCall: entity-module(" + self.className + ") error, can not find from EntityDef.moduledefs")
		return null

	var method:Method = module.cell_methods[_methodName] if isCell() else module.base_methods[_methodName]
	var methodID:int = method.methodUtype
	newCall()
	self.bundle.writeUint16(_entitycomponentPropertyID)
	self.bundle.writeUint16(methodID)
	return self.bundle

func sendCall(_bundle:Bundle)-> void:
	if not _bundle:
		_bundle = self.bundle
	_bundle.send(KBEngine.app.networkInterface())
	if self.bundle == _bundle:
		self.bundle = null
"""


class ServerErrorDescrs(CodeTemplate):
	m_Path = "ServerErrorDescrs.gd"
	m_Code = """class_name ServerErrorDescrs

var serverErrs:Dictionary[int, String] = {}

func Clear()-> void:
	serverErrs.clear()

func serverErrStr(_id:int)-> String:
	return serverErrs.get(_id, "")

func _init()-> void:
	self.serverErrs = {
%(rst)s
	}
"""

	def GetCode(self, *args):
		from main import errors_xml
		tree = ET.parse(errors_xml)
		root = tree.getroot()
		rst = ""
		# 遍历子元素
		for child in root:
			_id = child.find('id').text.strip()  # strip() - 移除两端所有空白字符
			_desc = child.find('descr').text.strip()  # strip() - 移除两端所有空白字符
			# 0: "",  # 成功
			# 1: "服务器没有准备好。",
			if _id == "0":
				rst += '\t\t{0}:\"\",  # {1}\n'.format(_id, _desc)
			else:
				rst += '\t\t{0}:\"{1}\",\n'.format(_id, _desc)
		return self.m_Code % {"rst": rst}


class Blowfish(CodeTemplate):
	m_Path = "Blowfish.gd"
	m_Code = """class_name Blowfish
"""


class BlowfishFilter(CodeTemplate):
	m_Path = "BlowfishFilter.gd"
	m_Code = """
class_name BlowfishFilter extends EncryptionFilter
const BLOCK_SIZE:int = 8
const MIN_PACKET_SIZE:int = 11  # sizeof(UInt16) + 1 + BLOCK_SIZE

var m_blowfish:Blowfish
var m_packet:MemoryStream
var m_enctyptStrem:MemoryStream
var m_padSize:int
var m_packLen:int

func _init()-> void:
	self.m_blowfish = Blowfish.new()
	self.m_packet = ObjectPool.createObject(MemoryStream)
	self.m_enctyptStrem = ObjectPool.createObject(MemoryStream)

func key()-> PackedByteArray:
	return self.m_blowfish.key()

func encrypt(_stream:MemoryStream)-> void:
	var padSize:int
	if _stream.length() % BLOCK_SIZE != 0:
		padSize = int(BLOCK_SIZE - (_stream.length() % BLOCK_SIZE))
		_stream.wpos += padSize
		if _stream.wpos > KBEngine.PACKET_MAX_SIZE_TCP * 4:
			Dbg.ERROR_MSG("BlowfishFilter::encrypt: stream.wpos {0} > PACKET_MAX_SIZE_TCP {1}".format([_stream.wpos, KBEngine.PACKET_MAX_SIZE_TCP * 4]))

	self.m_blowfish.encipher(_stream.data(), _stream.length())
	var packLen:int = _stream.length() + 1
	self.m_enctyptStrem.writeUint16(packLen)
	self.m_enctyptStrem.writeUint8(padSize)
	self.m_enctyptStrem.append(_stream.data(), _stream.rpos, _stream.length())
	_stream.swap(self.m_enctyptStrem)
	self.m_enctyptStrem.clear()

func decrypt(_stream:MemoryStream)-> void:
	self.m_blowfish.decipher(_stream.data(), _stream.rpos, _stream.length())

func decryptData(_buffer:PackedByteArray, _startIndex:int, _length:int)-> void:
	self.m_blowfish.decipher(_buffer, _startIndex, _length)


func send(_socket:NetSocket, _stream:MemoryStream)-> bool:
	if not self.m_blowfish.isGood():
		Dbg.ERROR_MSG("BlowfishFilter::send: Dropping packet, due to invalid filter")
		return false
	encrypt(_stream)
	return _socket.send(_stream)

## 取出 2 个字节，组成一个 16 位无符号整数
func littleEndian(_buffer:PackedByteArray, _rpos:int)-> int:
	return _buffer.decode_u16(_rpos)  # 只要 2 字节

func recv(_reader:MessageReaderBase, _buffer:PackedByteArray, _rpos:int, _len:int)-> bool:
	if not self.m_blowfish.isGood():
		Dbg.ERROR_MSG("BlowfishFilter::recv: Dropping packet, due to invalid filter")
		return false

	if self.m_packet.length() == 0 and _len >= MIN_PACKET_SIZE \
			and _buffer.decode_u16(_rpos) - 1 == _len - 3:

		var packLen:int = _buffer.decode_u16(_rpos) - 1
		var padSize:int = _buffer[_rpos + 2]
		decryptData(_buffer, _rpos + 3, _len - 3)

		var length:int = packLen - padSize
		if _reader:
			_reader.process(_buffer, _rpos + 3, length)
		return true

	self.m_packet.append(_buffer, _rpos, _len)
	while self.m_packet.length() > 0:
		var currLen:int = 0
		var oldwpos:int = 0
		if self.m_packLen <= 0:
			# 如果满足一个最小包则尝试解包, 否则缓存这个包待与下一个包合并然后解包
			if self.m_packet.length() >= MIN_PACKET_SIZE:
				self.m_packLen = self.m_packet.readUint16()
				self.m_padSize = self.m_packet.readUint8()
				self.m_packLen -= 1
				if self.m_packet.length() > self.m_packLen:
					currLen = self.m_packet.rpos + self.m_packLen
					oldwpos = self.m_packet.wpos
					self.m_packet.wpos = currLen
				elif self.m_packet.length() < self.m_packLen:
					return false
			else:
				return false
		else:
			# 如果上一次有做过解包行为但包还没有完整则继续处理
			# 如果包是完整的下面流程会解密， 如果有多余的内容需要将其剪裁出来待与下一个包合并
			if self.m_packet.length() > self.m_packLen:
				currLen = self.m_packet.rpos + self.m_packLen
				oldwpos = self.m_packet.wpos
				self.m_packet.wpos = currLen
			elif self.m_packet.length() < self.m_packLen:
				return false
		decrypt(self.m_packet)
		self.m_packet.wpos -= self.m_padSize

		# 上面的流程能保证wpos之后不会有多余的包
		# 如果有多余的包数据会放在_recvStream
		if _reader:
			_reader.process(self.m_packet.data(), self.m_packet.rpos, self.m_packet.length())

		if currLen > 0:
			self.m_packet.rpos = currLen
			self.m_packet.wpos = oldwpos
		else:
			self.m_packet.clear()

		self.m_packLen = 0
		self.m_padSize = 0
	return true
"""


class Bundle(CodeTemplate):
	m_Path = "Bundle.gd"
	m_Code = """class_name Bundle extends RecyclableObject

var stream:MemoryStream
var streamList:Array[MemoryStream]
var numMessage:int
var messageLength:int
var msgtype:Messages.Message
var curMsgStreamIndex:int

func _init() -> void:
	clear()

func clear()-> void:
	for _i:int in range(self.streamList.size()):
		if self.stream != self.streamList[_i]:
			self.streamList[_i].reclaimObject()
	self.streamList.clear()
	if self.stream:
		self.stream.clear()
	else:
		self.stream = ObjectPool.createObject(MemoryStream)
	self.numMessage = 0
	self.messageLength = 0
	self.msgtype = null
	self.curMsgStreamIndex = 0

func reclaimObject()-> void: # TODO 对象池回收
	self.clear()
	ObjectPool.reclaimObject(self)

func newMessage(_msgtype:Messages.Message)-> void:
	self.fini(false)
	self.msgtype = _msgtype
	self.numMessage += 1
	# Dbg.DEBUG_MSG("新创建一个Message" + _msgtype.name + ":: ID:" +str(_msgtype.id))
	self.writeUint16(_msgtype.id)
	if self.msgtype.msglen == -1:
		self.writeUint16(0)
		self.messageLength = 0
	self.curMsgStreamIndex = 0

func writeMsgLength()-> void:
	if self.msgtype.msglen != -1:
		return
	var _stream:MemoryStream = self.stream
	if self.curMsgStreamIndex > 0:
		_stream = self.streamList[self.streamList.size() - self.curMsgStreamIndex]
	# Dbg.DEBUG_MSG("self.messageLength::" + str(self.messageLength) + "::" + str(_stream.buffer))
	_stream.buffer.encode_u16(2, self.messageLength)

func fini(_issend:bool)-> void:
	if self.numMessage > 0:
		self.writeMsgLength()
		self.streamList.append(self.stream)
		self.stream = ObjectPool.createObject(MemoryStream)
	if _issend:
		self.numMessage = 0
		self.msgtype = null
	self.curMsgStreamIndex = 0

func send(_network:NetworkInterfaceBase)-> void:
	# Dbg.DEBUG_MSG("发送消息:::" + self.msgtype.name + ":::" + str(self.streamList))
	self.fini(true)
	if _network.valid():
		for i:int in range(self.streamList.size()):
			var tempStream:MemoryStream = self.streamList[i]
			_network.send(tempStream)
	else:
		Dbg.ERROR_MSG("Bundle::send: networkInterface invalid!")  
	self.reclaimObject()

func checkStream(_v:int)-> void:
	if _v > self.stream.space():
		self.streamList.append(self.stream)
		self.stream = ObjectPool.createObject(MemoryStream)
		self.curMsgStreamIndex += 1
	self.messageLength += _v

#---------------------------------------------------------------------------------

func writeInt8(_v:int)-> void:
	self.checkStream(1)
	self.stream.writeInt8(_v)

func writeInt16(_v:int)-> void:
	self.checkStream(2)
	self.stream.writeInt16(_v)

func writeInt32(_v:int)-> void:
	self.checkStream(4)
	self.stream.writeInt32(_v)

func writeInt64(_v:int)-> void:
	self.checkStream(8)
	self.stream.writeInt64(_v)

func writeUint8(_v:int)-> void:
	self.checkStream(1)
	self.stream.writeUint8(_v)

func writeUint16(_v:int)-> void:
	self.checkStream(2)
	self.stream.writeUint16(_v)

func writeUint32(_v:int)-> void:
	self.checkStream(4)
	self.stream.writeUint32(_v)

func writeUint64(_v:int)-> void:
	self.checkStream(8)
	self.stream.writeUint64(_v)

func writeFloat(_v:float)-> void:
	self.checkStream(4)
	self.stream.writeFloat(_v)

func writeDouble(_v:float)-> void:
	self.checkStream(8)
	self.stream.writeDouble(_v)

func writeString(_v:String)-> void:
	self.checkStream(_v.length() + 1)
	self.stream.writeString(_v)

func writeUnicode(_v:String)-> void:
	self.writeBlob(_v.to_utf8_buffer())

func writeBlob(_v:PackedByteArray)-> void:
	self.checkStream(_v.size() + 4)
	self.stream.writeBlob(_v)

func writePython(_v:PackedByteArray)-> void:
	self.writeBlob(_v)

func writeVector2(_v:Vector2)-> void:
	self.checkStream(8)
	self.stream.writeVector2(_v)

func writeVector3(_v:Vector3)-> void:
	self.checkStream(12)
	self.stream.writeVector3(_v)

func writeVector4(_v:Vector4)-> void:
	self.checkStream(16)
	self.stream.writeVector4(_v)

func writeEntitycall(_v:PackedByteArray)-> void:
	self.checkStream(16)
	var cid:int = 0
	var id:int = 0
	var type:int = 0
	var utype:int = 0
	self.stream.writeUint64(cid)
	self.stream.writeInt32(id)
	self.stream.writeUint16(type)
	self.stream.writeUint16(utype)
"""


class DataTypes(CodeTemplate):
	m_Path = "DataTypes.gd"
	m_Code = """class_name DataTypes


class DATATYPE_BASE:
	func bind()-> void:
		pass

	func createFromStream(_stream:MemoryStream):
		return

	func addToStream(_bundle:Bundle, _v)-> void:
		_bundle.writeUint8(_v)

	func parseDefaultValStr(_v:String):
		return int(_v)

	func isSameType(_v)-> bool:
		return false


class DATATYPE_UINT8 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readUint8()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeUint8(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < 0 or _v > 0xff:
			return false
		return true


class DATATYPE_UINT16 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readUint16()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeUint16(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < 0 or _v > 0xffff:
			return false
		return true


class DATATYPE_UINT32 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readUint32()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeUint32(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < 0 or _v > 0xffffffff:
			return false
		return true


class DATATYPE_UINT64 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readUint64()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeUint64(_v)

	func isSameType(_v)-> bool:
		return _v is int and _v >= 0


class DATATYPE_INT8 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readInt8()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeInt8(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < -0x80 or _v > 0x7f:
			return false
		return true


class DATATYPE_INT16 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readInt16()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeInt16(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < -0x8000 or _v > 0x7fff:
			return false
		return true


class DATATYPE_INT32 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readInt32()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeInt32(_v)

	func isSameType(_v)-> bool:
		if not (_v is int):
			return false
		if _v < -0x80000000 or _v > 0x7fffffff:
			return false
		return true


class DATATYPE_INT64 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> int:
		return _stream.readInt64()

	func addToStream(_bundle:Bundle, _v:int)-> void:
		_bundle.writeInt64(_v)

	func isSameType(_v)-> bool:
		return _v is int


class DATATYPE_FLOAT extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> float:
		return _stream.readFloat()

	func addToStream(_bundle:Bundle, _v:float)-> void:
		_bundle.writeFloat(_v)

	func parseDefaultValStr(_v:String)-> float:
		return float(_v)

	func isSameType(_v)-> bool:
		return _v is float


class DATATYPE_DOUBLE extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> float:
		return _stream.readDouble()

	func addToStream(_bundle:Bundle, _v:float)-> void:
		_bundle.writeDouble(_v)

	func parseDefaultValStr(_v:String)-> float:
		return float(_v)

	func isSameType(_v)-> bool:
		return _v is float


class DATATYPE_STRING extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> String:
		return _stream.readString()

	func addToStream(_bundle:Bundle, _v:String)-> void:
		_bundle.writeString(_v)

	func parseDefaultValStr(_v:String)-> String:
		if _v is String:
			return _v
		return str(_v)

	func isSameType(_v)-> bool:
		return _v is String


class DATATYPE_VECTOR2 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> Vector2:
		var _x = _stream.readFloat()
		var _y = _stream.readFloat()
		return Vector2(_x, _y)

	func addToStream(_bundle:Bundle, _v:Vector2)-> void:
		_bundle.writeFloat(_v.x)
		_bundle.writeFloat(_v.y)

	func parseDefaultValStr(_v:String)-> Vector2:
		return Vector2()

	func isSameType(_v)-> bool:
		return _v is Vector2 or _v is Vector2i


class DATATYPE_VECTOR3 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> Vector3:
		var _x = _stream.readFloat()
		var _y = _stream.readFloat()
		var _z = _stream.readFloat()
		return Vector3(_x, _y, _z)

	func addToStream(_bundle:Bundle, _v:Vector3)-> void:
		_bundle.writeFloat(_v.x)
		_bundle.writeFloat(_v.y)
		_bundle.writeFloat(_v.z)

	func parseDefaultValStr(_v:String)-> Vector3:
		return Vector3()

	func isSameType(_v)-> bool:
		return _v is Vector3 or _v is Vector3i


class DATATYPE_VECTOR4 extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> Vector4:
		var _x = _stream.readFloat()
		var _y = _stream.readFloat()
		var _z = _stream.readFloat()
		var _w = _stream.readFloat()
		return Vector4(_x, _y, _z, _w)

	func addToStream(_bundle:Bundle, _v:Vector4)-> void:
		_bundle.writeFloat(_v.x)
		_bundle.writeFloat(_v.y)
		_bundle.writeFloat(_v.z)
		_bundle.writeFloat(_v.w)

	func parseDefaultValStr(_v:String)-> Vector4:
		return Vector4()

	func isSameType(_v)-> bool:
		return _v is Vector4 or _v is Vector4i


class DATATYPE_PYTHON extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> PackedByteArray:
		return _stream.readBlob()

	func addToStream(_bundle:Bundle, _v:PackedByteArray)-> void:
		_bundle.writeBlob(_v)

	func parseDefaultValStr(_v:String)-> PackedByteArray:
		return PackedByteArray()

	func isSameType(_v)-> bool:
		return _v is PackedByteArray or _v == null


class DATATYPE_UNICODE extends DATATYPE_BASE:

	func createFromStream(_stream:MemoryStream)-> String:
		return KBETools.utf8ArrayToString(_stream.readBlob())

	func addToStream(_bundle:Bundle, _v:String)-> void:
		_bundle.writeBlob(KBETools.stringToUTF8Bytes(_v))

	func parseDefaultValStr(_v:String):
		if _v is String:
			return _v
		return str(_v)

	func isSameType(_v)-> bool:
		return _v is String or _v == null


class DATATYPE_ENTITYCALL extends DATATYPE_BASE:

	# var cid:int
	# var id:int
	# var vtype:int
	# var utype:int

	# func _init():
	# 	self.reset()

	# func reset():
	# 	self.cid = 0
	# 	self.id = 0
	# 	self.vtype = 0
	# 	self.utype = 0

	# func createFromStream(_stream:MemoryStream):
	# 	self.cid = _stream.readUint64()
	# 	self.id = _stream.readInt32()
	# 	self.vtype = _stream.readUint16()
	# 	self.utype = _stream.readUint16()

	# func addToStream(_bundle:Bundle, _v)-> void:
	# 	_stream.writeUint64(self.cid)
	# 	_stream.writeInt32(self.id)
	# 	_stream.writeUint16(self.vtype)
	# 	_stream.writeUint16(self.utype)
	# 	self.reset()

	func createFromStream(_stream:MemoryStream)-> PackedByteArray:
		return _stream.readBlob()

	func addToStream(_bundle:Bundle, _v:PackedByteArray)-> void:
		_bundle.writeBlob(_v)

	func parseDefaultValStr(_v:String)-> PackedByteArray:
		return PackedByteArray()

	func isSameType(_v)-> bool:
		return _v is PackedByteArray or _v == null


class DATATYPE_BLOB extends DATATYPE_BASE:

	# func createFromStream(_stream:MemoryStream):
	# 	var _size = _stream.readUint32()
	# 	var _buf = _stream.buffer.slice(_stream.rpos, _stream.rpos + _size)
	# 	_stream.rpos += _size
	# 	return _buf

	func createFromStream(_stream:MemoryStream)-> PackedByteArray:
		return _stream.readBlob()

	func addToStream(_bundle:Bundle, _v:PackedByteArray)-> void:
		_bundle.writeBlob(_v)

	func parseDefaultValStr(_v:String)-> PackedByteArray:
		return PackedByteArray()

	func isSameType(_v)-> bool:
		return _v is PackedByteArray or _v == null


class DATATYPE_ARRAY extends DATATYPE_BASE:

	var vtype:DATATYPE_BASE
	var type_id:int = -2

	func bind()-> void:  # TODO 这里的复合类型的bind是存疑的
		if self.vtype:
			self.vtype.bind()
		elif EntityDef.id2datatypes.has(self.type_id):
			self.vtype = EntityDef.id2datatypes[self.type_id]

	func createFromStream(_stream:MemoryStream)-> Array:
		var _size:int = _stream.readUint32()
		var _datas:Array = []
		while _size > 0:
			_size -= 1
			_datas.append(self.vtype.createFromStream(_stream))
		return _datas

	func addToStream(_bundle:Bundle, _v:Array)-> void:
		_bundle.writeUint32(_v.size())
		for _item in _v:
			self.vtype.addToStream(_bundle, _item)

	func parseDefaultValStr(_v:String):
		return [0]

	func isSameType(_v)-> bool:
		if not (_v is Array):
			return false
		for _item in _v:
			if not self.vtype.isSameType(_item):
				return false
		return true


class DATATYPE_FIXED_DICT extends DATATYPE_BASE:
	var implementedBy:String = ""
	var dicttype:Dictionary[String, DATATYPE_BASE] = {}

	func bind()-> void:  # TODO 这里的复合类型的bind是存疑的
		for _itemkey in self.dicttype:
			var _utype = self.dicttype[_itemkey]
			if _utype is int and EntityDef.id2datatypes.has(_utype):
				self.dicttype[_itemkey] = EntityDef.id2datatypes[_utype]

	func createFromStream(_stream:MemoryStream)-> Dictionary:
		var _datas:Dictionary = {}
		for _itemkey:String in self.dicttype:
			_datas[_itemkey] = self.dicttype[_itemkey].createFromStream(_stream)
		return _datas

	func addToStream(_bundle:Bundle, _v:Dictionary)-> void:
		for _itemkey:String in self.dicttype:
			self.dicttype[_itemkey].addToStream(_bundle, _v[_itemkey])

	func parseDefaultValStr(_v:String)-> Dictionary:
		var _datas:Dictionary = {}
		for _itemkey:String in self.dicttype:
			_datas[_itemkey] = self.dicttype[_itemkey].parseDefaultValStr(_v)
		return _datas

	func isSameType(_v)-> bool:
		for _itemkey in self.dicttype:
			if self.dicttype[_itemkey].isSameType(_v[_itemkey]):
				return false
		return true
"""


class Dbg(CodeTemplate):
	m_Path = "Dbg.gd"
	m_Code = """class_name Dbg

enum DEBUGLEVEL
{
	DEBUG = 0,
	INFO,
	WARNING,
	ERROR,

	NOLOG,  # 放在最后面，使用这个时表示不输出任何日志（!!!慎用!!!）
}

static var debugLevel:DEBUGLEVEL = DEBUGLEVEL.DEBUG

static func INFO_MSG(_msg:String)-> void:
	if DEBUGLEVEL.INFO >= debugLevel:
		print_rich("[color=green][b]KBEngine INFO::[/b][/color] %s" % _msg)

static func DEBUG_MSG(_msg:String)-> void:
	if DEBUGLEVEL.DEBUG >= debugLevel:
		print_rich("[color=aqua][b]KBEngine DEBUG::[/b][/color] %s" % _msg)

static func WARNING_MSG(_msg:String)-> void:
	if DEBUGLEVEL.WARNING >= debugLevel:
		print_rich("[color=yellow][b]KBEngine WARNING::[/b][/color] %s" % _msg)

static func ERROR_MSG(_msg:String)-> void:
	if DEBUGLEVEL.ERROR >= debugLevel:
		print_rich("[color=red][b]KBEngine ERROR::[/b][/color] %s" % _msg)
"""


class EncryptionFilter(CodeTemplate):
	m_Path = "EncryptionFilter.gd"
	m_Code = """@abstract
class_name EncryptionFilter

@abstract func encrypt(_stream:MemoryStream)-> void
@abstract func decrypt(_stream:MemoryStream)-> void
@abstract func decryptData(_buffer:PackedByteArray, _startIndex:int, _length:int)-> void
@abstract func send(_socket:NetSocket, _stream:MemoryStream)-> bool
@abstract func recv(_reader:MessageReaderBase, _buffer:PackedByteArray, _rpos:int, _len:int)-> bool
"""


class EntityDef(CodeTemplate):
	m_Path = "EntityDef.gd"
	m_Code = """class_name EntityDef


static var datatype2id:Dictionary[String, int] = {}
static var datatypes:Dictionary[String, DataTypes.DATATYPE_BASE] = {}
static var id2datatypes:Dictionary[int, DataTypes.DATATYPE_BASE] = {}
static var entityclass:Dictionary[String, int] = {}
static var moduledefs:Dictionary[String, ScriptModule] = {}
static var idmoduledefs:Dictionary[int, ScriptModule] = {}

static func init()-> bool:
	initDataTypes()
	initDefTypes()
	initScriptModules()
	return true

static func reset()-> bool:
	clear()
	return init()


static func clear()-> void:
	datatype2id.clear()
	datatypes.clear()
	id2datatypes.clear()
	entityclass.clear()
	moduledefs.clear()
	idmoduledefs.clear()


static func initDataTypes()-> void:
	datatypes["UINT8"] = DataTypes.DATATYPE_UINT8.new()
	datatypes["UINT16"] = DataTypes.DATATYPE_UINT16.new()
	datatypes["UINT32"] = DataTypes.DATATYPE_UINT32.new()
	datatypes["UINT64"] = DataTypes.DATATYPE_UINT64.new()
	datatypes["INT8"] = DataTypes.DATATYPE_INT8.new()
	datatypes["INT16"] = DataTypes.DATATYPE_INT16.new()
	datatypes["INT32"] = DataTypes.DATATYPE_INT32.new()
	datatypes["INT64"] = DataTypes.DATATYPE_INT64.new()
	datatypes["FLOAT"] = DataTypes.DATATYPE_FLOAT.new()
	datatypes["DOUBLE"] = DataTypes.DATATYPE_DOUBLE.new()
	datatypes["STRING"] = DataTypes.DATATYPE_STRING.new()
	datatypes["VECTOR2"] = DataTypes.DATATYPE_VECTOR2.new()
	datatypes["VECTOR3"] = DataTypes.DATATYPE_VECTOR3.new()
	datatypes["VECTOR4"] = DataTypes.DATATYPE_VECTOR4.new()
	datatypes["PYTHON"] = DataTypes.DATATYPE_PYTHON.new()
	datatypes["UNICODE"] = DataTypes.DATATYPE_UNICODE.new()
	datatypes["ENTITYCALL"] = DataTypes.DATATYPE_ENTITYCALL.new()
	datatypes["BLOB"] = DataTypes.DATATYPE_BLOB.new()

static func initScriptModules()-> void:
	var pAccountModule:ScriptModule = ScriptModule.new("Account")
	EntityDef.moduledefs["Account"] = pAccountModule
	EntityDef.idmoduledefs[1] = pAccountModule

	var pAccount_position:Property = Property.new()
	pAccount_position.name = "position"
	pAccount_position.properUtype = 40000
	pAccount_position.properFlags = 4
	pAccount_position.aliasID = 1
	var Account_position_defval:Vector3 = Vector3()
	pAccount_position.defaultVal = Account_position_defval
	pAccountModule.propertys["position"] = pAccount_position 

	pAccountModule.usePropertyDescrAlias = true
	pAccountModule.idpropertys[int(pAccount_position.aliasID)] = pAccount_position

	# KBEngine.DEBUG_MSG("EntityDef::initScriptModules: add(Account), property(position / 40000).")

	var pAccount_direction:Property = Property.new()
	pAccount_direction.name = "direction"
	pAccount_direction.properUtype = 40001
	pAccount_direction.properFlags = 4
	pAccount_direction.aliasID = 2
	var Account_direction_defval:Vector3 = Vector3()
	pAccount_direction.defaultVal = Account_direction_defval
	pAccountModule.propertys["direction"] = pAccount_direction 

	pAccountModule.usePropertyDescrAlias = true
	pAccountModule.idpropertys[int(pAccount_direction.aliasID)] = pAccount_direction

	# KBEngine.DEBUG_MSG("EntityDef::initScriptModules: add(Account), property(direction / 40001).")

	var pAccount_spaceID:Property = Property.new()
	pAccount_spaceID.name = "spaceID"
	pAccount_spaceID.properUtype = 40002
	pAccount_spaceID.properFlags = 16
	pAccount_spaceID.aliasID = 3
	var Account_spaceID_defval:int = 0

	pAccount_spaceID.defaultVal = Account_spaceID_defval
	pAccountModule.propertys["spaceID"] = pAccount_spaceID 

	pAccountModule.usePropertyDescrAlias = true
	pAccountModule.idpropertys[int(pAccount_spaceID.aliasID)] = pAccount_spaceID
	# KBEngine.DEBUG_MSG("EntityDef::initScriptModules: add(Account), property(spaceID / 40002).")
	pAccountModule.useMethodDescrAlias = true

static func _initDefType(utype:int, typeName:String, name:String)-> void:
	EntityDef.datatypes[typeName] = EntityDef.datatypes.get(name)
	EntityDef.id2datatypes[utype] = EntityDef.datatypes[typeName]
	EntityDef.datatype2id[typeName] = utype

static func initDefTypes()-> void:
	_initDefType(2, "UINT8", "UINT8")
	_initDefType(3, "UINT16", "UINT16")
	_initDefType(4, "UINT32", "UINT32")
	_initDefType(5, "UINT64", "UINT64")
	_initDefType(6, "INT8", "INT8")
	_initDefType(7, "INT16", "INT16")
	_initDefType(8, "INT32", "INT32")
	_initDefType(9, "INT64", "INT64")
	_initDefType(1, "STRING", "STRING")
	_initDefType(12, "UNICODE", "UNICODE")
	_initDefType(13, "FLOAT", "FLOAT")
	_initDefType(14, "DOUBLE", "DOUBLE")
	_initDefType(10, "PYTHON", "PYTHON")
	_initDefType(10, "PY_DICT", "PY_DICT")
	_initDefType(10, "PY_TUPLE", "PY_TUPLE")
	_initDefType(10, "PY_LIST", "PY_LIST")
	_initDefType(20, "ENTITYCALL", "ENTITYCALL")
	_initDefType(11, "BLOB", "BLOB")
	_initDefType(15, "VECTOR2", "VECTOR2")
	_initDefType(16, "VECTOR3", "VECTOR3")
	_initDefType(17, "VECTOR4", "VECTOR4")

	for datatypeStr:String in EntityDef.datatypes.keys():
		var dataType:DataTypes.DATATYPE_BASE = EntityDef.datatypes.get(datatypeStr)
		if dataType:
			dataType.bind()
"""


class KBEEvent(CodeTemplate):
	m_Path = "KBEEvent.gd"
	m_Code = """class_name KBEEvent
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
"""


class KBEMain(CodeTemplate):
	m_Path = "KBEMain.gd"
	m_Code = """extends Node
var gameapp:KBEngine


@export var debugLevel:Dbg.DEBUGLEVEL = Dbg.DEBUGLEVEL.DEBUG
@export var ip:String = "127.0.0.1"
@export var port:int = 20013
@export var clientType:KBEngine.CLIENT_TYPE = KBEngine.CLIENT_TYPE.CLIENT_TYPE_MINI
@export var networkEncryptType:KBEngine.NETWORK_ENCRYPT_TYPE = KBEngine.NETWORK_ENCRYPT_TYPE.ENCRYPT_TYPE_NONE
@export var syncPlayerMS:int = 100

@export var serverHeartbeatTick:int = 30
@export var useAliasEntityID:bool = true
@export var isOnInitCallPropertysSetMethods:bool = true
@export var forceDisableUDP:bool = true

func _ready()-> void:
	Dbg.INFO_MSG("clientapp::start()")
	initKBEngine()

func initKBEngine()-> void:
	Dbg.debugLevel = debugLevel
	var args:KBEngineArgs = KBEngineArgs.new()
	args.ip = ip
	args.port = port
	args.clientType = clientType
	args.networkEncryptType = networkEncryptType
	args.syncPlayerMS = syncPlayerMS
	args.serverHeartbeatTick = serverHeartbeatTick
	args.useAliasEntityID = useAliasEntityID
	args.isOnInitCallPropertysSetMethods = isOnInitCallPropertysSetMethods
	args.forceDisableUDP = forceDisableUDP
	gameapp = KBEngine.new(args)

func OnDestroy()-> void:
	Dbg.INFO_MSG("clientapp::OnDestroy(): begin")
	if gameapp:
		pass
		# KBEngine.app.destroy()

	KBEEvent.Event.clearFiredEvents()
	Dbg.INFO_MSG("clientapp::OnDestroy(): end")

func _physics_process(_delta:float)-> void:
	KBEUpdate()

func KBEUpdate()-> void:
	if gameapp:
		gameapp.process()

func _exit_tree()-> void:
	KBEEvent.Event.logout.emit()

"""


class KBEngine(CodeTemplate):
	m_Path = "KBEngine.gd"
	m_Code = """class_name KBEngine
## [b]KBEgine服务器的客户端模块[/b][br]
## 这是KBEngine插件的核心模块
## 包括网络创建、持久化协议、entities的管理、以及引起对外可调用接口。
##
## @tutorial: https://kbengine.github.io//cn/docs/programming/clientsdkprogramming.html
## @tutorial: http://www.kbengine.org/docs/programming/clientsdkprogramming.html
## @tutorial: http://www.kbengine.org/docs/programming/kbe_message_format.html	
## @tutorial: http://www.kbengine.org/cn/docs/programming/clientsdkprogramming.html
## @tutorial: http://www.kbengine.org/cn/docs/programming/kbe_message_format.html
#region 全局变量

enum CLIENT_TYPE
{
	CLIENT_TYPE_MOBILE				= 1, # Mobile(Phone, Pad)
	CLIENT_TYPE_WIN					= 2, # Windows Application program
	CLIENT_TYPE_LINUX				= 3, # Linux Application program
	CLIENT_TYPE_MAC					= 4, # Mac Application program
	CLIENT_TYPE_BROWSER				= 5, # Web，HTML5，Flash
	CLIENT_TYPE_BOTS				= 6, # bots
	CLIENT_TYPE_MINI				= 7, # Mini-Client
}

enum NETWORK_ENCRYPT_TYPE  # 加密通信类型
{
	ENCRYPT_TYPE_NONE = 0,  # 无加密
	ENCRYPT_TYPE_BLOWFISH = 1,  # Blowfish
}

const PACKET_MAX_SIZE:int          = 1460*4
const PACKET_MAX_SIZE_TCP:int      = 1460
const PACKET_MAX_SIZE_UDP:int      = 1472
const KBE_FLT_MAX:float            = INF
#-----------------------------------------------------------------------------------------
#										global property
#-----------------------------------------------------------------------------------------
var username:String = "kbengine"
var password:String = "123456"

# 服务端分配的baseapp地址
var baseappIP:String
var baseappTcpPort:int
var baseappUdpPort:int

# 当前状态
var currserver:String
var currstate:String

# 服务端下行以及客户端上行用于登录时处理的账号绑定的二进制信息
# 该信息由用户自己进行扩展
var m_serverdatas:PackedByteArray
var m_clientdatas:PackedByteArray

# 通信协议加密，blowfish协议
var m_encryptedKey:PackedByteArray

# 服务端与客户端的版本号以及协议MD5
var serverVersion:String
var clientVersion:String = "2.6.3"
var serverScriptVersion:String
var clientScriptVersion:String = "0.1.0"
var serverProtocolMD5:String = "EB8AE9F114C8797B1E70E1A629686A27"
var serverEntitydefMD5:String = "363BB7D9C7C9010E5779213C13D38542"

# 当前玩家的实体id与实体类别
var entity_uuid:int
var entity_id:int
var entity_type:String

var m_controlledEntities:Array[Entity]
# 当前服务端最后一次同步过来的玩家位置
var m_entityServerPos:Vector3
# space的数据，具体看API手册关于spaceData
# @tutorial: https://github.com/kbengine/kbengine/tree/master/docs/api
var m_spacedatas:Dictionary[String, String]
# 所有实体都保存于这里， 请参看API手册关于entities部分
# @tutorial: https://github.com/kbengine/kbengine/tree/master/docs/api
var entities:Dictionary[int, Entity]

# 在玩家View范围小于256个实体时我们可以通过一字节索引来找到entity
var m_entityIDAliasIDList:Array[int]
var m_bufferedCreateEntityMessages:Dictionary[int, MemoryStream]

# 所有服务端错误码对应的错误描述
var m_serverErrs:ServerErrorDescrs = ServerErrorDescrs.new() 
var m_lastTickTime:int = Time.get_ticks_msec() # 毫秒
var m_lastTickCBTime:int = Time.get_ticks_msec() # 毫秒
var m_lastUpdateToServerTime:int = Time.get_ticks_msec() # 毫秒
#上传玩家信息到服务器间隔，单位毫秒
var m_updatePlayerToServerPeroid:float = 100.0
const _1MS_TO_100NS:int = 10000
#加密过滤器
var m_filter:EncryptionFilter
# 玩家当前所在空间的id， 以及空间对应的资源
var spaceID:int
var spaceResPath:String
var isLoadedGeometry:bool = false
# 按照标准，每个客户端部分都应该包含这个属性
const component:String = "client" 
#endregion

var m_networkInterface:NetworkInterfaceBase
var m_args:KBEngineArgs

static var m_app:KBEngine

static var loginappMessages:Dictionary[int, Messages.Message] = Messages.loginappMessages
static var baseappMessages:Dictionary[int, Messages.Message] = Messages.baseappMessages
static var clientMessages:Dictionary[int, Messages.Message] = Messages.clientMessages
static var messages:Dictionary[String, Messages.Message] = Messages.messages

static var app:KBEngine:
	get:
		return getSingleton()

static func getSingleton()-> KBEngine:
	if not m_app:
		Dbg.ERROR_MSG("KBEngineApp is null")
	return m_app

func _init(_args:KBEngineArgs) -> void:
	if m_app:
		print_stack()
		Dbg.ERROR_MSG("Only one instance of KBEngineApp!")
		return
	m_app = self
	initialize(_args)

func initialize(_args:KBEngineArgs)-> bool:
	self.m_args = _args
	self.m_updatePlayerToServerPeroid = _args.syncPlayerMS
	EntityDef.init()
	initNetwork()
	installEvents()
	return true

func initNetwork()-> void:
	self.m_filter = null
	Messages.init()
	self.m_networkInterface = NetworkInterfaceTCP.new()

func installEvents()-> void:
	KBEEvent.Event.createAccount.connect(self.createAccount)
	KBEEvent.Event.login.connect(self.login)
	KBEEvent.Event.logout.connect(self.logout)
	KBEEvent.Event.reloginBaseapp.connect(self.reloginBaseapp)
	KBEEvent.Event.resetPassword.connect(self.resetPassword)
	KBEEvent.Event.bindAccountEmail.connect(self.bindAccountEmail)
	KBEEvent.Event.newPassword.connect(self.newPassword)
	KBEEvent.Event.closeNetwork.connect(self._closeNetwork)

func getInitArgs()-> KBEngineArgs:
	return self.m_args

func destroy()-> void:
	Dbg.WARNING_MSG("KBEngine::destroy()")
	if self.currserver == "baseapp":
		logout()
	reset()
	KBEEvent.Event.deregister(self)
	resetMessages()
	KBEngine.app = null

func networkInterface()-> NetworkInterfaceBase:
	return self.m_networkInterface

func serverdatas()-> PackedByteArray:
	return self.m_serverdatas

func entityServerPos(_pos:Vector3)-> void:
	self.m_entityServerPos = _pos

func resetMessages()-> void:
	self.m_serverErrs.Clear()
	Messages.clear()
	EntityDef.reset()
	Dbg.DEBUG_MSG("KBEngine::resetMessages()")

func reset()-> void:
	KBEEvent.Event.clearFiredEvents()
	clearEntities(true)
	self.currserver = ""
	self.currstate = ""
	self.m_serverdatas = PackedByteArray()
	self.serverVersion = ""
	self.serverScriptVersion = ""
	self.entity_uuid = 0
	self.entity_id = 0
	self.entity_type = ""
	self.m_entityIDAliasIDList.clear()
	self.m_bufferedCreateEntityMessages.clear()
	self.m_lastTickTime = Time.get_ticks_msec()
	self.m_lastTickCBTime = Time.get_ticks_msec()
	self.m_lastUpdateToServerTime = Time.get_ticks_msec()
	self.spaceID = 0
	self.spaceResPath = ""
	self.isLoadedGeometry = false
	if self.m_networkInterface:
		self.m_networkInterface.reset()
	self.m_filter = null
	self.m_networkInterface = NetworkInterfaceTCP.new()
	self.m_spacedatas.clear()

## 插件的主循环处理函数
func process()-> void:
	# 处理网络
	if self.m_networkInterface:
		self.m_networkInterface.process()
	# 向服务端发送心跳以及同步角色信息到服务端
	sendTick()

## 当前玩家entity
func player()-> Entity:
	return self.entities.get(self.entity_id, null)

func _closeNetwork(_networkInterface:NetworkInterfaceBase)-> void:
	_networkInterface.close()

## 向服务端发送心跳以及同步角色信息到服务端
func sendTick()-> void:
	if self.m_networkInterface == null or self.m_networkInterface.connected == false:
		return
	var span:int = Time.get_ticks_msec() - self.m_lastTickTime
	# 更新玩家的位置与朝向到服务端
	updatePlayerToServer()
	if self.m_args.serverHeartbeatTick > 0 \
			and span > self.m_args.serverHeartbeatTick * 1000:
		span = self.m_lastTickCBTime - self.m_lastTickTime
		# 如果心跳回调接收时间小于心跳发送时间，说明没有收到回调
		# 此时应该通知客户端掉线了
		if span < 0:
			Dbg.ERROR_MSG("sendTick: Receive appTick timeout!")
			self.m_networkInterface.close()
			return

		var Loginapp_onClientActiveTickMsg:Messages.Message = Messages.messages.get("Loginapp_onClientActiveTick")
		var Baseapp_onClientActiveTickMsg:Messages.Message = Messages.messages.get("Baseapp_onClientActiveTick")
		if self.currserver == "loginapp":
			if Loginapp_onClientActiveTickMsg:
				var bundle:Bundle = ObjectPool.createObject(Bundle)
				bundle.newMessage(Loginapp_onClientActiveTickMsg)
				bundle.send(self.m_networkInterface)
		else:
			if Baseapp_onClientActiveTickMsg:
				var bundle:Bundle = ObjectPool.createObject(Bundle)
				bundle.newMessage(Baseapp_onClientActiveTickMsg)
				bundle.send(self.m_networkInterface)
		self.m_lastTickTime = Time.get_ticks_msec()

## 服务器心跳回调
func Client_onAppActiveTickCB()-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()

## 与服务端握手，与任何一个进程连接之后应该第一时间进行握手
func hello()-> void:
	var bundle:Bundle = ObjectPool.createObject(Bundle)
	if self.currserver == "loginapp":
		bundle.newMessage(Messages.messages["Loginapp_hello"])
	else:
		bundle.newMessage(Messages.messages["Baseapp_hello"])
	self.m_filter = null
	if self.m_args.networkEncryptType == NETWORK_ENCRYPT_TYPE.ENCRYPT_TYPE_BLOWFISH:
		self.m_filter = BlowfishFilter.new()
		self.m_encryptedKey = self.m_filter.key()
		self.m_networkInterface.setFilter(null)
	bundle.writeString(clientVersion)
	bundle.writeString(clientScriptVersion)
	bundle.writeBlob(self.m_encryptedKey)
	bundle.send(self.m_networkInterface)

## 握手之后服务端的回调
func Client_onHelloCB(_stream:MemoryStream)-> void:
	var str_serverVersion:String = _stream.readString()
	self.serverScriptVersion = _stream.readString()
	var currentServerProtocolMD5:String = _stream.readString()
	var currentServerEntitydefMD5:String = _stream.readString()
	var ctype:int = _stream.readInt32()

	Dbg.DEBUG_MSG("KBEngine::Client_onHelloCB: verInfo(" + str_serverVersion
		+ "), scriptVersion("+ serverScriptVersion + "), srvProtocolMD5("+ serverProtocolMD5 
		+ "), srvEntitydefMD5("+ serverEntitydefMD5 + "), + ctype(" + str(ctype) + ")!")

	if str_serverVersion != "Getting":
		self.serverVersion = str_serverVersion
		# TODO 这里可以校验ProtocolMD5，但是自动SDK不通过验证，应该要自己手动改
		if self.serverProtocolMD5 != currentServerProtocolMD5:
			Dbg.WARNING_MSG("Client_onHelloCB: digest not match! serverProtocolMD5=" + serverProtocolMD5 + "(server: " + currentServerProtocolMD5 + ")")
		#	KBEEvent.Event.onVersionNotMatch.emit(self.clientVersion, self.serverVersion)
		# 	return

		if self.serverEntitydefMD5 != currentServerEntitydefMD5:
			Dbg.ERROR_MSG("Client_onHelloCB: digest not match! serverEntitydefMD5=" + serverEntitydefMD5 + "(server: " + currentServerEntitydefMD5 + ")")
			KBEEvent.Event.onVersionNotMatch.emit(self.clientVersion, self.serverVersion)
			return

	if self.m_args.networkEncryptType == NETWORK_ENCRYPT_TYPE.ENCRYPT_TYPE_BLOWFISH:
		self.m_networkInterface.setFilter(self.m_filter)
		self.m_filter = null

	onServerDigest()
	if currserver == "baseapp":
		onLogin_baseapp()
	else:
		onLogin_loginapp()

## 服务端错误描述导入了
func Client_onImportServerErrorsDescr(_stream:MemoryStream)-> void:
	pass  # 无需实现，已由插件生成静态代码

## 从服务端返回的二进制流导入客户端消息协议
func Client_onImportClientMessages(_stream:MemoryStream)-> void:
	pass  # 无需实现，已由插件生成静态代码

## 从服务端返回的二进制流导入客户端消息协议
func Client_onImportClientEntityDef(_stream:MemoryStream)-> void:
	pass  # 无需实现，已由插件生成静态代码

func Client_onImportClientSDK(_stream:MemoryStream)-> void:
	var remainingFiles:int = _stream.readInt32()
	var fileName:String = _stream.readString()
	var fileSize:int = _stream.readInt32()
	var fileDatas:PackedByteArray = _stream.readBlob()
	KBEEvent.Event.onImportClientSDK.emit(remainingFiles, fileName, fileSize, fileDatas)

## 引擎版本不匹配
func Client_onVersionNotMatch(_stream:MemoryStream)-> void:
	self.serverVersion = _stream.readString()
	Dbg.ERROR_MSG("Client_onVersionNotMatch: verInfo=" + clientVersion + "(server: " + serverVersion + ")")
	KBEEvent.Event.onVersionNotMatch.emit(self.clientVersion, self.serverVersion)

## 脚本版本不匹配
func Client_onScriptVersionNotMatch(_stream:MemoryStream)-> void:
	self.serverScriptVersion = _stream.readString()
	Dbg.ERROR_MSG("Client_onScriptVersionNotMatch: verInfo=" + clientScriptVersion + "(server: " + serverScriptVersion + ")")
	KBEEvent.Event.onScriptVersionNotMatch.emit(self.clientScriptVersion, self.serverScriptVersion)

## 被服务端踢出
func Client_onKicked(_failedcode:int)-> void:
	Dbg.DEBUG_MSG("Client_onKicked: failedcode=" + str(_failedcode) + "(" + serverErr(_failedcode) + ")")
	KBEEvent.Event.onKicked.emit(_failedcode)

## 登录到服务端，必须登录完成loginapp与网关(baseapp)，登录流程才算完毕
func login(_username: String, _password: String, _datas: PackedByteArray)-> void:
	self.username = _username
	self.password = _password
	self.m_clientdatas = _datas
	login_loginapp(true)

## 登录到服务端(loginapp), 登录成功后还必须登录到网关(baseapp)登录流程才算完毕
func login_loginapp(_noconnect:bool)-> void:
	if _noconnect:
		reset()
		self.m_networkInterface.connectTo(self.m_args.ip, self.m_args.port, onConnectTo_loginapp_callback, null)
	else:
		Dbg.DEBUG_MSG("KBEngine::login_loginapp(): send login! username=" + username)
		var bundle:Bundle = ObjectPool.createObject(Bundle)
		bundle.newMessage(Messages.messages["Loginapp_login"])
		bundle.writeInt8(int(self.m_args.clientType))
		bundle.writeBlob(self.m_clientdatas)
		bundle.writeString(self.username)
		bundle.writeString(self.password)
		bundle.send(self.m_networkInterface)

func onConnectTo_loginapp_callback(_ip:String, _port:int, _success:bool, _userData:Object)-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	if not _success:
		Dbg.ERROR_MSG("KBEngine::login_loginapp(): connect %s:%s error!" % [_ip, _port])  
		return
	self.currserver = "loginapp"
	self.currstate = "login"
	Dbg.DEBUG_MSG("KBEngine::login_loginapp(): connect %s:%s success!" % [_ip, _port])
	hello()

func onLogin_loginapp()-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	login_loginapp(false)


## 登录到服务端，登录到网关(baseapp)
func login_baseapp(_noconnect:bool)-> void:
	if _noconnect:
		KBEEvent.Event.onLoginBaseapp.emit()
		self.m_networkInterface.reset()
		if self.m_args.forceDisableUDP or baseappUdpPort == 0:
			self.m_networkInterface = NetworkInterfaceTCP.new()
			self.m_networkInterface.connectTo(self.baseappIP, self.baseappTcpPort, onConnectTo_baseapp_callback, null)
		else:
			self.m_networkInterface = NetworkInterfaceKCP.new()
			self.m_networkInterface.connectTo(self.baseappIP, self.baseappUdpPort, onConnectTo_baseapp_callback, null)
	else:
		var bundle:Bundle = ObjectPool.createObject(Bundle)
		bundle.newMessage(Messages.messages["Baseapp_loginBaseapp"])
		bundle.writeString(username)
		bundle.writeString(password)
		bundle.send(self.m_networkInterface)

func onConnectTo_baseapp_callback(_ip:String, _port:int, _success:bool, _userData:Object)-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	if not _success:
		Dbg.ERROR_MSG("KBEngine::login_baseapp(): connect {0}:{1} error!".format([_ip, _port]))
		return
	self.currserver = "baseapp"
	self.currstate = ""
	Dbg.DEBUG_MSG("KBEngine::login_baseapp(): connect {0}:{1} success!".format([_ip, _port]))
	hello()

func onLogin_baseapp()-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	login_baseapp(false)

## 重登录到网关(baseapp)
## 一些移动类应用容易掉线，可以使用该功能快速的重新与服务端建立通信
func reloginBaseapp()-> void:
	self.m_lastTickTime = Time.get_ticks_msec()
	self.m_lastTickCBTime = Time.get_ticks_msec()
	if self.m_networkInterface.valid():
		return
	KBEEvent.Event.onReloginBaseapp.emit()
	self.m_networkInterface.reset()
	if self.m_args.forceDisableUDP or self.baseappUdpPort == 0:
		self.m_networkInterface = NetworkInterfaceTCP.new()
		self.m_networkInterface.connectTo(self.baseappIP, self.baseappTcpPort, onReConnectTo_baseapp_callback, null)
	else:
		self.m_networkInterface = NetworkInterfaceKCP.new()
		self.m_networkInterface.connectTo(self.baseappIP, self.baseappUdpPort, onReConnectTo_baseapp_callback, null)

func onReConnectTo_baseapp_callback(_ip:String, _port:int, _success:bool, _userData:Object)-> void:
	if not _success:
		Dbg.ERROR_MSG("KBEngine::reloginBaseapp(): connect {0}:{1} error!".format([_ip, _port]))
		return
	Dbg.DEBUG_MSG("KBEngine::relogin_baseapp(): connect {0}:{1} success!".format([_ip, _port]))

	var bundle:Bundle = ObjectPool.createObject(Bundle)
	bundle.newMessage(Messages.messages["Baseapp_reloginBaseapp"])
	bundle.writeString(self.username)
	bundle.writeString(self.password)
	bundle.writeUint64(self.entity_uuid)
	bundle.writeInt32(self.entity_id)
	bundle.send(self.m_networkInterface)
	self.m_lastTickCBTime = Time.get_ticks_msec()

## 登出baseapp
func logout()-> void:
	var bundle:Bundle = ObjectPool.createObject(Bundle)
	bundle.newMessage(Messages.messages["Baseapp_logoutBaseapp"])
	bundle.writeUint64(self.entity_uuid)
	bundle.writeInt32(self.entity_id)
	bundle.send(self.m_networkInterface)

## 通过错误id得到错误描述
func serverErr(_id:int)-> String:
	return self.m_serverErrs.serverErrStr(_id)

func onOpenLoginapp_resetpassword()-> void:
	Dbg.DEBUG_MSG("KBEngine::onOpenLoginapp_resetpassword: successfully!")
	self.currserver = "loginapp"
	self.currstate = "resetpassword"
	self.m_lastTickCBTime = Time.get_ticks_msec()
	resetpassword_loginapp(false)

## 重置密码, 通过loginapp
func resetPassword(_username:String)-> void:
	self.username = _username
	resetpassword_loginapp(true)

## 重置密码, 通过loginapp
func resetpassword_loginapp(_noconnect:bool)-> void:
	if _noconnect:
		reset()
		self.m_networkInterface.connectTo(self.m_args.ip, self.m_args.port, onConnectTo_resetpassword_callback, null)
	else:
		var bundle:Bundle = ObjectPool.createObject(Bundle)
		bundle.newMessage(Messages.messages["Loginapp_reqAccountResetPassword"])
		bundle.writeString(self.username)
		bundle.send(self.m_networkInterface)

func onConnectTo_resetpassword_callback(_ip:String, _port:int, _success:bool, _userData:Object)-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	if not _success:
		Dbg.ERROR_MSG("KBEngine::resetpassword_loginapp(): connect {0}:{1} error!".format([_ip, _port]))
		return
	Dbg.DEBUG_MSG("KBEngine::resetpassword_loginapp(): connect {0}:{1} success!".format([_ip, _port]))
	onOpenLoginapp_resetpassword()

func Client_onReqAccountResetPasswordCB(_failcode:int)-> void:
	KBEEvent.Event.onResetPassword.emit(_failcode)
	if _failcode != 0:
		Dbg.ERROR_MSG("KBEngine::Client_onReqAccountResetPasswordCB: " + self.username + " failed! code=" + str(_failcode) + "(" + self.serverErr(_failcode) + ")!")
		return
	Dbg.DEBUG_MSG("KBEngine::Client_onReqAccountResetPasswordCB: " + self.username + " success!")

## 绑定Email，通过baseapp
func bindAccountEmail(_emailAddress:String)-> void:
	var bundle:Bundle = ObjectPool.createObject(Bundle)
	bundle.newMessage(Messages.messages["Baseapp_reqAccountBindEmail"])
	bundle.writeInt32(self.entity_id)
	bundle.writeString(self.password)
	bundle.writeString(_emailAddress)
	bundle.send(self.m_networkInterface)

func Client_onReqAccountBindEmailCB(_failcode:int)-> void:
	KBEEvent.Event.onBindAccountEmail.emit(_failcode)
	if _failcode != 0:
		Dbg.ERROR_MSG("KBEngine::Client_onReqAccountBindEmailCB: " + self.username + " failed! code=" + str(_failcode) + "(" + self.serverErr(_failcode) + ")!")
		return
	Dbg.DEBUG_MSG("KBEngine::Client_onReqAccountBindEmailCB: " + self.username + " success!")

## 设置新密码，通过baseapp， 必须玩家登录在线操作所以是baseapp。
func newPassword(old_password:String, new_password:String)-> void:
	var bundle:Bundle = ObjectPool.createObject(Bundle)
	bundle.newMessage(Messages.messages["Baseapp_reqAccountNewPassword"])
	bundle.writeInt32(self.entity_id)
	bundle.writeString(old_password)
	bundle.writeString(new_password)
	bundle.send(self.m_networkInterface)

func Client_onReqAccountNewPasswordCB(_failcode:int)-> void:
	KBEEvent.Event.onNewPassword.emit(_failcode)
	if _failcode != 0:
		Dbg.ERROR_MSG("KBEngine::Client_onReqAccountNewPasswordCB: " + self.username + " failed! code=" + str(_failcode) + "(" + self.serverErr(_failcode) + ")!")
		return
	Dbg.DEBUG_MSG("KBEngine::Client_onReqAccountNewPasswordCB: " + self.username + " success!")

func createAccount(_username:String, _password:String, _datas:PackedByteArray)-> void:
	self.username = _username
	self.password = _password
	self.m_clientdatas = _datas
	self.createAccount_loginapp(true)

## 创建账号，通过loginapp
func createAccount_loginapp(_noconnect:bool)-> void:
	if _noconnect:
		reset()
		self.m_networkInterface.connectTo(self.m_args.ip, self.m_args.port, onConnectTo_createAccount_callback, null)
	else:
		var bundle:Bundle = ObjectPool.createObject(Bundle)
		bundle.newMessage(Messages.messages["Loginapp_reqCreateAccount"])
		bundle.writeString(self.username)
		bundle.writeString(self.password)
		bundle.writeBlob(self.m_clientdatas)
		bundle.send(self.m_networkInterface)

func onOpenLoginapp_createAccount()-> void: 
	Dbg.DEBUG_MSG("KBEngine::onOpenLoginapp_createAccount: successfully!")
	self.currserver = "loginapp"
	self.currstate = "createAccount"
	self.m_lastTickCBTime = Time.get_ticks_msec()
	createAccount_loginapp(false)

func onConnectTo_createAccount_callback(_ip:String, _port:int, _success:bool, _userData:Object)-> void:
	self.m_lastTickCBTime = Time.get_ticks_msec()
	if not _success:
		Dbg.ERROR_MSG("KBEngine::createAccount_loginapp(): connect {0}:{1} error!".format([_ip, _port]))
		return
	Dbg.DEBUG_MSG("KBEngine::createAccount_loginapp(): connect {0}:{1} success!".format([_ip, _port])) 
	onOpenLoginapp_createAccount()

## 获得了服务端摘要信息， 摘要包括协议MD5， entitydefMD5
func onServerDigest()-> void:
	pass

## 登录loginapp失败了
func Client_onLoginFailed(_stream:MemoryStream)-> void:
	var _failedcode = _stream.readUint16()
	self.m_serverdatas = _stream.readBlob()
	Dbg.ERROR_MSG("KBEngine::Client_onLoginFailed: failedcode(" + str(_failedcode) + ":" + serverErr(_failedcode) + "), datas(" + str(self.m_serverdatas.size()) + ")!")
	KBEEvent.Event.onLoginFailed.emit(_failedcode, self.m_serverdatas)

## 登录loginapp成功了
func Client_onLoginSuccessfully(_stream:MemoryStream)-> void:
	var accountName:String = _stream.readString()
	self.username = accountName
	self.baseappIP = _stream.readString()
	self.baseappTcpPort = _stream.readUint16()
	self.baseappUdpPort = _stream.readUint16()
	self.m_serverdatas = _stream.readBlob()
	Dbg.DEBUG_MSG("KBEngine::Client_onLoginSuccessfully: accountName(" + accountName + "), addr(" + 
			baseappIP + ":" + str(baseappTcpPort) + "|" + str(baseappUdpPort) + "), datas(" + str(self.m_serverdatas.size()) + ")!")
	login_baseapp(true)

## 登录baseapp失败了
func Client_onLoginBaseappFailed(_failedcode:int)-> void:
	Dbg.ERROR_MSG("KBEngine::Client_onLoginBaseappFailed: failedcode=" + str(_failedcode) + "("+ serverErr(_failedcode) + ")!")
	KBEEvent.Event.onLoginBaseappFailed.emit(_failedcode)

## 重登录baseapp失败了
func Client_onReloginBaseappFailed(_failedcode:int)-> void:
	Dbg.ERROR_MSG("KBEngine::Client_onReloginBaseappFailed: failedcode=" + str(_failedcode) + "(" + serverErr(_failedcode) + ")!")
	KBEEvent.Event.onReloginBaseappFailed.emit(_failedcode)

## 登录baseapp成功了
func Client_onReloginBaseappSuccessfully(_stream:MemoryStream)-> void:
	self.entity_uuid = _stream.readUint64()
	Dbg.DEBUG_MSG("KBEngine::Client_onReloginBaseappSuccessfully: name(" + username + ")!")
	KBEEvent.Event.onReloginBaseappSuccessfully.emit()

## 服务端通知创建一个角色
func Client_onCreatedProxies(_rndUUID:int, _eid:int, _entityType:String)-> void:
	Dbg.DEBUG_MSG("KBEngine::Client_onCreatedProxies: eid[{0}], entityType[{1}]!".format([_eid, _entityType]))
	self.entity_uuid = _rndUUID
	self.entity_id = _eid
	self.entity_type = _entityType

	if not self.entities.has(_eid):
		var module:ScriptModule = EntityDef.moduledefs.get(_entityType)
		if not module:
			Dbg.ERROR_MSG("KBEngine::Client_onCreatedProxies: not found module(" + str(_entityType) + ")!")
			return

		var runclass:Script = module.entityScript
		if not runclass:
			Dbg.ERROR_MSG("KBEngine::Client_onCreatedProxies: not found entityScript in type" + str(_entityType))
			return

		var _entity:Entity = CreateEntityByCls(runclass)
		_entity.id = _eid
		_entity.className = _entityType
		_entity.onGetBase()
		self.entities[_eid] = _entity
		var entityMessage:MemoryStream = self.m_bufferedCreateEntityMessages.get(_eid)
		if entityMessage:
			Client_onUpdatePropertys(entityMessage)
			self.m_bufferedCreateEntityMessages.erase(_eid)
			entityMessage.reclaimObject()
		_entity.__init__()
		_entity.attachComponents()
		_entity.inited = true

		if self.m_args.isOnInitCallPropertysSetMethods:
			_entity.callPropertysSetMethods()
	else:
		var entityMessage:MemoryStream = self.m_bufferedCreateEntityMessages.get(_eid)
		if entityMessage:
			Client_onUpdatePropertys(entityMessage)
			self.m_bufferedCreateEntityMessages.erase(_eid)
			entityMessage.reclaimObject()

func findEntity(_entityID:int)-> Entity:
	return self.entities.get(_entityID, null)

## 通过流数据获得View实体的ID
func getViewEntityIDFromStream(_stream:MemoryStream)-> int:
	if not self.m_args.useAliasEntityID:
		return _stream.readInt32()

	var _id:int = 0
	if self.m_entityIDAliasIDList.size() > 255:
		_id = _stream.readInt32()
	else:
		var aliasID:int = _stream.readUint8()
		# 如果为0且客户端上一步是重登陆或者重连操作并且服务端entity在断线期间一直处于在线状态
		# 则可以忽略这个错误, 因为cellapp可能一直在向baseapp发送同步消息， 当客户端重连上时未等
		# 服务端初始化步骤开始则收到同步信息, 此时这里就会出错。
		if self.m_entityIDAliasIDList.size() <= aliasID:
			return 0
		_id = self.m_entityIDAliasIDList[aliasID]
	return _id

## 服务端使用优化的方式更新实体属性数据
func Client_onUpdatePropertysOptimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	onUpdatePropertys_(_eid, _stream)

## 服务端更新实体属性数据
func Client_onUpdatePropertys(_stream:MemoryStream)-> void:
	var _eid:int = _stream.readInt32()
	onUpdatePropertys_(_eid, _stream)

func onUpdatePropertys_(_eid:int, _stream:MemoryStream)-> void:
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		var entityMessage:MemoryStream = self.m_bufferedCreateEntityMessages.get(_eid)
		if entityMessage:  # TODO: 可能有误，原插件是这么写的，为啥找到entityMessage还报entity not found错误？
			Dbg.ERROR_MSG("KBEngine::Client_onUpdatePropertys: entity(" + str(_eid) + ") not found!")
			return
		var stream1:MemoryStream = ObjectPool.createObject(MemoryStream)
		stream1.wpos = _stream.wpos
		stream1.rpos = _stream.rpos - 4
		stream1.setBuffer(_stream.data().slice(0, _stream.wpos)) # Array.Copy(_stream.data(), stream1.data(), _stream.wpos)
		self.m_bufferedCreateEntityMessages[_eid] = stream1
		return
	_entity.onUpdatePropertys(_stream)

## 服务端使用优化的方式调用实体方法
func Client_onRemoteMethodCallOptimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	onRemoteMethodCall_(_eid, _stream)

## 服务端调用实体方法
func Client_onRemoteMethodCall(_stream:MemoryStream)-> void:
	var _eid:int = _stream.readInt32()
	onRemoteMethodCall_(_eid, _stream)

func onRemoteMethodCall_(_eid:int, _stream:MemoryStream)-> void:
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onRemoteMethodCall: entity(" + str(_eid) + ") not found!")
		return
	_entity.onRemoteMethodCall(_stream)

func CreateEntityByCls(_cls:Script)-> Entity:
	if KBETools.is_subclass_of(_cls, Entity):
		return _cls.new()
	else:
		Dbg.ERROR_MSG("KBEngine::CreateEntityByCls: not found entityScript in type" + str(_cls))
		return null

## 服务端通知一个实体进入了世界(如果实体是当前玩家则玩家第一次在一个space中创建了， 如果是其他实体则是其他实体进入了玩家的View)
func Client_onEntityEnterWorld(_stream:MemoryStream)-> void:
	var _eid:int = _stream.readInt32()
	if self.entity_id > 0 and self.entity_id != _eid:
		self.m_entityIDAliasIDList.append(_eid)
	var uentityType:int
	if EntityDef.idmoduledefs.size() > 255:
		uentityType = _stream.readUint16()
	else:
		uentityType = _stream.readUint8()
	var isOnGround:int = 1
	if _stream.length() > 0:
		isOnGround = _stream.readInt8()
	var entityType:String = EntityDef.idmoduledefs[uentityType].name
	# Dbg.DEBUG_MSG("KBEngine::Client_onEntityEnterWorld: " + entityType + "(" + str(_eid) + "), spaceID(" + KBEngineApp.app.spaceID + ")!")
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		var entityMessage:MemoryStream = self.m_bufferedCreateEntityMessages.get(_eid)
		if not entityMessage:
			Dbg.ERROR_MSG("KBEngine::Client_onEntityEnterWorld: entity(" + str(_eid) + ") not found!")
			return
		var module:ScriptModule = EntityDef.moduledefs.get(entityType)
		if not module:
			Dbg.ERROR_MSG("KBEngine::Client_onEntityEnterWorld: not found module(" + entityType + ")!")
		var runclass:Script = module.entityScript
		if not runclass:
			Dbg.WARNING_MSG("KBEngine::Client_onEntityEnterWorld: not found entityScript in type" + entityType)
			return
		_entity = CreateEntityByCls(runclass)
		_entity.id = _eid
		_entity.className = entityType
		_entity.onGetCell()
		self.entities[_eid] = _entity
		Client_onUpdatePropertys(entityMessage)
		self.m_bufferedCreateEntityMessages.erase(_eid)
		entityMessage.reclaimObject()
		_entity.isOnGround = isOnGround > 0
		_entity.onDirectionChanged(_entity.direction)
		_entity.onPositionChanged(_entity.position)
		_entity.__init__()
		_entity.attachComponents()
		_entity.inited = true
		_entity.inWorld = true
		_entity.enterWorld()
		if self.m_args.isOnInitCallPropertysSetMethods:
			_entity.callPropertysSetMethods()
	else:
		if not _entity.inWorld:
			# 安全起见， 这里清空一下
			# 如果服务端上使用giveClientTo切换控制权
			# 之前的实体已经进入世界， 切换后的实体也进入世界， 这里可能会残留之前那个实体进入世界的信息
			self.m_entityIDAliasIDList.clear()
			clearEntities(false)
			self.entities[_entity.id] = _entity
			_entity.onGetCell()
			_entity.onDirectionChanged(_entity.direction)
			_entity.onPositionChanged(_entity.position)				
			self.m_entityServerPos = _entity.position
			_entity.isOnGround = isOnGround > 0
			_entity.inWorld = true
			_entity.enterWorld()
			if self.m_args.isOnInitCallPropertysSetMethods:
				_entity.callPropertysSetMethods()

## 服务端使用优化的方式通知一个实体离开了世界(如果实体是当前玩家则玩家离开了space， 如果是其他实体则是其他实体离开了玩家的View)
func Client_onEntityLeaveWorldOptimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	Client_onEntityLeaveWorld(_eid)

## 服务端通知一个实体离开了世界(如果实体是当前玩家则玩家离开了space， 如果是其他实体则是其他实体离开了玩家的View)
func Client_onEntityLeaveWorld(_eid:int)-> void:
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onEntityLeaveWorld: entity(" + str(_eid) + ") not found!")
		return
	if _entity.inWorld:
		_entity.leaveWorld()
	if self.entity_id == _eid:
		clearSpace(false)
		_entity.onLoseCell()
	else:
		if self.m_controlledEntities.has(_entity):
			self.m_controlledEntities.erase(_entity)
			KBEEvent.Event.onLoseControlledEntity.emit(_entity)
		self.entities.erase(_eid)
		_entity.destroy()
		self.m_entityIDAliasIDList.erase(_eid)

## 服务端通知当前玩家进入了一个新的space
func Client_onEntityEnterSpace(_stream:MemoryStream)-> void:
	var _eid:int = _stream.readInt32()
	self.spaceID = _stream.readUint32()
	var isOnGround:int = 1
	if _stream.length() > 0:
		isOnGround = _stream.readInt8()

	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onEntityEnterSpace: entity(" + str(_eid) + ") not found!")
		return
	_entity.isOnGround = isOnGround > 0
	self.m_entityServerPos = _entity.position
	_entity.enterSpace()

## 服务端通知当前玩家离开了space
func Client_onEntityLeaveSpace(_eid:int)-> void:
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onEntityLeaveSpace: entity(" + str(_eid) + ") not found!")
		return
	_entity.leaveSpace()
	clearSpace(false)

## 账号创建返回结果
func Client_onCreateAccountResult(_stream:MemoryStream)-> void:
	var retcode:int = _stream.readUint16()
	var datas:PackedByteArray = _stream.readBlob()
	KBEEvent.Event.onCreateAccountResult.emit(retcode, datas)
	if retcode != 0:
		Dbg.WARNING_MSG("KBEngine::Client_onCreateAccountResult: " + username + " create is failed! code=" + str(retcode) + "(" + serverErr(retcode)+ ")!")
		return
	Dbg.DEBUG_MSG("KBEngine::Client_onCreateAccountResult: " + username + " create is successfully!")

## 告诉客户端：你当前负责（或取消）控制谁的位移同步
func Client_onControlEntity(_eid:int, _isControlled:int)-> void:
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onControlEntity: entity(" + str(_eid) + ") not found!")
		return
	var isCont:bool = _isControlled != 0
	if isCont:
		# 如果被控制者是玩家自己，那表示玩家自己被其它人控制了
		# 所以玩家自己不应该进入这个被控制列表
		var playerEntity:Entity = player()
		if playerEntity:
			if playerEntity.id != _entity.id:
				self.m_controlledEntities.append(_entity)
		else:
			Dbg.ERROR_MSG("KBEngine::Client_onControlEntity: player entity is null!")
	else:
		self.m_controlledEntities.erase(_entity)
	_entity.isControlled = isCont
	_entity.onControlled(isCont)
	KBEEvent.Event.onControlled.emit(_entity, isCont)

## 更新当前玩家的位置与朝向到服务端， 可以通过开关_syncPlayerMS关闭这个机制
func updatePlayerToServer()-> void:
	if self.m_updatePlayerToServerPeroid <= 0.01 or self.spaceID == 0:  # TODO 为何这里是小于0.01，感觉逻辑有误
		return
	var now:int = Time.get_ticks_msec()
	var span:int = now - self.m_lastUpdateToServerTime
	if span < self.m_updatePlayerToServerPeroid:
		return
	var playerEntity:Entity = player()
	if playerEntity == null or playerEntity.inWorld == false or playerEntity.isControlled:
		return

	self.m_lastUpdateToServerTime = now - (span - self.m_updatePlayerToServerPeroid)
	var position:Vector3 = playerEntity.position
	var direction:Vector3 = playerEntity.direction
	var posHasChanged:bool = playerEntity.entityLastLocalPos.distance_to(position) > 0.001
	var dirHasChanged:bool = playerEntity.entityLastLocalDir.distance_to(direction) > 0.001

	if posHasChanged or dirHasChanged:
		playerEntity.entityLastLocalPos = position
		playerEntity.entityLastLocalDir = direction
		var bundle:Bundle = ObjectPool.createObject(Bundle)
		bundle.newMessage(Messages.messages["Baseapp_onUpdateDataFromClient"])
		bundle.writeFloat(position.x)
		bundle.writeFloat(position.y)
		bundle.writeFloat(position.z)
		var x:float = direction.x / 360.0 * (PI * 2)
		var y:float = direction.y / 360.0 * (PI * 2)
		var z:float = direction.z / 360.0 * (PI * 2)
		# 根据弧度转角度公式会出现负数
		# unity会自动转化到0~360度之间，这里需要做一个还原
		# TODO:Godot这边可以考虑使用Vector3.angle_to节省性能
		if x - PI > 0.0:
			x -= PI * 2
		if y - PI > 0.0:
			y -= PI * 2
		if z - PI > 0.0:
			z -= PI * 2
		bundle.writeFloat(x)
		bundle.writeFloat(y)
		bundle.writeFloat(z)
		bundle.writeUint8(1 if playerEntity.isOnGround else 0)
		bundle.writeUint32(self.spaceID)
		bundle.send(self.m_networkInterface)

	# 开始同步所有被控制了的entity的位置
	for i:int in range(self.m_controlledEntities.size()):
		var _entity = self.m_controlledEntities[i]
		position = _entity.position
		direction = _entity.direction
		posHasChanged = _entity.entityLastLocalPos.direction_to(position) > 0.001
		dirHasChanged = _entity.entityLastLocalDir.direction_to(direction) > 0.001
		if posHasChanged or dirHasChanged:
			_entity.entityLastLocalPos = position
			_entity.entityLastLocalDir = direction
			var bundle:Bundle = ObjectPool.createObject(Bundle)
			bundle.newMessage(Messages.messages["Baseapp_onUpdateDataFromClientForControlledEntity"])
			bundle.writeInt32(_entity.id)
			bundle.writeFloat(position.x)
			bundle.writeFloat(position.y)
			bundle.writeFloat(position.z)
			var x:float = direction.x / 360.0 * (PI * 2)
			var y:float = direction.y / 360.0 * (PI * 2)
			var z:float = direction.z / 360.0 * (PI * 2)
			# 根据弧度转角度公式会出现负数
			# unity会自动转化到0~360度之间，这里需要做一个还原
			if x - PI > 0.0:
				x -= PI * 2
			if y - PI > 0.0:
				y -= PI * 2
			if z - PI > 0.0:
				z -= PI * 2
			bundle.writeFloat(x)
			bundle.writeFloat(y)
			bundle.writeFloat(z)
			bundle.writeUint8(1 if _entity.isOnGround else 0)
			bundle.writeUint32(self.spaceID)
			bundle.send(self.m_networkInterface)

## 当前space添加了关于几何等信息的映射资源
## 客户端可以通过这个资源信息来加载对应的场景
func addSpaceGeometryMapping(_uspaceID:int, _respath:String)-> void:
	Dbg.DEBUG_MSG("KBEngine::addSpaceGeometryMapping: spaceID(" + str(_uspaceID) + "), respath(" + _respath + ")!")
	self.isLoadedGeometry = true
	self.spaceID = _uspaceID
	self.spaceResPath = _respath
	KBEEvent.Event.addSpaceGeometryMapping.emit(self.spaceResPath)

func clearSpace(_isall:bool)-> void:
	self.m_entityIDAliasIDList.clear()
	self.m_spacedatas.clear()
	clearEntities(_isall)
	self.isLoadedGeometry = false
	self.spaceID = 0

func clearEntities(_isall:bool)-> void:
	self.m_controlledEntities.clear()
	if not _isall:
		var playerEntity:Entity = player()
		for _eid:int in self.entities.keys(): 
			if _eid == playerEntity.id:
				continue
			var _entity:Entity = self.entities[_eid]
			if _entity.inWorld:
				_entity.leaveWorld()
			_entity.destroy()
		self.entities.clear()
		self.entities[playerEntity.id] = playerEntity
	else:
		for _eid:int in self.entities.keys(): 
			var _entity:Entity = self.entities[_eid]
			if _entity.inWorld:
				_entity.leaveWorld()
			_entity.destroy()
		self.entities.clear()

## 服务端初始化客户端的spacedata， spacedata请参考API
func Client_initSpaceData(_stream:MemoryStream)-> void:
	clearSpace(false)
	self.spaceID = _stream.readUint32()
	while _stream.length() > 0:
		var key:String = _stream.readString()
		var val:String = _stream.readString()
		Client_setSpaceData(self.spaceID, key, val)
	Dbg.DEBUG_MSG("KBEngine::Client_initSpaceData: spaceID({0}), size({1})!".format([self.spaceID, self.m_spacedatas.size()]))

## 服务端设置客户端的spacedata， spacedata请参考API
func Client_setSpaceData(_spaceID:int, _key:String, _value:String)-> void:
	Dbg.DEBUG_MSG("KBEngine::Client_setSpaceData: spaceID(" + str(_spaceID) + "), key(" + _key + "), value(" + _value + ")!")
	self.m_spacedatas[_key] = _value
	if _key == "_mapping":
		addSpaceGeometryMapping(_spaceID, _value)
		KBEEvent.Event.onSetSpaceData.emit(_spaceID, _key, _value)

## 服务端删除客户端的spacedata， spacedata请参考API
func Client_delSpaceData(_spaceID:int, _key:String)-> void:
	Dbg.DEBUG_MSG("KBEngine::Client_delSpaceData: spaceID(" + str(_spaceID) + "), key(" + _key + ")")
	self.m_spacedatas.erase(_key)
	KBEEvent.Event.onDelSpaceData.emit(_spaceID, _key)

func getSpaceData(_key:String)-> String:
	return self.m_spacedatas.get(_key, "")


## 服务端通知强制销毁一个实体
func Client_onEntityDestroyed(_eid:int)-> void:
	Dbg.DEBUG_MSG("KBEngine::Client_onEntityDestroyed: entity(%s)" % _eid)
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onEntityDestroyed: entity(%s) not found!" % _eid)
		return
	if _entity.inWorld:
		if self.entity_id == _eid:
			clearSpace(false)
		_entity.leaveWorld()
	if self.m_controlledEntities.has(_entity):
		self.m_controlledEntities.erase(_entity)
		KBEEvent.Event.onLoseControlledEntity.emit(_entity)
	self.entities.erase(_eid)
	_entity.destroy()

## 服务端更新玩家的基础位置， 客户端以这个基础位置加上便宜值计算出玩家周围实体的坐标
func Client_onUpdateBasePos(_x:float, _y:float, _z:float)-> void:
	self.m_entityServerPos = Vector3(_x, _y, _z)
	var playerEntity:Entity = player()
	if playerEntity and playerEntity.isControlled:
		playerEntity.position =self.m_entityServerPos
		KBEEvent.Event.updatePosition.emit(playerEntity)
		playerEntity.onUpdateVolatileData()

func Client_onUpdateBasePosXZ(_x:float, _z:float)-> void:
	self.m_entityServerPos.x = _x
	self.m_entityServerPos.z = _z
	var playerEntity:Entity = player()
	if playerEntity and playerEntity.isControlled:
		playerEntity.position.x = _x
		playerEntity.position.z = _z
		KBEEvent.Event.updatePosition.emit(playerEntity)
		playerEntity.onUpdateVolatileData()

func Client_onUpdateBaseDir(_stream:MemoryStream)-> void:
	var yaw:float = _stream.readFloat() * 360 / (PI * 2)
	var pitch:float = _stream.readFloat() * 360 / (PI * 2)
	var roll:float = _stream.readFloat() * 360 / (PI * 2)
	var playerEntity:Entity = player()
	if playerEntity and playerEntity.isControlled:
		playerEntity.direction = Vector3(roll, pitch, yaw)
		KBEEvent.Event.set_direction.emit(playerEntity)
		playerEntity.onUpdateVolatileData()

func Client_onUpdateData(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var _entity:Entity = self.entities.get(_eid)
	# TODO 这里有点奇怪，为什么更新数据的时候只判断是否存在就return了
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onUpdateData: entity(" + str(_eid) + ") not found!")
		return

## 服务端强制设置了玩家的坐标 
## 例如：在服务端使用avatar.position=(0,0,0), 或者玩家位置与速度异常时会强制拉回到一个位置
func Client_onSetEntityPosAndDir(_stream:MemoryStream)-> void:
	var _eid:int = _stream.readInt32()
	var _entity:Entity = self.entities.get(_eid)
	if not _entity:
		Dbg.ERROR_MSG("KBEngine::Client_onSetEntityPosAndDir: entity(" + str(_eid) + ") not found!")
		return
	var old_position:Vector3 = _entity.position
	var old_direction:Vector3 = _entity.direction
	_entity.position.x = _stream.readFloat()
	_entity.position.y = _stream.readFloat()
	_entity.position.z = _stream.readFloat()
	_entity.direction.x = _stream.readFloat()
	_entity.direction.y = _stream.readFloat()
	_entity.direction.z = _stream.readFloat()
	_entity.entityLastLocalPos = _entity.position
	_entity.entityLastLocalDir = _entity.direction
	_entity.onDirectionChanged(old_direction)
	_entity.onPositionChanged(old_position)

func Client_onUpdateData_ypr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, p, r, -1, false)

func Client_onUpdateData_yp(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, p, KBE_FLT_MAX, -1, false)

func Client_onUpdateData_yr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, KBE_FLT_MAX, r, -1, false)

func Client_onUpdateData_pr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, p, r, -1, false)

func Client_onUpdateData_y(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, KBE_FLT_MAX, KBE_FLT_MAX, -1, false)

func Client_onUpdateData_p(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, p, KBE_FLT_MAX, -1, false)

func Client_onUpdateData_r(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, r, -1, false)

func Client_onUpdateData_xz(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, 1, false)


func Client_onUpdateData_xz_ypr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, y, p, r, 1, false)

func Client_onUpdateData_xz_yp(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, y, p, KBE_FLT_MAX, 1, false)

func Client_onUpdateData_xz_yr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, y, KBE_FLT_MAX, r, 1, false)

func Client_onUpdateData_xz_pr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, KBE_FLT_MAX, p, r, 1, false)

func Client_onUpdateData_xz_y(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var yaw:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, yaw, KBE_FLT_MAX, KBE_FLT_MAX, 1, false)

func Client_onUpdateData_xz_p(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, KBE_FLT_MAX, p, KBE_FLT_MAX, 1, false)

func Client_onUpdateData_xz_r(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, KBE_FLT_MAX, z, KBE_FLT_MAX, KBE_FLT_MAX, r, 1, false)

func Client_onUpdateData_xyz(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, 0, false)

func Client_onUpdateData_xyz_ypr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var yaw:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, yaw, p, r, 0, false)

func Client_onUpdateData_xyz_yp(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var yaw:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, yaw, p, KBE_FLT_MAX, 0, false)

func Client_onUpdateData_xyz_yr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var yaw:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, yaw, KBE_FLT_MAX, r, 0, false)

func Client_onUpdateData_xyz_pr(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, KBE_FLT_MAX, p, r, 0, false)

func Client_onUpdateData_xyz_y(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var yaw:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, yaw, KBE_FLT_MAX, KBE_FLT_MAX, 0, false)

func Client_onUpdateData_xyz_p(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var p:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, KBE_FLT_MAX, p, KBE_FLT_MAX, 0, false)

func Client_onUpdateData_xyz_r(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var x:float = _stream.readFloat()
	var y:float = _stream.readFloat()
	var z:float = _stream.readFloat()
	var r:float = _stream.readFloat()
	_updateVolatileData(_eid, x, y, z, KBE_FLT_MAX, KBE_FLT_MAX, r, 0, false)

func Client_onUpdateData_ypr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, p, r, -1, true)

func Client_onUpdateData_yp_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, p, KBE_FLT_MAX, -1, true)

func Client_onUpdateData_yr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, KBE_FLT_MAX, r, -1, true)

func Client_onUpdateData_pr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, p, r, -1, true)

func Client_onUpdateData_y_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var y:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, y, KBE_FLT_MAX, KBE_FLT_MAX, -1, true)

func Client_onUpdateData_p_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, p, KBE_FLT_MAX, -1, true)

func Client_onUpdateData_r_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, r, -1, true)

func Client_onUpdateData_xz_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, 1, true)

func Client_onUpdateData_xz_ypr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, y, p, r, 1, true)

func Client_onUpdateData_xz_yp_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, y, p, KBE_FLT_MAX, 1, true)

func Client_onUpdateData_xz_yr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, y, KBE_FLT_MAX, r, 1, true)

func Client_onUpdateData_xz_pr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, KBE_FLT_MAX, p, r, 1, true)

func Client_onUpdateData_xz_y_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var yaw:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, yaw, KBE_FLT_MAX, KBE_FLT_MAX, 1, true)

func Client_onUpdateData_xz_p_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, KBE_FLT_MAX, p, KBE_FLT_MAX, 1, true)

func Client_onUpdateData_xz_r_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, KBE_FLT_MAX, xz.y, KBE_FLT_MAX, KBE_FLT_MAX, r, 1, true)

func Client_onUpdateData_xyz_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	_updateVolatileData(_eid, xz.x, y, xz.y, KBE_FLT_MAX, KBE_FLT_MAX, KBE_FLT_MAX, 0, true)

func Client_onUpdateData_xyz_ypr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var yaw:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, yaw, p, r, 0, true)

func Client_onUpdateData_xyz_yp_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var yaw:int = _stream.readInt8()
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, yaw, p, KBE_FLT_MAX, 0, true)

func Client_onUpdateData_xyz_yr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var yaw:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, yaw, KBE_FLT_MAX, r, 0, true)

func Client_onUpdateData_xyz_pr_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var p:int = _stream.readInt8()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, KBE_FLT_MAX, p, r, 0, true)

func Client_onUpdateData_xyz_y_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var yaw:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, yaw, KBE_FLT_MAX, KBE_FLT_MAX, 0, true)

func Client_onUpdateData_xyz_p_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var p:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, KBE_FLT_MAX, p, KBE_FLT_MAX, 0, true)

func Client_onUpdateData_xyz_r_optimized(_stream:MemoryStream)-> void:
	var _eid:int = getViewEntityIDFromStream(_stream)
	var xz:Vector2  = _stream.readPackXZ()
	var y:float = _stream.readPackY()
	var r:int = _stream.readInt8()
	_updateVolatileData(_eid, xz.x, y, xz.y, KBE_FLT_MAX, KBE_FLT_MAX, r, 0, true)

func _updateVolatileData(_entityID, _x:float, _y:float, _z:float, _yaw:float, _pitch:float, _roll:float, _isOnGround:int, _isOptimized:bool)-> void:
	var _entity:Entity = self.entities.get(_entityID)
	if not _entity:
		# 如果为0且客户端上一步是重登陆或者重连操作并且服务端entity在断线期间一直处于在线状态
		# 则可以忽略这个错误, 因为cellapp可能一直在向baseapp发送同步消息， 当客户端重连上时未等
		# 服务端初始化步骤开始则收到同步信息, 此时这里就会出错。
		Dbg.ERROR_MSG("KBEngine::_updateVolatileData: entity(" + str(_entityID) + ") not found!")
		return
	# 小于0不设置
	if _isOnGround >= 0:
		_entity.isOnGround = (_isOnGround > 0)
	var changeDirection:bool = false

	if is_finite(_roll):  # 判定是否为有限值，即不是 @GDScript.NAN、正无穷大或负无穷大。另见 is_inf() 和 is_nan()。
		changeDirection = true
		_entity.direction.x = (KBETools.int82angle(_roll, false) if _isOptimized else _roll) * 360 / (PI * 2)
	if is_finite(_pitch):
		changeDirection = true
		_entity.direction.y = (KBETools.int82angle(_pitch, false) if _isOptimized else _pitch) * 360 / (PI * 2)
	if is_finite(_yaw):
		changeDirection = true
		_entity.direction.z = (KBETools.int82angle(_yaw, false) if _isOptimized else _yaw) * 360 / (PI * 2)
	var done:bool = false
	if changeDirection:
		KBEEvent.Event.set_direction.emit(_entity)
		done = true

	var positionChanged:bool = is_finite(_x) or is_finite(_y) or is_finite(_z)
	if not is_finite(_x):
		_x = 0.0 if _isOptimized else _entity.position.x
	if not is_finite(_y):
		_y = 0.0 if _isOptimized else _entity.position.y
	if not is_finite(_z):
		_z = 0.0 if _isOptimized else _entity.position.z
	if positionChanged:
		var pos:Vector3 = Vector3(_x + self.m_entityServerPos.x, _y + self.m_entityServerPos.y, _z + self.m_entityServerPos.z) if _isOptimized else Vector3(_x, _y, _z)

		_entity.position = pos
		done = true
		KBEEvent.Event.updatePosition.emit(_entity)
	if done:
		_entity.onUpdateVolatileData()

## 服务端通知流数据下载开始
## 请参考API手册关于onStreamDataStarted
func Client_onStreamDataStarted(_id:int, _datasize:int, _descr:String)-> void:
	KBEEvent.Event.onStreamDataStarted.emit(_id, _datasize, _descr)

func Client_onStreamDataRecv(_stream:MemoryStream)-> void:
	var resID:int = _stream.readInt16()
	var _datas:PackedByteArray = _stream.readBlob()
	KBEEvent.Event.onStreamDataRecv.emit(resID, _datas)

func Client_onStreamDataCompleted(_id:int)-> void:
	KBEEvent.Event.onStreamDataCompleted.emit(_id)
"""


class KBEngineArgs(CodeTemplate):
	m_Path = "KBEngineArgs.gd"
	m_Code = """class_name KBEngineArgs

# 登录ip和端口
var ip:String = "127.0.0.1"
var port:int = 20013

# 客户端类型
# Reference: http://www.kbengine.org/docs/programming/clientsdkprogramming.html, client types
var clientType:KBEngine.CLIENT_TYPE = KBEngine.CLIENT_TYPE.CLIENT_TYPE_MINI

# 加密通信类型
var networkEncryptType:KBEngine.NETWORK_ENCRYPT_TYPE = KBEngine.NETWORK_ENCRYPT_TYPE.ENCRYPT_TYPE_NONE

# Allow synchronization role position information to the server
# 是否开启自动同步玩家信息到服务端，信息包括位置与方向，毫秒
# 非高实时类游戏不需要开放这个选项
var syncPlayerMS:int = 100

# 是否使用别名机制
# 这个参数的选择必须与kbengine_defs.xml::cellapp/aliasEntityID的参数保持一致
var useAliasEntityID:bool = true

# 在Entity初始化时是否触发属性的set_*事件(callPropertysSetMethods)
var isOnInitCallPropertysSetMethods:bool = true

# 发送缓冲大小
var TCP_SEND_BUFFER_MAX:int = KBEngine.PACKET_MAX_SIZE_TCP
var UDP_SEND_BUFFER_MAX:int = 128

# 接收缓冲区大小
var TCP_RECV_BUFFER_MAX:int = KBEngine.PACKET_MAX_SIZE_TCP
var UDP_RECV_BUFFER_MAX:int = 128

# 是否多线程启动(TODO: 尚未实现多线程)
# var isMultiThreads:bool = false
# 只在多线程模式启用
# 线程主循环处理频率
var threadUpdateHZ:int = 10
# 强制禁用UDP通讯
var forceDisableUDP:bool = false
# 心跳频率（tick数）
var serverHeartbeatTick:int = 15

func getTCPRecvBufferSize()-> int:
	return TCP_RECV_BUFFER_MAX

func getTCPSendBufferSize()-> int:
	return TCP_SEND_BUFFER_MAX

func getUDPRecvBufferSize()-> int:
	return UDP_RECV_BUFFER_MAX

func getUDPSendBufferSize()-> int:
	return UDP_SEND_BUFFER_MAX
"""


class KBETools(CodeTemplate):
	m_Path = "KBETools.gd"
	m_Code = """class_name KBETools

static var reg:RegEx = RegEx.new()

static func is_subclass_of(_cls: Script, _base_script: Script) -> bool:
	var b : Script = _cls
	while b:
		if b == _base_script:
			return true
		b = b.get_base_script()
	return false

#region 数据格式转换
static func utf8ArrayToString(_bytes:PackedByteArray) -> String:
	if _bytes is PackedByteArray:
		return _bytes.get_string_from_utf8()
	else:
		Dbg.ERROR_MSG("utf8ArrayToString报错：%s不是utf8字节流" % _bytes)
		return ""

static func stringToUTF8Bytes(_str:String) -> PackedByteArray:
	return _str.to_utf8_buffer()

#endregion

static func IsIpAddress(_ip: String) -> bool:
	reg.compile(r"^((?:(?:25[0-5]|2[0-4]\d|((1\d{2})|([1-9]?\d)))\.){3}(?:25[0-5]|2[0-4]\d|((1\d{2})|([1-9]?\d))))$")
	return reg.search(_ip) != null

static func validEmail(_strEmail:String) -> bool:
	reg.compile(r"^([\w-\.]+)@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.)|(([\w-]+\.)+))([a-zA-Z]{2,4}|[0-9]{1,3})(\]?)$")
	return reg.search(_strEmail) != null

static func int82angle(_angle:float, _half:bool)-> float:
	var halfv:float = 128.0
	if _half:
		halfv = 254.0
	halfv = _angle * PI / halfv
	return halfv

static func almostEqual(_f1:float, _f2:float, _epsilon:float) -> bool:
	return abs(_f1 - _f2) < _epsilon

static func isNumeric(_v) -> bool:
	return _v is int or _v is float or _v is bool
"""


class MemoryStream(CodeTemplate):
	m_Path = "MemoryStream.gd"
	m_Code = """class_name MemoryStream extends RecyclableObject
## 二进制数据流模块
## 能够将一些基本类型序列化(writeXXX)成二进制流
## 同时也提供了反序列化(readXXX)等操作

class PackFloatXType:
	var fv:float
	var uv:int
	var iv:int

var buffer:PackedByteArray
var rpos:int
var wpos:int

func setBuffer(_buffer:PackedByteArray)-> PackedByteArray:
	var outBuf:PackedByteArray = self.buffer
	self.buffer = _buffer
	return outBuf

func swap(_stream:MemoryStream)-> void:
	var t_rpos:int = self.rpos
	var t_wpos:int = self.wpos
	self.rpos = _stream.rpos
	self.wpos = _stream.wpos
	_stream.rpos = t_rpos
	_stream.wpos = t_wpos
	self.buffer = _stream.setBuffer(self.buffer)

func data()-> PackedByteArray:
	return self.buffer

# TODO 这里有问题，用对象池创建
func _init(_size_or_buffer=KBEngine.PACKET_MAX_SIZE_TCP):
	self.rpos = 0
	self.wpos = 0
	self.buffer = self.creatBuffer(_size_or_buffer)

#region 读写基本类型

func readInt8()-> int:
	var _bufVal:int = self.buffer.decode_s8(self.rpos)
	self.rpos += 1
	return _bufVal

func readInt16()-> int:
	var _bufVal:int = self.buffer.decode_s16(self.rpos)
	self.rpos += 2
	return _bufVal

func readInt32()-> int:
	var _bufVal:int = self.buffer.decode_s32(self.rpos)
	self.rpos += 4
	return _bufVal

func readInt64()-> int:
	var _bufVal:int = self.buffer.decode_s64(self.rpos)
	self.rpos += 8
	return _bufVal

func readUint8()-> int:
	var _bufVal:int = self.buffer.decode_u8(self.rpos)
	self.rpos += 1
	return _bufVal

func readUint16()-> int:
	var _bufVal:int = self.buffer.decode_u16(self.rpos)
	self.rpos += 2
	return _bufVal

func readUint32()-> int:
	var _bufVal:int = self.buffer.decode_u32(self.rpos)
	self.rpos += 4
	return _bufVal

func readUint64()-> int:
	var _bufVal:int = self.buffer.decode_u64(self.rpos)
	self.rpos += 8
	return _bufVal

func readFloat()-> float:
	var _bufVal:float = self.buffer.decode_float(self.rpos)
	self.rpos += 4
	return _bufVal

func readDouble()-> float:
	var _bufVal:float = self.buffer.decode_double(self.rpos)
	self.rpos += 8
	return _bufVal

func readString()-> String: # TODO 可能有索引问题
	var _buf:PackedByteArray = self.buffer.slice(self.rpos)
	var _idx:int = _buf.find(0)
	_idx = _buf.size() if _idx < 0 else _idx + 1
	self.rpos += _idx
	return _buf.slice(0, _idx).get_string_from_utf8()

func readUnicode()-> String:
	return readBlob().get_string_from_utf8()

func readBlob()-> PackedByteArray:
	var _size:int = self.readUint32()
	var _buf:PackedByteArray = self.buffer.slice(self.rpos, self.rpos + _size)
	self.rpos += _size
	return _buf

func readStream():
	var _buf:PackedByteArray = self.buffer.slice(self.rpos, self.buffer.size())
	self.rpos = self.buffer.size()
	return MemoryStream.new(_buf)

func readEntitycall()-> PackedByteArray:
	readUint64()
	readInt32()
	readUint16()
	readUint16()
	return PackedByteArray()

func readVector2()-> Vector2:
	var x:float = readFloat()
	var y:float = readFloat()
	return Vector2(x, y)

func readVector3()-> Vector3:
	var x:float = readFloat()
	var y:float = readFloat()
	var z:float = readFloat()
	return Vector3(x, y, z)

func readVector4()-> Vector4:
	var x:float = readFloat()
	var y:float = readFloat()
	var z:float = readFloat()
	var w:float = readFloat()
	return Vector4(x, y, z, w)

func readPython()-> PackedByteArray:
	return readBlob()

func readPackXZ()-> Vector2:
	var _xPackData:PackFloatXType = PackFloatXType.new()
	var _zPackData:PackFloatXType = PackFloatXType.new()
	var _v1:int = self.readUint8()
	var _v2:int = self.readUint8()
	var _v3:int = self.readUint8()
	var _data:int = 0

	_data |= (_v1 << 16)
	_data |= (_v2 << 8)
	_data |= _v3

	_xPackData.fv = 0.0
	_zPackData.fv = 0.0

	_xPackData.uv = 0x40000000
	_zPackData.uv = 0x40000000

	_xPackData.uv |= (_data & 0x7ff000) << 3
	_zPackData.uv |= (_data & 0x0007ff) << 15

	_xPackData.fv -= 2.0
	_zPackData.fv -= 2.0

	_xPackData.uv |= (_data & 0x800000) << 8
	_zPackData.uv |= (_data & 0x000800) << 20
	return Vector2(_xPackData.fv, _zPackData.fv)

func readPackY()-> float:
	var _v:int = self.readUint16()
	var _yPackData:PackFloatXType = PackFloatXType.new()
	_yPackData.uv = 0x40000000
	_yPackData.uv |= (_v & 0x7fff) << 12
	_yPackData.fv -= 2.0
	_yPackData.uv |= (_v & 0x8000) << 16
	return _yPackData.fv

#---------------------------------------------------------------------------------
# TODO 可以优化性能
func writeInt8(_v:int)-> void:
	if self.space() <= 0:
		self.buffer.append(_v)
	else:
		self.buffer.encode_s8(self.wpos, _v)
	self.wpos += 1

func writeInt16(_v:int)-> void:
	self.writeInt8(_v & 0xff)
	self.writeInt8(_v >> 8 & 0xff)

func writeInt32(_v:int)-> void:
	for _i:int in range(4):
		self.writeInt8(_v >> _i * 8 & 0xff)

func writeInt64(_v:int)-> void:
	for _i:int in range(8):
		self.writeInt8(_v >> _i * 8 & 0xff)

func writeUint8(_v:int)-> void:
	if self.space() <= 0:
		self.buffer.append(_v)
	else:
		self.buffer.encode_u8(self.wpos, _v)
	self.wpos += 1

func writeUint16(_v:int)-> void:
	self.writeUint8(_v & 0xff)
	self.writeUint8(_v >> 8 & 0xff)

func writeUint32(_v:int)-> void:
	for _i:int in range(4):
		self.writeUint8(_v >> _i * 8 & 0xff)

func writeUint64(_v:int)-> void:
	for _i:int in range(8):
		self.writeUint8(_v >> _i * 8 & 0xff)

func writeFloat(_v:float)-> void:
	var _byteSize:int = 4
	if self.space() < _byteSize:
		self.buffer.append_array(self.creatBuffer(_byteSize - self.space()))
	self.buffer.encode_float(self.wpos, _v)
	self.wpos += _byteSize

func writeDouble(_v:float)-> void:
	var _byteSize:int = 8
	if self.space() < _byteSize:
		self.buffer.append_array(self.creatBuffer(_byteSize - self.space()))
	self.buffer.encode_double(self.wpos, _v)
	self.wpos += _byteSize

func writeBlob(_v:PackedByteArray)-> void:
	var _size:int = _v.size()
	self.writeUint32(_size)
	self.resizeForWrite()
	self.buffer.append_array(_v)
	self.wpos += _size

func writeString(_str:String)-> void:
	var _buffer:PackedByteArray = _str.to_utf8_buffer()
	_buffer.append(0)
	self.resizeForWrite()
	self.buffer.append_array(_buffer)
	self.wpos += _buffer.size()

func writeVector2(_v:Vector2)-> void:
	writeFloat(_v.x)
	writeFloat(_v.y)

func writeVector3(_v:Vector3)-> void:
	writeFloat(_v.x)
	writeFloat(_v.y)
	writeFloat(_v.z)

func writeVector4(_v:Vector4)-> void:
	writeFloat(_v.x)
	writeFloat(_v.y)
	writeFloat(_v.z)
	writeFloat(_v.w)

func writeEntitycall(_v:PackedByteArray)-> void:
	var cid:int = 0
	var id:int = 0
	var type:int = 0
	var utype:int = 0
	writeUint64(cid)
	writeInt32(id)
	writeUint16(type)
	writeUint16(utype)

#---------------------------------------------------------------------------------
# endregion

func overWriteBuffer(_datas:PackedByteArray, _offset:int, _startIndex:int, _size:int)-> void:
	## print_debug("offset[" + str(_offset) + "]startIndex[" + str(_startIndex) +"]size[" + str(_size) + "]", _datas)
	var _buffer:PackedByteArray = _datas.slice(_offset, _offset + _size)
	if _startIndex + _size >= self.buffer.size():
		self.buffer = self.buffer.slice(0, _startIndex) + _buffer
	else:
		self.buffer = self.buffer.slice(0, _startIndex) + _buffer + self.buffer.slice(_startIndex + _size, self.buffer.size())

func append(_datas:PackedByteArray, _offset:int, _size:int)-> void:
	self.overWriteBuffer(_datas, _offset, self.wpos, _size)
	self.wpos += _size

#---------------------------------------------------------------------------------
func readSkip(_v:int)-> void:
	rpos += _v

#---------------------------------------------------------------------------------
func space()-> int:
	return self.buffer.size() - self.wpos

func creatBuffer(_num:int)-> PackedByteArray:
	var _buffer:PackedByteArray = PackedByteArray()
	if _num > 0:
		_buffer.resize(_num)
	return _buffer

func resizeForWrite()-> void:
	self.buffer.resize(self.wpos)

func length()-> int:
	return self.wpos - self.rpos

func readEOF()-> bool:
	return self.buffer.size() - self.rpos <= 0

func done()-> void:
	self.rpos = self.wpos

func getbuffer()-> PackedByteArray:
	return self.buffer.slice(self.rpos, self.wpos)

func size()-> int:
	return self.wpos - self.rpos

func clear()-> void:
	self.rpos = 0
	self.wpos = 0
	if self.buffer.size() > KBEngine.PACKET_MAX_SIZE:
		self.buffer.resize(KBEngine.PACKET_MAX_SIZE)

func toString()-> String:
	var s:String = ""
	var ii:int = 0
	var buf:PackedByteArray = getbuffer()
	for i:int in range(buf.size()):
		ii += 1
		if ii >= 200:
			s = ""
			ii = 0
		s += char(buf[i])
		s += " "
	return s

func reclaimObject()-> void: # TODO 对象池回收
	self.clear()
	ObjectPool.reclaimObject(self)
"""


class MessageReaderBase(CodeTemplate):
	m_Path = "MessageReaderBase.gd"
	m_Code = """@abstract
class_name MessageReaderBase

@abstract func process(_datas:PackedByteArray, _offset:int, _length:int)-> void
"""


class MessageReaderTCP(CodeTemplate):
	m_Path = "MessageReaderTCP.gd"
	m_Code = """class_name MessageReaderTCP extends MessageReaderBase

enum READ_STATE
{
	# 消息ID
	READ_STATE_MSGID = 0,
	# 消息的长度65535以内
	READ_STATE_MSGLEN = 1,
	# 当上面的消息长度都无法到达要求时使用扩展长度
	# uint32
	READ_STATE_MSGLEN_EX = 2,
	# 消息的内容
	READ_STATE_BODY = 3
}

var msgid:int = 0
var msglen:int = 0
var expectSize:int = 2
var state:READ_STATE = READ_STATE.READ_STATE_MSGID
var stream:MemoryStream = ObjectPool.createObject(MemoryStream)


func process(_datas:PackedByteArray, _offset:int, _length:int)-> void:
	## print_debug("offest[" + str(_offset) + "]length[" + str(_length) +"]", _datas)
	var totallen:int = _offset
	while _length > 0 and self.expectSize > 0:
		if self.state == READ_STATE.READ_STATE_MSGID:
			if _length >= self.expectSize:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, self.expectSize)
				## print_debug("1111 [[", self.stream.buffer)
				totallen += self.expectSize
				self.stream.wpos += self.expectSize
				_length -= self.expectSize
				self.msgid = self.stream.readUint16()
				self.stream.clear()
				var msg:Messages.Message = Messages.clientMessages[self.msgid]
				if msg.msglen == -1:
					self.state = READ_STATE.READ_STATE_MSGLEN
					self.expectSize = 2
				elif msg.msglen == 0:
					# 如果是0个参数的消息，那么没有后续内容可读了，处理本条消息并且直接跳到下一条消息
					## print_debug("1666 msgid[%d]" % self.msgid)
					msg.handleMessage(self.stream)
					self.state = READ_STATE.READ_STATE_MSGID
					self.expectSize = 2
				else:
					self.expectSize = msg.msglen
					self.state = READ_STATE.READ_STATE_BODY
			else:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, _length)
				## print_debug("2222 [[", self.stream.buffer)
				self.stream.wpos += _length
				self.expectSize -= _length
				break
		elif self.state == READ_STATE.READ_STATE_MSGLEN:
			if _length >= self.expectSize:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, self.expectSize)
				## print_debug("2244 [[", self.stream.buffer)
				totallen += self.expectSize
				self.stream.wpos += self.expectSize
				_length -= self.expectSize
				self.msglen = self.stream.readUint16()
				self.stream.clear()
				# 长度扩展
				if self.msglen >= 65535:
					self.state = READ_STATE.READ_STATE_MSGLEN_EX
					self.expectSize = 4
				else:
					self.state = READ_STATE.READ_STATE_BODY
					self.expectSize = self.msglen
			else:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, _length)
				## print_debug("3333 [[", self.stream.buffer)
				self.stream.wpos += _length
				self.expectSize -= _length
				break
		elif self.state == READ_STATE.READ_STATE_MSGLEN_EX:
			if _length >= self.expectSize:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, self.expectSize)
				## print_debug("4444 [[", self.stream.buffer)
				totallen += self.expectSize
				self.stream.wpos += self.expectSize
				_length -= self.expectSize
				self.expectSize = self.stream.readUint32()
				self.stream.clear()
				self.state = READ_STATE.READ_STATE_BODY
			else:
				self.stream.overWriteBuffer(_datas, totallen, self.stream.wpos, _length)
				## print_debug("5555 [[", self.stream.buffer)
				self.stream.wpos += _length
				self.expectSize -= _length
				break
		elif self.state == READ_STATE.READ_STATE_BODY:
			if _length >= self.expectSize:
				self.stream.append(_datas, totallen, self.expectSize)
				totallen += self.expectSize
				_length -= self.expectSize
				var msg:Messages.Message = Messages.clientMessages[self.msgid]
				## print_debug("6666 msgid[%d]" % self.msgid, self.stream.getbuffer())
				msg.handleMessage(self.stream)
				self.stream.clear()
				self.state = READ_STATE.READ_STATE_MSGID
				self.expectSize = 2
			else:
				self.stream.append(_datas, totallen, _length)
				self.expectSize -= _length
				break
"""


class Messages(CodeTemplate):
	m_Path = "Messages.gd"
	m_Code = """class_name Messages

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
"""


class Method(CodeTemplate):
	m_Path = "Method.gd"
	m_Code = """class_name Method
## 实体定义的方法模块
## 抽象出一个def文件中定义的方法，改模块类提供了该方法的相关描述信息
## 例如：方法的参数、方法的id、方法对应脚本的handler

var name:String = ""
var methodUtype:int = 0
var aliasID:int = -1
var args:Array[DataTypes.DATATYPE_BASE]
"""


class NetSocket(CodeTemplate):
	m_Path = "NetSocket.gd"
	m_Code = """@abstract
class_name NetSocket
## 用来封装实现C#中socket对象有关功能
## 注意：导出到安卓时，在导出项目或使用一键部署之前，请务必在安卓导出预设中，开启 INTERNET 权限。否则，任何类型的网络通信都将被 Android 阻止。

var error:Error
var state: int
var isClose: bool

var onopen: Callable
var onerror: Callable

@abstract func connectHost(_addr:String, _port:int)-> void
@abstract func close(_code:int=1000, _reason:String="")-> void
@abstract func send(_stream:MemoryStream)-> bool
@abstract func isConnected()-> bool
@abstract func process()-> void
"""


class NetSocketTCP(CodeTemplate):
	m_Path = "NetSocketTCP.gd"
	m_Code = """class_name NetSocketTCP extends NetSocket

var socket:StreamPeerTCP

var m_messageReader:MessageReaderTCP
# socket向缓冲区写的起始位置
var m_wpos:int
# 主线程读取数据的起始位置
var m_rpos:int

func _init()-> void:
	self.state = StreamPeerTCP.STATUS_NONE
	self.socket = StreamPeerTCP.new()
	self.m_messageReader = MessageReaderTCP.new()
	self.socket.big_endian = true
	self.isClose = false

func connectHost(_addr:String, _port:int)-> void:
	self.error = self.socket.connect_to_host(_addr, _port)
	#self.socket.set_no_delay(true)

func close(_code:int=1000, _reason:String="")-> void:
	self.socket.disconnect_from_host()
	self.isClose = true

func send(_stream:MemoryStream)-> bool:
	var dataLength:int = _stream.length()
	if dataLength <= 0:
		return true
	elif dataLength <= KBEngine.PACKET_MAX_SIZE_TCP:
		var _buffer:PackedByteArray = _stream.getbuffer()
		var _rst:Array = self.socket.put_partial_data(_buffer)
		var _succ:Error = _rst[0]
		print_rich("[color=olive]send::error[%d]::length[%d][/color]::" % [_succ, _stream.length()], _buffer)
		return _succ==Error.OK
	else:
		# var _buffer:PackedByteArray = _stream.getbuffer()
		# var _rst:Array = self.socket.put_partial_data(_buffer)
		# var _succ:Error = _rst[0]
		# print("是否成功发送::", _succ, "::实际长度::", _rst[1] ,"::", _buffer)
		Dbg.ERROR_MSG("NetSocketTCP::发送超出最大值, length:" + str(dataLength))
		return false

func recv()-> void:
	var _buffer:PackedByteArray
	while not self.isClose and self.socket.get_available_bytes():
		var _rst:Array = self.socket.get_partial_data(KBEngine.PACKET_MAX_SIZE_TCP * 4)
		var _succ:bool = _rst[0] == Error.OK
		_buffer = _rst[1]
		print_rich("[color=teal]recv::error[%d]::length[%d][/color]::" % [_rst[0], _buffer.size()], _buffer)
		if not _succ:
			Dbg.ERROR_MSG("NetSocketTCP::异常的数据包:" + str(_buffer))
			if self.onerror and self.onerror.is_valid():
				self.onerror.call()
			break
		self.m_messageReader.process(_buffer, 0, _buffer.size())
		# if self.m_rpos < self.m_wpos:
		# 	self.m_messageReader.process(self.m_buffer, self.m_rpos, self.m_wpos - self.m_rpos)
		# elif self.m_wpos < self.m_rpos:
		# 	self.m_messageReader.process(self.m_buffer, self.m_rpos, self.m_buffer.size() - self.m_rpos)
		# 	self.m_messageReader.process(self.m_buffer, 0, self.m_wpos)
		# else:
		# 	pass # 没有可读数据

func isConnected()-> bool:
	return self.socket.get_status() == StreamPeerTCP.STATUS_CONNECTED

func process()-> void:
	self.error = self.socket.poll()
	var _state = self.socket.get_status()
	if _state == StreamPeerTCP.STATUS_CONNECTED:
		if self.state !=  StreamPeerTCP.STATUS_CONNECTED:
			print("链接成功 ！！！！！！！！！！！！")
			if self.onopen and self.onopen.is_valid():
				self.onopen.call()
		self.recv()
	elif _state == StreamPeerTCP.STATUS_CONNECTING:
		# 继续轮询才能正确关闭。
		pass
	elif _state == StreamPeerTCP.STATUS_ERROR:
		Dbg.ERROR_MSG("WebSocket 已关闭, Error：" + str(self.error))
		if self.onerror and self.onerror.is_valid():
			self.onerror.call()
	else:
		# 未链接状态，也是断开连接后的状态
		pass
	self.state = _state
"""


class NetworkInterfaceBase(CodeTemplate):
	m_Path = "NetworkInterfaceBase.gd"
	m_Code = """@abstract
class_name NetworkInterfaceBase

const UDP_HELLO:String = "62a559f3fa7748bc22f8e0766019d498"
const UDP_HELLO_ACK:String = "1432ad7c829170a76dd31982c3501eca"

var m_socket:NetSocket
var m_filter:EncryptionFilter
var connected:bool = false

var connectIP:String
var connectPort:int
var connectCB:Callable
var userData:Object

func _init()-> void:
	reset()

func OnDestroy()-> void:
	Dbg.DEBUG_MSG("NetworkInterfaceBase::~NetworkInterfaceBase(), destructed!!!")
	reset()

func reset()-> void:
	self.m_filter = null
	self.connected = false
	if self.m_socket != null:
		self.m_socket.close(0)
		self.m_socket = null

func close()-> void:
	if self.m_socket:
		self.m_socket.close(0)
		self.m_socket = null
		KBEEvent.Event.onDisconnected.emit()
	self.m_socket = null
	self.connected = false

func valid()-> bool:
	return self.m_socket and self.m_socket.isConnected()

func connectTo(_ip:String, _port:int, _callback:Callable, _userData:Object)-> void:
	if valid():
		Dbg.ERROR_MSG("Have already connected!")
		return
	if not KBETools.IsIpAddress(_ip):
		Dbg.ERROR_MSG("IpAddress is wrong!")
		return
	self.m_socket = createSocket()
	self.connectIP = _ip
	self.connectPort = _port
	self.userData = _userData
	self.connectCB = _callback

	self.m_socket.onopen = self.onConnectionState
	self.m_socket.onerror = self.close

	Dbg.DEBUG_MSG("connect to " + _ip + ":" + str(_port) + " ...")
	self.connected = false
	asyncConnect(_ip, _port)

func asyncConnect(_addr:String, _port:int)-> void:
	Dbg.DEBUG_MSG("NetworkInterfaceBase::asyncConnect(), will connect to %s:%s ..." % [_addr, _port])
	self.m_socket.connectHost(_addr, _port)

func send(_stream:MemoryStream)-> bool:
	if not valid():
		Dbg.ERROR_MSG("invalid NetSocket!")
		return false
	if self.m_filter:
		return self.m_filter.send(self.m_socket, _stream)
	else:
		return self.m_socket.send(_stream)

func process()-> void:
	if not self.m_socket:
		return
	self.m_socket.process()

func onConnectionState()-> void:
	var success:bool = (self.m_socket.error == Error.OK) and valid()
	if success:
		self.connected = true
	else:
		reset()
		Dbg.ERROR_MSG("NetworkInterfaceBase:_onConnectionState(), connect error! ip: %s:%d, err: %s" % [self.connectIP, str(self.connectPort), self.error])
	KBEEvent.Event.onConnectionState.emit(success)

	if self.connectCB and self.connectCB.is_valid():
		self.connectCB.call(self.connectIP, self.connectPort, success, self.userData)

func fileter()-> EncryptionFilter:
	return self.m_filter

func setFilter(_f:EncryptionFilter)-> void:
	self.m_filter = _f

@abstract func createSocket()-> NetSocket
"""


class NetworkInterfaceKCP(CodeTemplate):
	m_Path = "NetworkInterfaceKCP.gd"
	m_Code = """class_name NetworkInterfaceKCP extends NetworkInterfaceBase

func valid()-> bool:
	return self._socket and self._socket.Connected

func createSocket()-> NetSocket:
	## Security.PrefetchSocketPolicy(ip, 843)
	#var pSocket:NetSocket = NetSocket.new(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp)
	#pSocket.SetSocketOption(System.Net.Sockets.SocketOptionLevel.Socket, SocketOptionName.ReceiveBuffer, KBEngineApp.app.getInitArgs().getTCPRecvBufferSize() * 2)
	#pSocket.SetSocketOption(System.Net.Sockets.SocketOptionLevel.Socket, SocketOptionName.SendBuffer, KBEngineApp.app.getInitArgs().getTCPSendBufferSize() * 2)
	#pSocket.NoDelay = true
	## pSocket.Blocking = false
	#return pSocket
	return NetSocketTCP.new()
"""


class NetworkInterfaceTCP(CodeTemplate):
	m_Path = "NetworkInterfaceTCP.gd"
	m_Code = """class_name NetworkInterfaceTCP extends NetworkInterfaceBase


func createSocket()-> NetSocket:
	## Security.PrefetchSocketPolicy(ip, 843)
	#var pSocket:NetSocket = NetSocket.new(AddressFamily.InterNetwork, SocketType.Stream, ProtocolType.Tcp)
	#pSocket.SetSocketOption(System.Net.Sockets.SocketOptionLevel.Socket, SocketOptionName.ReceiveBuffer, KBEngineApp.app.getInitArgs().getTCPRecvBufferSize() * 2)
	#pSocket.SetSocketOption(System.Net.Sockets.SocketOptionLevel.Socket, SocketOptionName.SendBuffer, KBEngineApp.app.getInitArgs().getTCPSendBufferSize() * 2)
	#pSocket.NoDelay = true
	## pSocket.Blocking = false
	#return pSocket
	return NetSocketTCP.new()


"""


class ObjectPool(CodeTemplate):
	m_Path = "ObjectPool.gd"
	m_Code = """class_name ObjectPool
static var m_objects: Dictionary[String, Array] = {}
static var mutex: Mutex = Mutex.new()



static func createObject(_cls:Script)-> RecyclableObject:
	if not KBETools.is_subclass_of(_cls, RecyclableObject):
		return
	mutex.lock() # 线程锁
	var _clsName:String = _cls.to_string()
	var rst:RecyclableObject
	if m_objects.has(_clsName) and m_objects[_clsName].size() > 0:
		## print_debug("pop" + str(_cls))
		rst = m_objects[_clsName].pop_back()
	else:
		## print_debug("创建" + str(_cls))
		rst = _cls.new()
	mutex.unlock()
	return rst

static func reclaimObject(_item:RecyclableObject)-> void:
	mutex.lock() # 线程锁
	if _item is RecyclableObject:
		## print_debug("回收" + str(_item.get_script()) + "引用计数：" + str(_item.get_reference_count()))
		_item.clear()
		var _clsName:String = _item.get_script().to_string()
		if m_objects.has(_clsName):
			m_objects[_clsName].append(_item)
		else:
			m_objects[_clsName] = [_item]
	elif _item:
		Dbg.WARNING_MSG("对象需要继承RecyclableObject才可回收")
	else:
		Dbg.WARNING_MSG("对象在回收前已被置空")
	mutex.unlock()
"""


class Property(CodeTemplate):
	m_Path = "Property.gd"
	m_Code = """class_name Property
## 抽象出一个entitydef中定义的属性
## 该模块描述了属性的id以及数据类型等信息

enum EntityDataFlags
{
	ED_FLAG_UNKOWN						= 0x00000000, # 未定义
	ED_FLAG_CELL_PUBLIC					= 0x00000001, # 相关所有cell广播
	ED_FLAG_CELL_PRIVATE				= 0x00000002, # 当前cell
	ED_FLAG_ALL_CLIENTS					= 0x00000004, # cell广播与所有客户端
	ED_FLAG_CELL_PUBLIC_AND_OWN			= 0x00000008, # cell广播与自己的客户端
	ED_FLAG_OWN_CLIENT					= 0x00000010, # 当前cell和客户端
	ED_FLAG_BASE_AND_CLIENT				= 0x00000020, # base和客户端
	ED_FLAG_BASE						= 0x00000040, # 当前base
	ED_FLAG_OTHER_CLIENTS				= 0x00000080, # cell广播和其他客户端
}

var name:String = ""
var properUtype:int = 0
var properFlags:int = 0
var aliasID:int = -1
var defaultVal

func _init():
	pass

func isBase()-> bool:
	return self.properFlags == EntityDataFlags.ED_FLAG_BASE_AND_CLIENT \
			or self.properFlags == EntityDataFlags.ED_FLAG_BASE

func isOwnerOnly()-> bool:
	return self.properFlags == EntityDataFlags.ED_FLAG_CELL_PUBLIC_AND_OWN \
		or self.properFlags == EntityDataFlags.ED_FLAG_OWN_CLIENT

func isOtherOnly()-> bool:
	return self.properFlags == EntityDataFlags.ED_FLAG_OTHER_CLIENTS
"""


class RecyclableObject(CodeTemplate):
	m_Path = "RecyclableObject.gd"
	m_Code = """@abstract
class_name RecyclableObject
## 对象池可回收需继承此类

@abstract func clear()-> void
@abstract func reclaimObject()-> void
"""


class ScriptModule(CodeTemplate):
	m_Path = "ScriptModule.gd"
	m_Code = """class_name ScriptModule

var name: String
var usePropertyDescrAlias: bool
var useMethodDescrAlias: bool

var propertys: Dictionary[String, Property] = {}
var idpropertys: Dictionary[int, Property] = {}

var methods: Dictionary[String, Method] = {}
var base_methods: Dictionary[String, Method] = {}
var cell_methods: Dictionary[String, Method] = {}

var idmethods: Dictionary[int, Method] = {}
var idbase_methods: Dictionary[int, Method] = {}
var idcell_methods: Dictionary[int, Method] = {}

var entityScript: Script = null

func _init(_modulename: String):
	self.name = _modulename
	self.usePropertyDescrAlias = false
	self.useMethodDescrAlias = false

	self.entityScript = load("res://Script/NetAdapter/KbeEntities/%s.gd" % _modulename) as Script
	if not self.entityScript:
		Dbg.ERROR_MSG("can't load(KBEngine." + _modulename + ")!")
"""
