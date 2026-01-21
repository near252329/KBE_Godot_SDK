extends Node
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
	
