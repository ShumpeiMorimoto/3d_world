class_name PanelLights
extends RefCounted

const NAME_TAG: String = "_panel_"
const ENERGY_SCALE: float = 0.45
const RANGE_M: float = 6.0
const FADE_BEGIN_M: float = 30.0
const FADE_LENGTH_M: float = 8.0

static func configure(root: Node) -> int:
	var n: int = 0
	for node: Node in root.find_children("*" + NAME_TAG + "*", "SpotLight3D", true, false):
		var lamp: SpotLight3D = node as SpotLight3D
		lamp.light_energy *= ENERGY_SCALE
		lamp.spot_range = RANGE_M
		lamp.shadow_enabled = false
		lamp.distance_fade_enabled = true
		lamp.distance_fade_begin = FADE_BEGIN_M
		lamp.distance_fade_length = FADE_LENGTH_M
		n += 1
	return n
