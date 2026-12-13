class_name CliArgs
extends RefCounted

static func get_value(key: String, default_value: String) -> String:
	var prefix: String = "--%s=" % key
	for arg: String in OS.get_cmdline_user_args():
		if arg.begins_with(prefix):
			return arg.substr(prefix.length())
	return default_value
