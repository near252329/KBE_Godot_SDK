@abstract
class_name EncryptionFilter

@abstract func encrypt(_stream:MemoryStream)-> void
@abstract func decrypt(_stream:MemoryStream)-> void
@abstract func decryptData(_buffer:PackedByteArray, _startIndex:int, _length:int)-> void
@abstract func send(_socket:NetSocket, _stream:MemoryStream)-> bool
@abstract func recv(_reader:MessageReaderBase, _buffer:PackedByteArray, _rpos:int, _len:int)-> bool
