class_name AccountBase extends Entity

class EntityBaseEntityCall_AccountBase extends EntityCall:

	func _init(_eid: int, _ename: String):
		super._init(_eid, _ename, ENTITYCALL_TYPE.ENTITYCALL_TYPE_BASE)

class EntityCellEntityCall_AccountBase extends EntityCall:

	func _init(_eid: int, _ename: String):
		super._init(_eid, _ename, ENTITYCALL_TYPE.ENTITYCALL_TYPE_CELL)

func _init():
	super._init()

func onComponentsEnterworld()-> void:
	pass

func onComponentsLeaveworld()-> void:
	pass

func onGetBase()-> void:
	self.baseEntityCall = EntityBaseEntityCall_AccountBase.new(self.id, self.className)

func onGetCell()-> void:
	self.cellEntityCall = EntityCellEntityCall_AccountBase.new(self.id, self.className)

func onLoseCell()-> void:
	self.cellEntityCall = null

func getBaseEntityCall()-> EntityBaseEntityCall_AccountBase:
	return self.baseEntityCall

func getCellEntityCall()-> EntityCellEntityCall_AccountBase:
	return self.cellEntityCall

func attachComponents()-> void:
	pass

func detachComponents()-> void:
	pass

func onRemoteMethodCall(_stream:MemoryStream)-> void:
	var sm:ScriptModule = EntityDef.moduledefs["Account"]
	var componentPropertyUType:int = _stream.readUint8() if sm.usePropertyDescrAlias else _stream.readUint16()
	var methodUtype:int = _stream.readUint8() if sm.useMethodDescrAlias else _stream.readUint16()
	var method:Method = null

	if componentPropertyUType == 0:
		method = sm.idmethods[methodUtype]
		match (method.methodUtype):
			_:
				pass
	else:
		var pComponentPropertyDescription:Property = sm.idpropertys[componentPropertyUType]
		match (pComponentPropertyDescription.properUtype):
			_:
				pass

func onUpdatePropertys(_stream:MemoryStream)-> void:
	var sm:ScriptModule = EntityDef.moduledefs["Account"]
	var pdatas:Dictionary[int, Property] = sm.idpropertys
	while _stream.size() > 0:
		var _t_utype:int = _stream.readUint8() if sm.usePropertyDescrAlias else _stream.readUint16()
		var _t_child_utype:int = _stream.readUint8() if sm.usePropertyDescrAlias else _stream.readUint16()
		var prop:Property = null
		if _t_utype != 0:
			var pComponentPropertyDescription:Property = pdatas[_t_utype]
			match (pComponentPropertyDescription.properUtype):
				_:
					pass
		else:
			prop = pdatas[_t_child_utype]
			match (prop.properUtype):
				40001:
					var oldval_direction:Vector3 = direction
					direction = _stream.readVector3()
					if prop.isBase():
						if inited:
							onDirectionChanged(oldval_direction)
					else:
						if inWorld:
							onDirectionChanged(oldval_direction)
				40000:
					var oldval_position:Vector3 = position
					position = _stream.readVector3()
					if prop.isBase():
						if inited:
							onPositionChanged(oldval_position)
					else:
						if inWorld:
							onPositionChanged(oldval_position)

				40002:
					_stream.readUint32()
				_:
					pass

func callPropertysSetMethods()-> void:
	var sm:ScriptModule = EntityDef.moduledefs["Account"]
	var pdatas:Dictionary[int, Property] = sm.idpropertys
	var oldval_direction:Vector3 = direction
	var prop_direction:Property = pdatas[2]
	if prop_direction.isBase():
		if self.inited and not self.inWorld:
			onDirectionChanged(oldval_direction)
	else:
		if self.inWorld:
			if prop_direction.isOwnerOnly() and not isPlayer():
				pass
			else:
				onDirectionChanged(oldval_direction)

	var oldval_position:Vector3 = self.position
	var prop_position:Property = pdatas[1]
	if prop_position.isBase():
		if self.inited and not self.inWorld:
			onPositionChanged(oldval_position)
	else:
		if self.inWorld:
			if prop_position.isOwnerOnly() and not isPlayer():
				pass
			else:
				onPositionChanged(oldval_position)
