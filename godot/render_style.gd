class_name RenderStyle
extends RefCounted

const SHADED: String = "shaded"
const LINES: String = "lines"
const WIREFRAME: String = "wireframe"

const DEFAULT: String = "normal"

const STYLES: Dictionary = {
	"normal": {"mode": SHADED},
	"pen": {
		"mode": LINES,
		"paper": Color(1.0, 1.0, 1.0),
		"line": Color(0.04, 0.04, 0.05),
		"line_width": 1.0,
		"depth_threshold": 0.08,
		"normal_threshold": 0.9,
		"normal_fade_distance": 60.0,
	},
	"neon": {
		"mode": LINES,
		"paper": Color(0.01, 0.015, 0.03),
		"line": Color(0.2, 1.0, 0.9),
		"line_width": 1.0,
		"depth_threshold": 0.08,
		"normal_threshold": 0.9,
		"normal_fade_distance": 60.0,
	},
	"wire": {"mode": WIREFRAME, "paper": Color(0.0, 0.0, 0.0)},
}

static func names() -> Array:
	return STYLES.keys()

static func is_valid(style_name: String) -> bool:
	return STYLES.has(style_name)

static func next_name(style_name: String) -> String:
	var all: Array = names()
	return all[(all.find(style_name) + 1) % all.size()]

static func mode_of(style_name: String) -> String:
	return STYLES[style_name]["mode"]

static func paper_of(style_name: String) -> Color:
	return STYLES[style_name]["paper"]
