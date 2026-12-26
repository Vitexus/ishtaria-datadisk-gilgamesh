#!/usr/bin/env python3
"""Tells the game Uruk's city canals (tools/data/uruk_city.json) as built canals with a bed.

The city's terrain patch has ten metres a pixel, too coarse for a canal a few metres wide, so the canals are lines the
server and the client carve themselves. Field ditches narrower than MIN_WIDTH_M stay on the map only: the drawn ground
is too coarse for them. Writes rivers/uruk_city_canals.yaml.
"""
import json
import math
import os

from build_bridges import EARTH_M, ROOT, culverts, place_positions, under_ground

MIN_WIDTH_M = 3.0
BED_M = 1.5
def open_stretches(canal, covered):
    """The canal's points split where it goes under a culvert."""
    stretch = []
    for point in canal["pts"]:
        if under_ground(point, canal["width"], covered):
            if len(stretch) > 1:
                yield stretch
            stretch = []
        else:
            stretch.append(point)
    if len(stretch) > 1:
        yield stretch


def main():
    plan = json.load(open(os.path.join(ROOT, "tools", "data", "uruk_city.json"), encoding="utf-8"))
    origin = place_positions()("uruk")
    anchor = place_positions.anchor
    lines = ["# Uruk's city canals (written by tools/build_city_canals.py; do not edit): [latitude, longitude, width_m]."]
    covered = culverts(plan)
    for number, canal in enumerate(plan["canals"]):
        if canal["width"] < MIN_WIDTH_M:
            continue
        for part, stretch in enumerate(open_stretches(canal, covered)):
            points = []
            for x, z in stretch:
                latitude = anchor[0] - math.degrees((z - origin[1]) / EARTH_M)
                longitude = anchor[1] + math.degrees((x - origin[0]) / (EARTH_M * math.cos(math.radians(anchor[0]))))
                points.append("[%.7f, %.7f, %.1f]" % (latitude, longitude, canal["width"]))
            ident = "uruk_city_%03d" % number + ("_%d" % part if part else "")
            lines.append("- {id: %s, bed_m: %s, points: [%s]}" % (ident, BED_M, ", ".join(points)))
    with open(os.path.join(ROOT, "rivers", "uruk_city_canals.yaml"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    print("wrote rivers/uruk_city_canals.yaml: %d canals" % (len(lines) - 1))


if __name__ == "__main__":
    main()
