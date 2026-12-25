#!/usr/bin/env python3
"""Writes buildings/uruk_fields.yaml (and the field plots into media/terrain/uruk_clear.png): tilled fields on both sides of
every irrigation canal of Uruk's landscape patch.

    tools/build_landscape.py uruk        # first: carves the canals and writes tools/data/uruk_canals_used.json
    tools/build_fields.py

Along each canal (tools/data/uruk_canals_used.json: the survey canals and the channel network, in metres from Uruk's tell)
long, narrow fields are laid side by side on both banks: 22-40 m along the canal and 90-260 m away from it, the furrows running
down from the water over the back of the levee (the long fields of the southern alluvium of the 3rd millennium; farms of
500-20 000 square metres, Jotheri et al. 2025; gravity irrigation from the levee, Jotheri et al. 2018). Date gardens stand by
the water, on the crest of the levee, with the barley behind them. Fields start 14 m from the edge of the canal (the path along
it; the water mask is 10 m a pixel). A field that does not fit is shortened, and left out where it would still stand in water, within 120 m of the wall of the city, or on another plot; it is green barley, ripe barley or fallow (nearly half) by chance.
The plots are `passable` buildings (ishtaria-server: they block nothing and lie on the ground), of the place `uruk_fields` that
stands at Uruk's tell (places/uruk_fields.yaml). The cleared plots go into the clear mask so no wild trees grow in a field.
Deterministic.
"""
import json
import math
import pathlib
import random

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODELS = {"green": "media/models/architecture/field_barley_green.glb", "ripe": "media/models/architecture/field_barley_ripe.glb",
          "fallow": "media/models/architecture/field_fallow.glb"}
CHANCE = (("green", 0.5), ("ripe", 0.3), ("fallow", 0.2))          # the fields of build_outer_fields.py
# Round Uruk about half the land lies fallow every other year, against the salt [A/R]
STRIP_CHANCE = (("green", 0.4), ("ripe", 0.15), ("fallow", 0.45))
# A date-palm orchard (kiri, research/WATER_WORKS.md) stands now and then between the fields, never two in a row on one side of a canal:
# a model of tools/build_orchard_models.py of fixed size, x along the depth (the normal), z along the canal.
ORCHARDS = ("media/models/architecture/orchard_date_a.glb", "media/models/architecture/orchard_date_b.glb", "media/models/architecture/orchard_date_c.glb")
ORCHARD_CHANCE = 0.3
ORCHARD_DEPTH_M, ORCHARD_LENGTH_M = 40.0, 30.0
STATION_M, LENGTH_M, GAP_M = 30.0, 27.0, 14.0     # the default plot; each plot varies below
LENGTH_RANGE_M, DEPTH_RANGE_M, BETWEEN_M = (24.0, 62.0), ((24.0, 40.0), (34.0, 52.0)), 3.0   # farms of 500-20 000 m2 (Jotheri et al. 2025)
CITY_M = 120.0
# The long fields of the alluvium of the 3rd millennium: narrow strips running from the canal down the back of its levee [A/R]
STRIP_WIDTH_M = (22.0, 40.0)                              # along the canal
STRIP_DEPTH_M = ((90.0, 180.0), (130.0, 260.0))           # away from a farm canal / a larger one
PIECE_M = 100.0
SHORTEN = (1.0, 0.7, 0.45, 0.25)                          # a strip that does not fit is tried shorter
RELIEF_M = 0.2                    # crest above trough
PIXEL_M = 4.0                     # raster of the checks: the clear mask's 1500 px of 6000 m
SIZE_M = 6000.0
ANCHOR_SHIFT = (0.0, 1.0)         # the place uruk_fields stands 1 m north of Uruk's tell (z south): item z = world z + 1
MAX_FIELDS = 6000


def to_pixel(x, z):
    return ((x + SIZE_M / 2.0) / PIXEL_M, (z + SIZE_M / 2.0) / PIXEL_M)


def rasterize(corners, size):
    mask = np.zeros((size, size), np.uint8)
    cv2.fillPoly(mask, [np.array([to_pixel(*c) for c in corners], np.float32).round().astype(np.int32)], 1)
    return mask > 0


