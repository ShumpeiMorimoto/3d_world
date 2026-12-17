from your_package.bl import camera, lighting, osm_bl_scene, procedural_sky
from your_package.bl.kit_library import CACHE_ROOT
from your_package.bl.world_api import PlayerStart, WorldSetup

AREA = "shibuya"
EXPOSURE = -0.3
SUN_STRENGTH = 3.0
SUN_ELEVATION = 42.0
SUN_AZIMUTH = 150.0
_THEME_COLORMAPS = (CACHE_ROOT / "coded" / "shibuya" / "colormap.png",)
COLORMAP = next(
    (p for p in _THEME_COLORMAPS if p.exists()), CACHE_ROOT / "coded" / "neocity" / "colormap.png"
)


def build() -> WorldSetup:
    sun_dir = procedural_sky.set_procedural_sky(SUN_ELEVATION, SUN_AZIMUTH)
    lighting.add_sun(sun_dir, SUN_STRENGTH, 1.5)
    osm_bl_scene.build_osm_scene(AREA, COLORMAP, terrain=True)
    eye = camera.add_camera("overview", (190.0, -200.0, 200.0), (7.0, -2.0, 0.0), 24.0)
    return WorldSetup(
        cameras={"overview": eye},
        start=PlayerStart((7.0, -30.0, 0.0), (7.0, 0.0)),
        exposure=EXPOSURE,
        export_lights=True,
        sky_hdr=True,
    )
