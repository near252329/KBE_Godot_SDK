class_name MemoryStream extends RecyclableObject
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