def main():
    canals = json.loads((ROOT / "tools" / "data" / "uruk_canals_used.json").read_text(encoding="utf-8"))
    outlines = json.loads((ROOT / "tools" / "data" / "uruk_outlines.json").read_text(encoding="utf-8"))
    size = int(SIZE_M / PIXEL_M)
    water10 = np.array(Image.open(ROOT / "media" / "terrain" / "uruk_water.png")) > 0
    wet = cv2.resize(water10.astype(np.uint8), (size, size), interpolation=cv2.INTER_NEAREST) > 0
    wet = ndi.binary_dilation(wet, iterations=1)
    city = np.zeros((size, size), np.uint8)
    cv2.fillPoly(city, [np.array([to_pixel(x, z) for x, z, *_ in outlines["wall"]], np.float32).round().astype(np.int32)], 1)
    blocked = ndi.binary_dilation(city > 0, iterations=int(CITY_M / PIXEL_M)) | wet
    occupied = np.zeros((size, size), bool)
    rng = random.Random(2650)
    orchard_rng = random.Random(2651)             # apart from `rng`, so the fields keep their sizes and kinds
    after_orchard = {-1.0: False, 1.0: False}     # the last plot on this side of the canal was an orchard
    orchards = 0
    items = []
    plots = []
    for canal in sorted(canals, key=lambda c: -c["width_m"]):          # the larger canals take their fields first
        width = canal["width_m"]
        depth_range = STRIP_DEPTH_M[1] if width >= 14.0 else STRIP_DEPTH_M[0]
        points = canal["points"]
        # walk along the polyline by stations
        carried = 0.0
        for (x1, z1), (x2, z2) in zip(points, points[1:]):
            length = math.hypot(x2 - x1, z2 - z1)
            if length < 1.0:
                continue
            tx, tz = (x2 - x1) / length, (z2 - z1) / length
            nx, nz = -tz, tx
            at = carried
            while at <= length:
                plot_length = rng.uniform(*STRIP_WIDTH_M)
                for side in (-1.0, 1.0):
                    if len(items) >= MAX_FIELDS - 4:
                        break
                    # the plot: depth along the normal (the furrows), `long` along the canal
                    def plot(start, depth, long):
                        centre = at + long / 2.0
                        offset = width / 2.0 + GAP_M + start + depth / 2.0
                        mx = x1 + tx * centre + side * nx * offset
                        mz = z1 + tz * centre + side * nz * offset
                        corners = [(mx + nx * a + tx * b, mz + nz * a + tz * b)
                                   for a, b in ((-depth / 2.0, -long / 2.0), (depth / 2.0, -long / 2.0),
                                                (depth / 2.0, long / 2.0), (-depth / 2.0, long / 2.0))]
                        if any(abs(v) > 2990 for corner in corners for v in corner):
                            return None
                        mask = rasterize(corners, size)
                        area = int(mask.sum())
                        if area == 0 or (mask & blocked).any() or (mask & occupied).sum() > 0.1 * area:
                            return None
                        return mx, mz, mask

                    def put(model, spot, scale, footprint, sink):
                        mx, mz, mask = spot
                        occupied[mask] = True
                        plots.append(mask)
                        # the model's x (width, the furrows) lies along the normal: bearing of the front (+Z)
                        bearing = math.degrees(math.atan2(-nz * side, -nx * side)) % 360.0
                        items.append({"model": model, "x": round(mx - ANCHOR_SHIFT[0], 2), "z": round(mz + ANCHOR_SHIFT[1], 2),
                                      "yaw_deg": round(bearing, 1), "scale": scale, "footprint": footprint, "sink_m": sink,
                                      "passable": True})

                    # date gardens stand on the crest of the levee, by the water; the barley strip starts behind them
                    behind = 0.0
                    if not after_orchard[side] and orchard_rng.random() < ORCHARD_CHANCE:
                        spot = plot(0.0, ORCHARD_DEPTH_M, ORCHARD_LENGTH_M)
                        if spot:
                            put(ORCHARDS[orchard_rng.randrange(len(ORCHARDS))], spot, [1.0, 1.0, 1.0],
                                [ORCHARD_DEPTH_M, ORCHARD_LENGTH_M], 0.0)
                            orchards += 1
                            behind = ORCHARD_DEPTH_M + BETWEEN_M
                    after_orchard[side] = behind > 0.0
                    wanted = rng.uniform(*depth_range)
                    roll = rng.random()
                    kind, total = "green", 0.0
                    for name, chance in STRIP_CHANCE:
                        total += chance
                        if roll <= total:
                            kind = name
                            break
                    for share in SHORTEN:
                        depth = wanted * share
                        spot = plot(behind, depth, plot_length)
                        if spot:
                            # the disk format allows 100 m a model: a longer strip is laid in pieces end to end
                            pieces = math.ceil(depth / PIECE_M)
                            parts = [plot(behind + depth * piece / pieces, depth / pieces, plot_length) for piece in range(pieces)]
                            if not all(parts):
                                continue
                            for part in parts:                # all checked before the first is laid
                                put(MODELS[kind], part, [round(depth / pieces / 10.0, 3), RELIEF_M, round(plot_length / 10.0, 3)],
                                    [round(depth / pieces, 2), round(plot_length, 2)], 0.05)
                            break
                at += plot_length + BETWEEN_M
            carried = at - length
    rows = ["  - {model: %s, x: %.2f, z: %.2f, yaw_deg: %.1f, scale: [%.3f, %.3f, %.3f], footprint: [%.2f, %.2f], sink_m: %.2f, passable: true}\n"
            % (i["model"], i["x"], i["z"], i["yaw_deg"], *i["scale"], *i["footprint"], i["sink_m"]) for i in items]
    (ROOT / "buildings" / "uruk_fields.yaml").write_text(
        "# Tilled fields on both sides of the irrigation canals of Uruk (written by tools/build_fields.py; do not edit).\n"
        "# Format: ishtaria-protocol schemas/datadisk.schema.json, $defs/buildings (passable: a field blocks nothing).\n"
        "place: uruk_fields\nitems:\n" + "".join(rows), encoding="utf-8")
    # no wild growth in a field: the plots go into the clear mask (1 px = 4 m)
    clear_path = ROOT / "media" / "terrain" / "uruk_clear.png"
    clear = np.array(Image.open(clear_path))
    for mask in plots:
        clear[mask] = 255
    Image.fromarray(clear).save(clear_path, optimize=True)
    print("%d field pieces (%d date orchards) on %.1f ha, %d canals" % (len(items) - orchards, orchards, occupied.sum() * PIXEL_M * PIXEL_M / 10000.0, len(canals)))


if __name__ == "__main__":
    main()
