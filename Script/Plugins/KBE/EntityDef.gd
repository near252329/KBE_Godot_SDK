class_name EntityDef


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
