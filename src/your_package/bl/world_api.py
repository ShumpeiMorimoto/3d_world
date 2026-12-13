from dataclasses import dataclass, field

import bpy

from your_package.bl.viewer_env import ViewerEnv


@dataclass(frozen=True)
class PlayerStart:
    position: tuple[float, float, float]
    look_at: tuple[float, float]


@dataclass
class WorldSetup:
    cameras: dict[str, bpy.types.Object]
    start: PlayerStart
    glb_skip_collections: tuple[str, ...] = field(default_factory=tuple)
    exposure: float = 0.0
    export_lights: bool = False
    sky_hdr: bool = False
    viewer_env: ViewerEnv | None = None
