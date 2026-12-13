import unreal
from scene_constants import (
    PANEL_LABEL_TAG,
    PANEL_RADIUS_CM,
    PANEL_SHADOW_MIN_CD,
    PANEL_SOURCE_RADIUS_CM,
)


def configure_panel_lights() -> tuple[int, int]:
    n = shadowed = 0
    for a in unreal.EditorLevelLibrary.get_all_level_actors():
        if not isinstance(a, unreal.SpotLight) or PANEL_LABEL_TAG not in a.get_actor_label():
            continue
        c = a.get_component_by_class(unreal.SpotLightComponent)
        casts = c.get_editor_property("intensity") >= PANEL_SHADOW_MIN_CD
        c.set_editor_property("mobility", unreal.ComponentMobility.MOVABLE)
        c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
        c.set_editor_property("attenuation_radius", PANEL_RADIUS_CM)
        c.set_editor_property("source_radius", PANEL_SOURCE_RADIUS_CM)
        c.set_editor_property("use_inverse_squared_falloff", True)
        c.set_editor_property("cast_shadows", casts)
        n += 1
        shadowed += int(casts)
    return n, shadowed
