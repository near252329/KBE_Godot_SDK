class_name Dbg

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
