from dataclasses import dataclass
from typing import Literal

from your_package.bl.osm_plan_fine import swapped
from your_package.bl.osm_plan_types import Look, Style

MountRule = Literal[
    "wall_to_origin", "wall_to_plaza", "tip_east", "corner_to_origin", "roof_fit", "west_edge"
]


@dataclass(frozen=True, slots=True)
class Mount:
    asset: str
    rule: MountRule


@dataclass(frozen=True, slots=True)
class Landmark:
    style: Style
    wall: str
    glass: str
    roof: str
    look: Look = Look()
    mounts: tuple[Mount, ...] = ()


_SEIBU = Landmark("panel", "sand", "win_dk", "stone", Look(mull_pitch=8.0, mull_color="ruin_lt"))

LANDMARKS: dict[str, Landmark] = {
    "Q-FRONT": Landmark(
        "tower",
        "glass_dk",
        "navy",
        "steel",
        Look(mull_pitch=3.0, mull_w=0.35, mull_color="pearl", spandrel="silver", spandrel_step=4),
        (Mount("screen_giant", "wall_to_plaza"),),
    ),
    "Shibuya 109": Landmark(
        "panel",
        "silver",
        "win_dk",
        "steel",
        Look(mull_pitch=9.0, mull_color="pearl"),
        (Mount("cylinder_tower", "tip_east"),),
    ),
    "MAGNET SHIBUYA": Landmark(
        "panel",
        "plaster",
        "win_dk",
        "silver",
        Look(tiers=("wall_lt", "plaster", "wall_lt"), mull_pitch=6.0, mull_color="gray"),
        (Mount("corner_drum", "corner_to_origin"),),
    ),
    "旧西武渋谷店A館": _SEIBU,
    "旧西武渋谷店B館": _SEIBU,
    "西武渋谷店ロフト館": Landmark(
        "panel", "ruin_lt", "win_dk", "stone", Look(mull_pitch=8.0, mull_color="sand")
    ),
    "渋谷スクランブルスクエア": Landmark(
        "tower",
        "glass_dk",
        "navy",
        "steel",
        Look(
            mull_pitch=6.0,
            mull_w=0.7,
            mull_color="white",
            spandrel="silver",
            spandrel_step=4,
            base="ruin_sand",
            crown="graphite",
            parapet=3.0,
        ),
        (Mount("sky_crown", "roof_fit"),),
    ),
    "渋谷ヒカリエ": Landmark(
        "tower",
        "glass_dk",
        "navy",
        "steel",
        Look(
            tiers=("glass_dk", "teal", "indigo", "steel"),
            mull_pitch=3.0,
            mull_w=0.35,
            mull_color="pearl",
            spandrel="pearl",
            spandrel_step=4,
        ),
    ),
    "渋谷": Landmark(
        "low_roof",
        "wall_lt",
        "win_dk",
        "steel",
        Look(),
        (Mount(swapped("station_canopy"), "west_edge"),),
    ),
    "渋谷フクラス": Landmark(
        "tower",
        "steel",
        "navy",
        "steel",
        Look(
            tiers=("steel", "indigo"),
            mull_pitch=3.0,
            mull_w=0.4,
            mull_color="silver",
            spandrel="pearl",
            spandrel_step=4,
        ),
    ),
    "セルリアンタワー": Landmark(
        "tower",
        "glass_dk",
        "navy",
        "steel",
        Look(mull_pitch=3.0, mull_w=0.35, mull_color="pearl", spandrel="pearl", spandrel_step=4),
    ),
    "渋谷ストリーム": Landmark(
        "tower",
        "steel",
        "navy",
        "silver",
        Look(
            tiers=("steel", "glass_dk"),
            mull_pitch=4.0,
            mull_w=0.4,
            mull_color="pearl",
            spandrel="pearl",
            spandrel_step=4,
        ),
    ),
    "Shibuya Sakura Stage SHIBUYA Tower": Landmark(
        "tower",
        "glass_dk",
        "navy",
        "steel",
        Look(
            tiers=("glass_dk", "teal", "glass_dk"),
            mull_pitch=4.0,
            mull_w=0.5,
            mull_color="white",
            spandrel_step=3,
        ),
    ),
    "渋谷Parco": Landmark(
        "tower",
        "tan",
        "win_dk",
        "silver",
        Look(
            mull_pitch=3.0, mull_w=0.4, mull_color="graphite", spandrel="wall_lt", spandrel_step=3
        ),
    ),
    "渋谷アクシュ（SHIBUYA AXSH）": Landmark(
        "tower",
        "glass_dk",
        "glass",
        "steel",
        Look(
            tiers=("glass_dk", "navy", "glass_dk"),
            mull_pitch=3.0,
            mull_w=0.35,
            mull_color="silver",
            spandrel="silver",
            spandrel_step=4,
        ),
    ),
}
