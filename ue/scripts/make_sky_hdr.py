"""Write sky_nosun.hdr (sun pixels replaced by neighbours); print sun direction and irradiance."""

import math
import sys

SRC = "godot/worlds/facade_study_sky.hdr"
DST = ".scratch/ue/sky_nosun.hdr"
STRENGTH = 0.8
SUN_THRESHOLD = 100.0
RING = 8


def read_rgbe(path: str) -> tuple[bytearray, int, int]:
    with open(path, "rb") as f:
        while f.readline().strip():
            pass
        _, h, _, w = f.readline().split()
        h, w = int(h), int(w)
        px = bytearray(h * w * 4)
        for y in range(h):
            f.read(4)
            for c in range(4):
                x = 0
                while x < w:
                    n = f.read(1)[0]
                    if n > 128:
                        n -= 128
                        px[(y * w + x) * 4 + c : (y * w + x + n) * 4 + c : 4] = (
                            bytes([f.read(1)[0]]) * n
                        )
                    else:
                        px[(y * w + x) * 4 + c : (y * w + x + n) * 4 + c : 4] = f.read(n)
                    x += n
    return px, w, h


def luminance(px: bytearray, i: int) -> float:
    e = px[i + 3]
    if e == 0:
        return 0.0
    s = 2.0 ** (e - 136)
    return s * (0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2])


def main() -> None:
    px, w, h = read_rgbe(SRC)
    sun = [
        (y, x) for y in range(h) for x in range(w) if luminance(px, (y * w + x) * 4) > SUN_THRESHOLD
    ]
    sun_set = set(sun)
    irr = 0.0
    dirs = [0.0, 0.0, 0.0]
    for y, x in sun:
        lum = luminance(px, (y * w + x) * 4)
        el = (0.5 - (y + 0.5) / h) * math.pi
        phi = ((x + 0.5) / w - 0.5) * 2 * math.pi
        d_omega = math.cos(el) * (math.pi / h) * (2 * math.pi / w)
        irr += STRENGTH * lum * d_omega
        for k, v in enumerate(
            (-math.cos(el) * math.cos(phi), math.cos(el) * math.sin(phi), math.sin(el))
        ):
            dirs[k] += v * lum
    n = math.sqrt(sum(v * v for v in dirs))
    dx, dy, dz = (v / n for v in dirs)
    elev, az = math.degrees(math.asin(dz)), math.degrees(math.atan2(dy, dx))
    print(f"SUN_BLENDER_TO_SUN {dx:.4f} {dy:.4f} {dz:.4f} elev {elev:.2f} az {az:.2f}")
    print(f"SUN_IRRADIANCE {irr:.3f} pixels {len(sun)}")
    for y, x in sun:
        acc = [0, 0, 0, 0]
        cnt = 0
        for oy, ox in ((RING, 0), (-RING, 0), (0, RING), (0, -RING)):
            yy, xx = y + oy, (x + ox) % w
            if 0 <= yy < h and (yy, xx) not in sun_set:
                i = (yy * w + xx) * 4
                for c in range(4):
                    acc[c] += px[i + c]
                cnt += 1
        if cnt:
            i = (y * w + x) * 4
            px[i : i + 4] = bytes(round(v / cnt) for v in acc)
    with open(DST, "wb") as f:
        f.write(f"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n".encode())
        f.write(px)


if __name__ == "__main__":
    sys.exit(main())
