#!/usr/bin/env python3
"""Build the connected gravity-fed canals from the hunter's waterhole toward Uruk.

The broad 10 km terrain patch is anchored at the old father's village and overlaps
Uruk's 6 km patch. The route and its branches are game reconstruction [G], informed
by the surveyed canal hierarchies and gravity irrigation described in research notes.
"""
import math
import pathlib

import numpy as np
from PIL import Image

import build_landscape as landscape

ROOT = pathlib.Path(__file__).resolve().parent.parent
TERRAIN = ROOT / "media" / "terrain"
SIZE = 2000
STEP = 5.0
EXTENT = SIZE * STEP
# Patch centre is 1.5 km southeast of the village; this keeps the hole and Uruk's
# outer canal inside overlapping patches (x east, z south).
OFFSET = (1149.0, 964.0)
ANCHOR = (31.36318, 45.58240)
WORLD_ANCHOR_HEIGHT = 8.0
URUK_DATUM_CORRECTION = -10.0


def smooth(points, rounds=3):
    for _ in range(rounds):
        points = [points[0]] + [p for a, b in zip(points, points[1:]) for p in
                                ((0.75*a[0] + 0.25*b[0], 0.75*a[1] + 0.25*b[1]),
                                 (0.25*a[0] + 0.75*b[0], 0.25*a[1] + 0.75*b[1]))] + [points[-1]]
    return points


def nearest_on_line(point, line):
    closest = None
    for a, b in zip(line, line[1:]):
        dx, dz = b[0]-a[0], b[1]-a[1]
        t = np.clip(((point[0]-a[0])*dx + (point[1]-a[1])*dz) / max(dx*dx+dz*dz, 1e-9), 0.0, 1.0)
        candidate = (a[0]+t*dx, a[1]+t*dz)
        distance = math.dist(point, candidate)
        if closest is None or distance < closest[0]:
            closest = (distance, candidate)
    return closest[1]


def carve(ground, water, x, z, points, width, start, end, depth, smooth_line=True):
    if smooth_line:
        points = smooth(points)
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    cumulative = np.cumsum([0.0] + lengths)
    total_length = max(cumulative[-1], 1e-9)
    xx, zz = np.meshgrid(x, z)
    for i, (a, b) in enumerate(zip(points, points[1:])):
        dx, dz = b[0] - a[0], b[1] - a[1]
        t = np.clip(((xx-a[0])*dx + (zz-a[1])*dz) / max(dx*dx+dz*dz, 1e-9), 0.0, 1.0)
        distance = np.hypot(xx-(a[0]+t*dx), zz-(a[1]+t*dz))
        progress = (cumulative[i] + t*lengths[i]) / total_length
        level = start + (end-start) * progress
        half = width / 2.0
        bank = np.clip((distance-half)/12.0, 0.0, 1.0)
        bank = bank*bank*(3.0-2.0*bank)
        bed = level - depth + depth*bank
        active = distance <= half + 12.0
        ground[active] = np.minimum(ground[active], bed[active])
        # A sub-pixel channel still needs a continuous water mask; use a little more
        # than half a pixel for the raster footprint while retaining its bank geometry.
        wet = (distance <= max(half, STEP * 0.8)) & (bed < level)
        encoded = np.round((level - WORLD_ANCHOR_HEIGHT)*10.0).astype(np.int32) + 32768
        water[wet] = encoded[wet]


