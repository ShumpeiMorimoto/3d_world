import math
import os

import unreal

REPO = "C:/Users/black/Documents/3d_world"
SKY_HDR = f"{REPO}/godot/worlds/facade_study_sky.hdr"
OUT_DIR = f"{REPO}/.scratch/ue"
MAP = "/Game/Maps/FacadeStudy"
RUN_LEVEL = os.environ.get("UE_LEVEL", "FacadeStudy")
RUN_MAP = f"/Game/Maps/{RUN_LEVEL}"
OUT_PREFIX = os.environ.get("UE_PREFIX", "facade_study")
SKY_ASSET = "/Game/Sky/facade_study_sky"
SKY_LIGHT_HDR = f"{OUT_DIR}/sky_nosun.hdr"
SKY_LIGHT_ASSET = "/Game/Sky/facade_study_sky_nosun"
SKY_MAT = "/Game/Sky/M_SkyDome"
RES = (1280, 720)

# Blender (x, y, z) metres -> UE (x, -y, z) centimetres: verified against PlayerStart.
CAMERAS = {
    "eye": ((16.5, -24.0, 1.6), (13.5, 0.0, 1.6), 28.0),
    "corner": ((38.0, -22.0, 1.6), (24.0, 0.0, 4.5), 28.0),
    "walk": ((-1.0, -1.8, 1.6), (20.0, -0.5, 2.6), 28.0),
    "entrance": ((8.4, -3.4, 1.6), (10.6, 0.0, 1.9), 28.0),
    "street": ((-22.0, -12.8, 1.6), (45.0, -1.0, 5.0), 21.0),
    "props": ((19.0, -4.6, 1.6), (21.5, 0.0, 1.1), 28.0),
}

SUN_AZIMUTH_DEG = -55.0
SUN_ELEVATION_DEG = 53.0
SUN_LUX = 8.518
SKY_SCALE = 0.8
SKY_YAW_DEG = float(os.environ.get("UE_SKY_YAW", "90"))
EXPOSURE_EV = 1.0 + math.log2(5.0)
PANEL_LABEL_TAG = "_panel_"
PANEL_RADIUS_CM = 600.0
PANEL_SOURCE_RADIUS_CM = 30.0
PANEL_SHADOW_MIN_CD = 5.0


def to_ue(p: tuple[float, float, float]) -> unreal.Vector:
    return unreal.Vector(p[0] * 100.0, -p[1] * 100.0, p[2] * 100.0)


def sun_forward() -> unreal.Vector:
    az, el = math.radians(SUN_AZIMUTH_DEG), math.radians(SUN_ELEVATION_DEG)
    to_sun = unreal.Vector(math.cos(el) * math.cos(az), -math.cos(el) * math.sin(az), math.sin(el))
    return unreal.Vector(-to_sun.x, -to_sun.y, -to_sun.z)
