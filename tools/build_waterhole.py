#!/usr/bin/env python3
"""Build the terrain patch of the hunter's water-hole: a small pond on the steppe, with the spawn on its bank.

The steppe around the hunter's spawn is flat floodplain that the coarse planet map calls "river": the server
let the hunter drink there while the client drew only dry ground. The patch makes the water real, so what is
drawn is what the server walks on: the pond is water (a character that steps in swims and drowns until a dry
shore, as everywhere), the bank is dry land, and drinking is possible only within reach of the pond.

Heights are relative to the anchor (the spawn): 0x8000 is the anchor's height, one step is a decimetre; the water
mask is 0 for dry land, otherwise the surface in decimetres above the anchor. The frame is the client's local one:
+x east, +z south, row 0 of the PNGs the most northern row (see tools/build_landscape.py).

Usage: tools/build_waterhole.py      (needs Pillow and numpy; writes media/terrain/hunter_waterhole_*.png)
"""
import math
import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
TERRAIN = ROOT / "media" / "terrain"
SIZE = 400                 # one pixel per metre, the extent_m of the place
POND_RADIUS_M = 48.0       # where the bowl meets the plain (gentle outer lip)
POND_DEPTH_M = 2.8         # below the plain, in the middle
WATER_LEVEL_M = -0.15      # surface just under the shore lip (not half a metre above it)
BANK_WIDTH_M = 14.0        # metres of gradual slope from the lip down to deep water
BANK_DISTANCE_M = 12.0     # from the anchor to the water's edge (dry camp on the bank)
BEARING_DEG = 315.0        # the pond lies north-west of the spawn
OUTLET_LEVEL_M = -0.24     # the hand-cut outlet leaves the pond with a small gravity head


