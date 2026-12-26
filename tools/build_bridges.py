#!/usr/bin/env python3
"""Place 0 A.D. bridges wherever Uruk's roads cross a canal.

Reads the surveyed city plan and the canals used for the surrounding landscape,
then writes places/bridges.yaml. City streets get the Hellenic stone bridge;
country trails get the wooden bridge.
"""
import collections
import glob
import json
import math
import os

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EARTH_M = 6_371_000.0
CELL_M = 50.0
MIN_CROSSING_SINE = 0.25


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def buckets(segments):
    grid = collections.defaultdict(list)
    for index, (_, _, a, b, _) in enumerate(segments):
        for x in range(math.floor(min(a[0], b[0]) / CELL_M), math.floor(max(a[0], b[0]) / CELL_M) + 1):
            for z in range(math.floor(min(a[1], b[1]) / CELL_M), math.floor(max(a[1], b[1]) / CELL_M) + 1):
                grid[x, z].append(index)
    return grid


def intersections(paths, water):
    """Return crossing point and road direction for all non-parallel line intersections."""
    segments = []
    for water_id, points, width in water:
        segments.extend((water_id, i, tuple(a), tuple(b), width) for i, (a, b) in enumerate(zip(points, points[1:])))
    grid = buckets(segments)
    found = {}
    for path_id, points in paths:
        for a, b in zip(points, points[1:]):
            a, b = tuple(a), tuple(b)
            road = sub(b, a)
            candidates = set()
            for x in range(math.floor(min(a[0], b[0]) / CELL_M), math.floor(max(a[0], b[0]) / CELL_M) + 1):
                for z in range(math.floor(min(a[1], b[1]) / CELL_M), math.floor(max(a[1], b[1]) / CELL_M) + 1):
                    candidates.update(grid[x, z])
            for index in candidates:
                water_id, _, c, d, width = segments[index]
                flow = sub(d, c)
                denominator = cross(road, flow)
                road_length = math.hypot(*road)
                flow_length = math.hypot(*flow)
                if not road_length or not flow_length or abs(denominator) / (road_length * flow_length) < MIN_CROSSING_SINE:
                    continue
                ca = sub(c, a)
                along_road = cross(ca, flow) / denominator
                along_water = cross(ca, road) / denominator
                if 1e-5 < along_road < 1.0 - 1e-5 and 0.0 <= along_water <= 1.0:
                    point = (a[0] + along_road * road[0], a[1] + along_road * road[1])
                    # Several close vertices can describe the same surveyed crossing.
                    key = (round(point[0] / 2.0), round(point[1] / 2.0))
                    found.setdefault(key, (point, road, width, path_id, water_id))
    return sorted(found.values(), key=lambda row: (row[3], row[0][0], row[0][1]))


def place_positions():
    places = {}
    for path in glob.glob(os.path.join(ROOT, "places", "*.yaml")):
        with open(path, encoding="utf-8") as handle:
            items = yaml.safe_load(handle) or []
        if isinstance(items, dict):
            items = [items]
        if isinstance(items, list):
            places.update({item["id"]: item for item in items if isinstance(item, dict) and item.get("id")})
    anchor = places["uruk"]["geo"]
    place_positions.anchor = (anchor["latitude_deg"], anchor["longitude_deg"])
    lat0, lon0 = math.radians(anchor["latitude_deg"]), math.radians(anchor["longitude_deg"])
    cache = {}

    def position(ident, trail=()):
        if ident in cache:
            return cache[ident]
        place = places.get(ident)
        result = None
        if place and ident not in trail:
            if place.get("geo"):
                geo = place["geo"]
                result = (
                    (math.radians(geo["longitude_deg"]) - lon0) * math.cos(lat0) * EARTH_M,
                    -(math.radians(geo["latitude_deg"]) - lat0) * EARTH_M,
                )
            elif place.get("locate"):
                locate = place["locate"]
                origin = position(locate["from"], trail + (ident,))
                if origin is not None:
                    bearing, distance = math.radians(float(locate["bearing_deg"])), float(locate["distance_m"])
                    result = (origin[0] + distance * math.sin(bearing), origin[1] - distance * math.cos(bearing))
        cache[ident] = result
        return result

    return position


def trail_crossings():
    position = place_positions()
    water_data = json.load(open(os.path.join(ROOT, "tools", "data", "uruk_canals_used.json"), encoding="utf-8"))
    water = [(item_index, item["points"], float(item["width_m"])) for item_index, item in enumerate(water_data)]
    paths = []
    for path in sorted(glob.glob(os.path.join(ROOT, "trails", "*.yaml"))):
        with open(path, encoding="utf-8") as handle:
            trail = yaml.safe_load(handle)
        points = [position(ident) for ident in trail["places"]]
        if all(point is not None for point in points):
            paths.append((os.path.basename(path)[:-5], points))
    return intersections(paths, water)


# What the canal must not run over; there it goes under the ground, as through a culvert: the city's land gates and
# these places of the datadisk. The clearance is the carved reach of the canal and CULVERT_M more.
CULVERTS = ("uruk_quarter_17", "uruk_well_15", "lamassu_gate_west", "lamassu_gate_southwest", "uruk_gate_west",
            "uruk_gate_southwest")