def build():
    tiles = landscape.dem_tiles(ANCHOR, EXTENT)
    x = (np.arange(SIZE) - (SIZE-1)/2.0) * STEP
    z = x.copy()
    lon = ANCHOR[1] + x / landscape.metres_per_degree_lon(ANCHOR[0])
    lat = ANCHOR[0] - z / landscape.METRES_PER_DEGREE_LAT
    ground = np.empty((SIZE, SIZE), dtype=np.float64)
    for row in range(SIZE):
        for col in range(SIZE):
            ground[row, col] = landscape.sample_dem(tiles, lon[col], lat[row])
    anchor_dem = landscape.sample_dem(tiles, ANCHOR[1], ANCHOR[0])
    ground = landscape.fill_trenches(ground, 100.0, STEP)
    plain = landscape.box_blur(ground, 15)
    ground = np.minimum(ground, plain)
    # Keep terrain continuous where this patch meets Uruk's patch. The server's
    # coarse world anchor and Copernicus DEM datum differ by about 10 m at Uruk;
    # blend that datum change along the broad floodplain, anchored at the village.
    village_x, village_z = -OFFSET[0], -OFFSET[1]
    toward_uruk = np.array([0.77, 0.64])
    gx, gz = np.meshgrid(x, z)
    progress = np.clip(((gx - village_x) * toward_uruk[0] +
                        (gz - village_z) * toward_uruk[1]) / 5000.0, 0.0, 1.0)
    datum = (WORLD_ANCHOR_HEIGHT - anchor_dem) + URUK_DATUM_CORRECTION * progress
    ground += datum
    water = np.zeros((SIZE, SIZE), dtype=np.int32)

    # Main channel starts at the outlet of the existing pond, crosses the village
    # north of the houses, then follows the low ground to the NW edge of Uruk's ring.
    trunk = [(-3718.0, -3069.0), (-3460.0, -2830.0), (-3280.0, -3000.0),
             (-2950.0, -2910.0), (-2630.0, -2470.0), (-2310.0, -2660.0),
             (-2020.0, -2150.0), (-1710.0, -2310.0), (-1440.0, -1660.0),
             (-1260.0, -1060.0), (-1050.0, -890.0), (-990.0, -520.0),
             (-610.0, -330.0), (-470.0, 30.0), (-140.0, 240.0),
             (-40.0, 600.0), (420.0, 720.0), (790.0, 970.0),
             (1170.0, 870.0), (1470.0, 1260.0), (1770.0, 1400.0),
             (2060.0, 1740.0), (2320.0, 1730.0),
             (2675.0, 2215.0)]
    # Pin the confluences to the smoothed trunk so the rasters remain physically joined.
    trunk_curve = smooth(trunk)
    village_junction = nearest_on_line((-1260.0, -1060.0), trunk_curve)
    downstream_junction = nearest_on_line((-670.0, -480.0), trunk_curve)
    branch1 = smooth([village_junction, (-1280.0, -1145.0), (-1210.0, -1190.0),
                      (-1140.0, -1170.0), (-1110.0, -1100.0), (-1020.0, -1150.0),
                      (-920.0, -1100.0), (-780.0, -1000.0), (-710.0, -760.0), downstream_junction])
    branch2 = smooth([nearest_on_line((-1140.0, -1170.0), branch1), (-1100.0, -1120.0),
                      (-1060.0, -1040.0), (-900.0, -920.0), (-790.0, -730.0), downstream_junction])
    carve(ground, water, x, z, trunk_curve, 11.0, 7.76, 0.2, 1.8, smooth_line=False)
    for index, (width, line) in enumerate(((5.0, branch1), (2.4, branch2))):
        # Side ditches rejoin farther downstream; both ends follow the main-channel stage.
        levels = ((4.65, 3.95), (4.4, 3.95))[index]
        carve(ground, water, x, z, line, width, *levels, 0.85, smooth_line=False)

    # A feeder approaches the pond from the northwest and meets the trunk at its head.
    # A second curved branch leaves the pond outlet and rejoins the trunk farther east,
    # matching the two open ends marked in the overview. Both junctions use exact points
    # on the smoothed trunk so the 5 m water raster has no dangling tips.
    head = trunk_curve[0]
    feeder = smooth([(-4290.0, -3650.0), (-4100.0, -3480.0),
                     (-3910.0, -3280.0), head])
    carve(ground, water, x, z, feeder, 3.2, 8.25, 7.76, 0.55, smooth_line=False)

    loop_start = head
    loop_end = nearest_on_line((-2020.0, -2150.0), trunk_curve)
    loop = smooth([loop_start, (-3420.0, -3400.0), (-2960.0, -3570.0),
                   (-2510.0, -3380.0), (-2200.0, -2890.0), loop_end])
    carve(ground, water, x, z, loop, 4.0, 7.76, 5.85, 0.7, smooth_line=False)

    heights = np.round((ground-WORLD_ANCHOR_HEIGHT)*10.0).astype(np.int32) + 32768
    for name, grid in (("hunter_region_height.png", heights), ("hunter_region_water.png", water)):
        image = Image.fromarray(np.clip(grid, 0, 65535).astype(np.uint16), mode="I;16")
        image.save(TERRAIN / name)
        print(f"  {name}: {image.width}x{image.height}, {TERRAIN.joinpath(name).stat().st_size} bytes")
    print(f"  anchor DEM {anchor_dem:.2f} m; main-channel fall {7.76-0.2:.2f} m over 9.8 km; feeder and loop join the trunk")


if __name__ == "__main__":
    build()