def value_noise(size, cell, seed, amplitude):
    """Smooth, seeded value noise: the bank is not a perfect circle."""
    rng = np.random.default_rng(seed)
    lattice = rng.uniform(-1.0, 1.0, (size // cell + 3, size // cell + 3))
    yy, xx = np.mgrid[0:size, 0:size] / cell
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = yy - y0, xx - x0
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    top = lattice[y0, x0] * (1 - fx) + lattice[y0, x0 + 1] * fx
    bottom = lattice[y0 + 1, x0] * (1 - fx) + lattice[y0 + 1, x0 + 1] * fx
    return (top * (1 - fy) + bottom * fy) * amplitude


def write_png16(path, grid):
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.fromarray(np.clip(grid, 0, 65535).astype(np.uint16), mode="I;16")
    image.save(path)
    print(f"  {path.relative_to(ROOT)}: {image.size[0]}x{image.size[1]}, {path.stat().st_size} bytes")


def build():
    # Shore lip: where the bowl first reaches WATER_LEVEL_M. Inside it the bed keeps falling
    # for BANK_WIDTH_M so the bank is a walkable ramp, not a cliff with water floating above it.
    shore = POND_RADIUS_M * math.sqrt(1.0 - WATER_LEVEL_M / -POND_DEPTH_M)
    distance = shore + BANK_DISTANCE_M
    angle = math.radians(BEARING_DEG)
    centre_x = distance * math.sin(angle)      # bearing 0 is north, 90 east
    centre_z = -distance * math.cos(angle)     # +z is south
    xx, zz = np.meshgrid(np.arange(SIZE) - (SIZE - 1) / 2.0, np.arange(SIZE) - (SIZE - 1) / 2.0)
    wobble = value_noise(SIZE, 24, 7, 0.12 * POND_RADIUS_M)
    radius = np.hypot(xx - centre_x, zz - centre_z) + wobble
    # Smoothstep ramp from the lip (WATER_LEVEL_M) down to the deep bowl, then a flat plain outside.
    t = np.clip((POND_RADIUS_M - radius) / max(BANK_WIDTH_M, 1.0), 0.0, 1.0)
    ramp = t * t * (3.0 - 2.0 * t)
    bowl = WATER_LEVEL_M - (POND_DEPTH_M + WATER_LEVEL_M) * ramp
    bowl = np.where(radius >= POND_RADIUS_M, 0.0, bowl)
    ground = bowl + value_noise(SIZE, 16, 11, 0.08)          # a little unevenness all over
    # The anchor itself stays at its placed height, so the spawn does not float or sink.
    ground -= ground[SIZE // 2, SIZE // 2]
    heightmap = np.round(ground * 10.0).astype(np.int32) + 32768
    water = np.zeros((SIZE, SIZE), dtype=np.int32)
    wet = ground < WATER_LEVEL_M - 0.02
    water[wet] = round(WATER_LEVEL_M * 10.0) + 32768

    # A spring on the slightly higher northwest lip feeds the pond; the southeast outlet
    # then drains toward the old father's village. Smooth the centreline before rasterising.
    def chaikin(points, rounds=3):
        for _ in range(rounds):
            points = [points[0]] + [p for a, b in zip(points, points[1:]) for p in
                                    ((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]),
                                     (0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))] + [points[-1]]
        return points

    X, Z = xx, zz
    def carve_channel(points, start_level, end_level, width, bed_below=0.55):
        points = chaikin(points)
        segment_count = len(points) - 1
        for index, (a, b) in enumerate(zip(points, points[1:])):
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = np.clip(((X - a[0]) * dx + (Z - a[1]) * dz) / max(dx * dx + dz * dz, 1e-9), 0.0, 1.0)
            distance = np.hypot(X - (a[0] + t * dx), Z - (a[1] + t * dz))
            progress = (index + t) / max(segment_count, 1)
            level = start_level + (end_level - start_level) * progress
            bed = level - bed_below
            half_width = width / 2.0
            bank = np.clip((distance - half_width) / 5.0, 0.0, 1.0)
            bank_factor = bank * bank * (3.0 - 2.0 * bank)
            channel_bed = bed + bed_below * bank_factor
            ground[:] = np.minimum(ground, np.where(distance <= half_width + 5.0, channel_bed, ground))
            visible_water = (distance <= half_width) & (ground < level)
            encoded = np.round(level * 10.0).astype(np.int32) + 32768
            water[visible_water] = encoded[visible_water]

    spring = (centre_x - 115, centre_z - 115)
    spring_path = [spring, (centre_x - 96, centre_z - 94), (centre_x - 73, centre_z - 72),
                   (centre_x - 49, centre_z - 48), (centre_x - 26, centre_z - 25)]
    carve_channel(spring_path, 0.12, WATER_LEVEL_M, 3.2, 0.5)
    spring_distance = np.hypot(X - spring[0], Z - spring[1])
    spring_pool = spring_distance <= 5.0
    ground[spring_pool] = np.minimum(ground[spring_pool], -0.32)
    water[spring_pool & (ground < 0.12)] = round(0.12 * 10.0) + 32768

    outlet = [(centre_x + 25, centre_z + 27), (centre_x + 52, centre_z + 52),
              (centre_x + 79, centre_z + 80), (centre_x + 105, centre_z + 112),
              (centre_x + 131, centre_z + 145), (centre_x + 158, centre_z + 174)]
    carve_channel(outlet, WATER_LEVEL_M, OUTLET_LEVEL_M, 4.4, 0.55)
    heightmap = np.round(ground * 10.0).astype(np.int32) + 32768
    write_png16(TERRAIN / "hunter_waterhole_height.png", heightmap)
    write_png16(TERRAIN / "hunter_waterhole_water.png", water)
    nearest = np.hypot(xx[wet], zz[wet]).min() if wet.any() else float("nan")
    print(f"  pond centre ({centre_x:+.0f}, {centre_z:+.0f}) m, {int(wet.sum())} m2 of water, nearest {nearest:.1f} m from the spawn, "
          f"relief {ground.min():+.1f} to {ground.max():+.1f} m, bank {BANK_WIDTH_M:.0f} m")


if __name__ == "__main__":
    build()