CULVERT_M = 4.0


def culverts(plan):
    points = [tuple(gate["pos"]) for gate in plan["gates"] if gate["name"] not in ("river", "water")]
    for path in sorted(glob.glob(os.path.join(ROOT, "places", "*.yaml"))):
        with open(path, encoding="utf-8") as handle:
            for place in yaml.safe_load(handle) or []:
                if place["id"] in CULVERTS:
                    distance, bearing = place["locate"]["distance_m"], math.radians(place["locate"]["bearing_deg"])
                    points.append((distance * math.sin(bearing), -distance * math.cos(bearing)))
    return points


def under_ground(point, width, covered):
    """Whether a canal of this width goes under the ground at the point."""
    return any(math.dist(point, at) < width / 1.3 + CULVERT_M for at in covered)


def city_crossings():
    plan = json.load(open(os.path.join(ROOT, "tools", "data", "uruk_city.json"), encoding="utf-8"))
    paths = [(street["name"], street["pts"]) for street in plan["streets"]]
    # Only the canals the terrain has (tools/build_city_canals.py); a bridge over a ditch that is only on the map
    # would stand on a dry street.
    water = [(index, canal["pts"], float(canal["width"])) for index, canal in enumerate(plan["canals"]) if canal["width"] >= 3.0]
    crossings = intersections(paths, water)
    # Keep the three surveyed crossings already documented for the wall road,
    # the middle quarters, and the Processional Way, even where their road line
    # is represented by a gate path rather than a street in the city plan.
    sites = {
        "wall_road": (118, (-1063.8, -639.1)),
        "middle_quarters": (43, (483.0, 322.0)),
        "processional_way": (113, (25.1, 1052.6)),
    }
    for path_id, (canal_id, near) in sites.items():
        if plan["canals"][canal_id]["width"] < 3.0:
            continue
        points = plan["canals"][canal_id]["pts"]
        index = min(range(len(points)), key=lambda i: math.hypot(points[i][0] - near[0], points[i][1] - near[1]))
        a, b = points[max(0, index - 2)], points[min(len(points) - 1, index + 2)]
        flow = sub(tuple(b), tuple(a))
        length = math.hypot(*flow)
        road = (flow[1] / length, -flow[0] / length)
        crossings.append((tuple(points[index]), road, float(plan["canals"][canal_id]["width"]), path_id, canal_id))
    covered = culverts(plan)
    return [crossing for crossing in crossings if not under_ground(crossing[0], crossing[2], covered)]


def locate(point):
    bearing = math.degrees(math.atan2(point[0], -point[1])) % 360.0
    distance = math.hypot(*point)
    return "{from: uruk, bearing_deg: %.3f, distance_m: %.2f, tolerance_m: 0}" % (bearing, distance)


def write_places():
    rows = [("stone", *crossing) for crossing in city_crossings()]
    rows += [("wood", *crossing) for crossing in trail_crossings()]
    lines = [
        "# 0 A.D. bridges at road/canal crossings (written by tools/build_bridges.py; do not edit).",
        "# Stone spans the streets of Uruk; wooden bridges are used on country trails.",
        "",
    ]
    counts = collections.Counter()
    for number, (kind, point, road, _, path_id, _) in enumerate(rows, 1):
        counts[kind] += 1
        ident = "uruk_bridge_%s_%03d" % (kind, number)
        name = "place.bridge_stone_0ad" if kind == "stone" else "place.bridge_wood_0ad"
        model = "bridge_stone" if kind == "stone" else "bridge_wooden"
        # Model length runs along +X. Uruk's plan uses +Z south; a yaw turns +X counter-clockwise, towards north (-Z).
        yaw = math.degrees(math.atan2(-road[1], road[0])) % 360.0
        lines += [
            "- id: %s" % ident,
            "  kind: landmark",
            "  name_key: %s" % name,
            "  parent: uruk",
            "  radius_m: 8",
            "  locate: %s" % locate(point),
            "  structure:",
            "    model: media/models/architecture/zeroad/%s.glb" % model,
            "    yaw_deg: %.2f" % yaw,
            "    visible_m: 900",
        ]
        if kind == "stone":
            # The deck (2.4 m above the model's foot) is level with the street; the arches hang into the canal.
            lines += ["    sink_m: 2.35", "    ground_m: [-7, 0]", "    deck: {length_m: 13, width_m: 3}"]
        else:
            # Walkable: without a deck the server puts a round collider over the whole bridge. The deck is level with
            # the banks, whose height is taken at the model's end, not in the canal under its middle.
            lines += ["    ground_m: [-7, 0]", "    deck: {length_m: 14, width_m: 3}"]
        lines += [
            "  requires:",
            "    max_slope_deg: 45",
            "",
        ]
    with open(os.path.join(ROOT, "places", "bridges.yaml"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    print("wrote places/bridges.yaml: %d stone, %d wooden bridges" % (counts["stone"], counts["wood"]))


if __name__ == "__main__":
    write_places()
