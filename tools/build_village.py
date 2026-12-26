#!/usr/bin/env python3
"""Writes buildings/hunter_village.yaml: the village of the hunter's old father from 0 A.D. Persian buildings.

    tools/build_village.py

The village used to be a generated medieval town (Kenney Fantasy Town). This lays old-Persian houses (the 0 A.D. set
the city of Uruk uses, CC BY-SA 3.0) in two loose rings round the open square where the old father stands, every house
turned to face the square, with a smithy (the forge of the story), a storehouse, a farmstead and a corral at the edge.
Positions are metres from the anchor of the place (x east, z south); the server stands each building on the lowest
ground under its plot. Deterministic.
"""
import json
import math
import os
import random
import struct
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from building_sink import sink_field  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
ZEROAD = "media/models/architecture/zeroad/"
OUT = os.path.join(ROOT, "buildings", "hunter_village.yaml")


def extent(name):
    with open(os.path.join(ROOT, ZEROAD + name + ".glb"), "rb") as handle:
        data = handle.read()
    doc = json.loads(data[20:20 + struct.unpack("<I", data[12:16])[0]])
    box = [a for a in doc["accessors"] if "max" in a][0]
    return [hi - lo for lo, hi in zip(box["min"], box["max"])]   # width, height, depth


# The houses are 20 % larger than the 0 A.D. proportions the village first used, so that a standing character walks
# through the gate of a house without stooping: footprints, heights and the rings they stand on grow by this factor.
HOUSE_SCALE = 1.2

rng = random.Random(2650)
rows = []

# --- the irrigation canal of tools/build_hunter_canals.py runs through the village; nothing but the bridges stands in its
# trench. The terrain patch of the place (places/hunter.yaml): 5 m pixels, decimetres above the anchor.
PATCH_M, PATCH_OFFSET = 10000.0, (1149.0, 964.0)
GROUND = (np.array(Image.open(os.path.join(ROOT, "media/terrain/hunter_region_height.png"))).astype(float) - 32768) / 10.0
DRY_M = -0.3


def ground_at(x, z):
    """Bilinear, as the server samples the patch."""
    u, v = ((c - o + PATCH_M / 2.0) / PATCH_M * GROUND.shape[0] - 0.5 for c, o in zip((x, z), PATCH_OFFSET))
    i, k = int(u), int(v)
    a, b = u - i, v - k
    q = GROUND[k:k + 2, i:i + 2]
    return float((q[0, 0] * (1 - a) + q[0, 1] * a) * (1 - b) + (q[1, 0] * (1 - a) + q[1, 1] * a) * b)


def dry(x, z, radius):
    steps = int(radius / 2.0) + 1
    return all(ground_at(x + i * radius / steps, z + k * radius / steps) > DRY_M
               for i in range(-steps, steps + 1) for k in range(-steps, steps + 1)
               if i * i + k * k <= steps * steps)


def free_spot(x, z, radius, taken):
    """The nearest dry spot to (x, z) that keeps clear of the circles `taken` (x, z, radius)."""
    for r in range(0, 120, 2):
        for k in range(max(1, int(r * 2.0))):
            angle = k * 2.0 * math.pi / max(1, int(r * 2.0))
            cx, cz = x + r * math.cos(angle), z + r * math.sin(angle)
            if dry(cx, cz, radius) and all(math.hypot(cx - tx, cz - tz) >= radius + tr for tx, tz, tr in taken):
                return cx, cz
    raise SystemExit("no dry ground near %.0f, %.0f" % (x, z))


# the bridges: where each crosses the middle of the trench, found along the normal of the canal
CANAL_NORMAL = (0.75, -0.66)      # across the canal (it runs from north-west to south-east)
BRIDGE_LENGTH_M, BRIDGE_WIDTH_M = 44.0, 4.0


def crossing(z):
    x = 12.0 + 0.88 * z
    wet = [t / 2.0 for t in range(-60, 61) if ground_at(x + t / 2.0 * CANAL_NORMAL[0], z + t / 2.0 * CANAL_NORMAL[1]) < DRY_M]
    middle = (min(wet) + max(wet)) / 2.0
    assert max(wet) - min(wet) <= BRIDGE_LENGTH_M - 3.0, (z, max(wet) - min(wet))
    return x + middle * CANAL_NORMAL[0], z + middle * CANAL_NORMAL[1]


bridges = [crossing(z) for z in (-48.0, 0.0, 48.0)]
# no house on a bridge or on its two landings
taken_by_bridges = [(x + t * CANAL_NORMAL[0], z + t * CANAL_NORMAL[1], 4.0) for x, z in bridges for t in range(-28, 29, 4)]


def span(footprint):
    return max(footprint) / 2.0 + 1.0


def put(name, x, z, footprint, height, jitter=8.0):
    dx, dy, dz = extent(name)
    # the front (+Z of the model) faces the square at the middle
    face = math.atan2(-x, z)                                       # bearing of the direction towards the origin
    bearing = (math.degrees(math.atan2(-x, z)) + rng.uniform(-jitter, jitter)) % 360.0
    w, d = footprint
    if name != "pers_corral":
        w, d, height = w * HOUSE_SCALE, d * HOUSE_SCALE, height * HOUSE_SCALE
        x, z = x * HOUSE_SCALE, z * HOUSE_SCALE
    s_all = math.sqrt((w / dx) * (d / dz))
    scale = [w / dx, min(max(height / dy, 0.85 * s_all), 1.15 * s_all), d / dz]
    rows.append((x, z, ZEROAD + name + ".glb", bearing, scale, (w, d)))


# an inner ring of households round the square (small courtyard houses, the common ED type),
# an outer ring of larger compounds and the yards
for k in range(10):
    angle = math.radians(k * 36.0 + rng.uniform(-6, 6))
    radius = 34.0 + rng.uniform(-3, 6)
    name = rng.choice(["pers_house_c", "pers_house_d", "pers_house_d"])
    put(name, radius * math.sin(angle), -radius * math.cos(angle), (rng.uniform(8.5, 11.0), rng.uniform(9.0, 11.5)), rng.uniform(6.0, 7.5))
for k in range(7):
    angle = math.radians(k * 51.0 + 18.0 + rng.uniform(-8, 8))
    radius = 58.0 + rng.uniform(-4, 7)
    name = rng.choice(["pers_house_a", "pers_house_b", "pers_house_c"])
    put(name, radius * math.sin(angle), -radius * math.cos(angle), (rng.uniform(11.0, 14.0), rng.uniform(11.5, 14.5)), rng.uniform(7.5, 9.5))
# the smithy of the story, a storehouse, a farmstead and a corral at the edge, away from the square
put("pers_workshop", -56.0, 42.0, (15.0, 12.0), 8.0, 3.0)
put("pers_storehouse", 58.0, 40.0, (10.0, 12.0), 7.0, 3.0)
put("pers_farmstead", 8.0, 92.0, (16.0, 16.0), 8.0, 3.0)
put("pers_corral", -80.0, -30.0, (15.0, 8.0), 3.5, 3.0)


def house_dry(x, z, footprint):
    """The plot and the doorstep in front of it (towards the square) are dry."""
    length = math.hypot(x, z) or 1.0
    step = footprint[1] / 2.0 + 2.5
    return dry(x, z, span(footprint)) and dry(x - x / length * step, z - z / length * step, 2.0)


def clear_of_bridges(x, z, footprint):
    return all(math.hypot(x - bx, z - bz) >= span(footprint) + br for bx, bz, br in taken_by_bridges)


wet_rows = [i for i, r in enumerate(rows) if not (house_dry(r[0], r[1], r[5]) and clear_of_bridges(r[0], r[1], r[5]))]
taken = taken_by_bridges + [(r[0], r[1], span(r[5])) for i, r in enumerate(rows) if i not in wet_rows]
for i in wet_rows:
    x, z, model, bearing, scale, footprint = rows[i]
    radius = span(footprint)
    blocked = list(taken)
    while True:
        nx, nz = free_spot(x, z, radius, blocked)
        if house_dry(nx, nz, footprint):
            break
        blocked.append((nx, nz, 0.5))
    # turned to face the square from where it stands now
    turn = math.degrees(math.atan2(-nx, nz)) - math.degrees(math.atan2(-x, z))
    rows[i] = (nx, nz, model, (bearing + turn) % 360.0, scale, footprint)
    taken.append((nx, nz, radius))
print("%d buildings moved out of the canal" % len(wet_rows))

# --- the palisade round the village: the wooden wall of 0 A.D. (props/palisade_rocks_*, CC BY-SA 3.0), with a gate where the road
# to Uruk leaves the village. The pieces are half the size of the original (a stake wall of about three metres) and stand
# round the farthest building; the gate (open: tools/build_palisade_gate.py) lies on the bearing of the first waypoint of the
# road (places/hunter_road.yaml, hunter_road_1). Walls block walking by round colliders of the footprint's depth.
FENCE_SCALE = 0.5
FENCE_THICKNESS_M = 2.6               # footprint depth: round colliders of 1.3 m touching one another
ROAD_BEARING = 126.7                  # towards hunter_road_1, the way to Uruk
PIECES = (("palisade_long", 15.57), ("palisade_long", 15.57), ("palisade_medium", 11.14), ("palisade_short", 6.22))
GATE_MODEL, GATE_WIDTH = "palisade_gate_open", 16.93
# Each piece is sunk by the clay skirt of the 0 A.D. model (tools/building_sink.py), at the size it is drawn in.
# the palisade encloses the homes; the farmstead, the corral and the fields stand outside it
reach = max(math.hypot(x, z) + max(fw, fd) / 2.0 for x, z, model, _, _, (fw, fd) in rows if model.startswith(ZEROAD + "pers_house_"))
fence_radius = reach + 14.0
fence = []                            # x, z, model, bearing, scale, footprint, passable
gate_width = GATE_WIDTH * FENCE_SCALE


def gate_dry(bearing):
    a = math.radians(bearing)
    return dry(fence_radius * math.sin(a), -fence_radius * math.cos(a), gate_width / 2.0 + 1.0)


# the canal leaves the village on the road's side: the gate stands on the dry ground nearest to the road
GATE_BEARING = next(ROAD_BEARING + s * k for k in range(0, 181) for s in (1, -1) if gate_dry(ROAD_BEARING + s * k))
fence_rng = random.Random(2652)
arc = 2.0 * math.pi * fence_radius - gate_width
lengths, total = [], 0.0
while total < arc:
    name, size = fence_rng.choice(PIECES)
    lengths.append((name, size * FENCE_SCALE))
    total += size * FENCE_SCALE
# the last piece is dropped when the ring is shorter than it needs, and every piece is stretched along the wall to fit exactly
while total - lengths[-1][1] >= arc:
    total -= lengths.pop()[1]
stretch = arc / total
bearing = GATE_BEARING + math.degrees((gate_width / 2.0) / fence_radius)
fence.append((fence_radius * math.sin(math.radians(GATE_BEARING)), -fence_radius * math.cos(math.radians(GATE_BEARING)),
              GATE_MODEL, GATE_BEARING, [FENCE_SCALE] * 3, (gate_width, FENCE_THICKNESS_M), True))
for name, length in lengths:
    arc_deg = math.degrees(length * stretch / fence_radius)
    middle = math.radians(bearing + arc_deg / 2.0)
    full = dict(PIECES)[name]
    fence.append((fence_radius * math.sin(middle), -fence_radius * math.cos(middle), name, math.degrees(middle) % 360.0,
                  [FENCE_SCALE * stretch, FENCE_SCALE, FENCE_SCALE], (length * stretch, FENCE_THICKNESS_M), False))
    bearing += arc_deg

# the canal flows through the wall: pieces that would stand in its trench are left out
fence = [f for f in fence if all(ground_at(f[0] + t * math.cos(math.radians(f[3])), f[1] - t * math.sin(math.radians(f[3]))) > DRY_M
                                 for t in (-f[5][0] / 2.0, 0.0, f[5][0] / 2.0))]
assert any(f[2] == GATE_MODEL for f in fence), "the gate stands in the canal"

# --- the working village beside the houses: the granary, the date orchards and the barley plots.
# A southern Mesopotamian village lived from barley, dates, sheep and goats, fish and reeds (HR §3, §7):
# grain in a storehouse, palms in a kiri orchard and small irrigated plots at the edge, not a park.
decor = []   # model file, x, z, yaw, footprint, sink, passable


def decorate(model, x, z, yaw, footprint, sink=0.0, passable=False):
    others = taken_by_bridges + [(r[0], r[1], span(r[5])) for r in rows] + [(d[1], d[2], min(d[4]) / 2.0) for d in decor]
    if not dry(x, z, span(footprint)):
        x, z = free_spot(x, z, span(footprint), others)
    decor.append((model, x, z, yaw, footprint, sink, passable))


decorate("grain_storage.glb", 25.0, -10.0, 250.0, (6.67, 20.0), 0.05)
for k, name in enumerate(("orchard_date_a", "orchard_date_b", "orchard_date_c")):
    angle = math.radians(10.0 + k * 120.0)
    decorate(name + ".glb", 115.0 * math.sin(angle), -115.0 * math.cos(angle), math.degrees(angle), (9.75, 10.05), 0.0, True)
for row in range(2):
    for column in range(4):
        name = ("field_barley_green", "field_barley_ripe", "field_fallow", "field_barley_green")[column]
        decorate(name + ".glb", 18.0 + column * 12.0, -135.0 - row * 12.0, 0.0, (10.0, 10.0), 0.05, True)

# the trader stands in front of one of the inner-ring houses, between it and the square; the well is on the square
trader_house = rows[2]
tx, tz = trader_house[0], trader_house[1]
length = math.hypot(tx, tz)
step = trader_house[5][1] / 2.0 + 2.4
trader = (tx - tx / length * step, tz - tz / length * step)
if not dry(*trader, 3.0):
    raise SystemExit("the trader stands in the canal")
occupied = taken_by_bridges + [(r[0], r[1], span(r[5])) for r in rows] + [(trader[0], trader[1], 3.0)]
well = free_spot(5.0, 3.0, 3.0, occupied)
# the trader's stall (tools/../models-src/architecture/village_stall.py) stands beside him, its front towards the square
tangent = (-trader[1] / math.hypot(*trader), trader[0] / math.hypot(*trader))
stall = (trader[0] + tangent[0] * 2.8, trader[1] + tangent[1] * 2.8)
stall_yaw = math.degrees(math.atan2(-stall[0], stall[1])) % 360.0


def locate(x, z):
    return "{from: hunter_village, bearing_deg: %.2f, distance_m: %.2f, tolerance_m: 0}" % (
        math.degrees(math.atan2(x, -z)) % 360.0, math.hypot(x, z))


with open(os.path.join(ROOT, "places", "hunter_village_extras.yaml"), "w") as extra:
    extra.write("# The trader's spot, the stall, the well and the gate of the old father's village (written by tools/build_village.py; do not edit).\n\n")
    extra.write("- id: hunter_village_trader\n  kind: landmark\n  name_key: place.hunter_village_trader\n  radius_m: 4\n")
    extra.write("  locate: %s\n  requires:\n    max_slope_deg: 45\n\n" % locate(*trader))
    extra.write("- id: hunter_village_well\n  kind: landmark\n  name_key: place.hunter_village_well\n  radius_m: 4\n")
    extra.write("  locate: %s\n  structure:\n    model: media/models/architecture/uruk_well.glb\n    visible_m: 500\n" % locate(*well))
    extra.write("  requires:\n    max_slope_deg: 45\n\n")
    extra.write("- id: hunter_village_stall\n  kind: landmark\n  name_key: place.hunter_village_stall\n  radius_m: 4\n")
    extra.write("  locate: %s\n  structure:\n    model: media/models/architecture/village_stall.glb\n    yaw_deg: %.1f\n    visible_m: 500\n" % (locate(*stall), stall_yaw))
    extra.write("  requires:\n    max_slope_deg: 45\n\n")
    gate = (fence_radius * math.sin(math.radians(GATE_BEARING)), -fence_radius * math.cos(math.radians(GATE_BEARING)))
    extra.write("- id: hunter_village_gate\n  kind: landmark\n  name_key: place.hunter_village_gate\n  radius_m: 3\n")
    extra.write("  locate: %s\n  requires:\n    max_slope_deg: 45\n" % locate(*gate))

with open(os.path.join(ROOT, "places", "hunter_village_bridges.yaml"), "w") as places:
    places.write("# The wooden bridges over the canal in the old father's village (written by tools/build_village.py; do not edit).\n\n")
    yaw = math.degrees(math.atan2(-CANAL_NORMAL[1], CANAL_NORMAL[0]))
    for number, (x, z) in enumerate(bridges, 1):
        places.write("- id: hunter_village_bridge_%d\n  kind: landmark\n  name_key: place.hunter_village_bridge\n  radius_m: 4\n" % number)
        places.write("  locate: %s\n  structure:\n    model: media/models/architecture/zeroad/village_bridge.glb\n" % locate(x, z))
        places.write("    yaw_deg: %.1f\n    ground_m: [%g, 0]\n    deck: {length_m: %g, width_m: %g}\n    visible_m: 900\n"
                     % (yaw, -BRIDGE_LENGTH_M / 2.0, BRIDGE_LENGTH_M, BRIDGE_WIDTH_M))
        places.write("  requires:\n    max_slope_deg: 45\n\n")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as out:
    out.write("# The village of the hunter's old father: 0 A.D. Persian houses round the square (written by tools/build_village.py;\n")
    out.write("# do not edit). Format: ishtaria-protocol schemas/datadisk.schema.json, $defs/buildings.\n")
    out.write("place: hunter_village\nitems:\n")
    for x, z, model, bearing, scale, (w, d) in rows:
        out.write(f"  - {{model: {model}, x: {x:.2f}, z: {z:.2f}, yaw_deg: {bearing:.1f}, "
                  f"scale: [{scale[0]:.3f}, {scale[1]:.3f}, {scale[2]:.3f}], footprint: [{w:.2f}, {d:.2f}]{sink_field(model, 1.0 if model.endswith("pers_corral.glb") else HOUSE_SCALE)}}}\n")
    for x, z, name, bearing, scale, (w, d), passable in fence:
        out.write(f"  - {{model: {ZEROAD}{name}.glb, x: {x:.2f}, z: {z:.2f}, yaw_deg: {bearing:.1f}, "
                  f"scale: [{scale[0]:.3f}, {scale[1]:.3f}, {scale[2]:.3f}], footprint: [{w:.2f}, {d:.2f}]{sink_field(name, FENCE_SCALE)}"
                  f"{', passable: true' if passable else ''}}}\n")
    for model, x, z, yaw, (w, d), sink, passable in decor:
        out.write(f"  - {{model: media/models/architecture/{model}, x: {x:.2f}, z: {z:.2f}, yaw_deg: {yaw:.1f}, "
                  f"scale: [1.000, 1.000, 1.000], footprint: [{w:.2f}, {d:.2f}], sink_m: {sink:g}"
                  f"{', passable: true' if passable else ''}}}\n")
print(f"{OUT}: {len(rows)} buildings, {len(fence)} pieces of the palisade (radius {fence_radius:.0f} m) and {len(decor)} fields and orchards")

# --- the families of the houses: a man, a woman, an old man, an old woman and two children at each of the homes
# (the houses a-d; the smithy, storehouse, farmstead and corral are not homes). Each home is a landmark in front of the
# door, towards the square, where its people stand and wander about.
FOLK = [  # role, model, pack, skin, radius, speed, pause, tags
    ("man", "crowd_fisherman", "survivors", "survivorMaleB", 14, 1.0, 4, "[crowd, villager]"),
    ("woman", "crowd_young_woman", "retro", "humanFemaleA", 14, 0.95, 4, "[crowd, villager]"),
    ("old_man", "crowd_old_man", "retro", "humanMaleA", 8, 0.48, 6, "[crowd, villager, elder]"),
    ("old_woman", "crowd_grandmother", "retro", "humanFemaleA", 8, 0.42, 8, "[crowd, villager, elder]"),
    ("boy", "crowd_boy_8", "protagonists", "criminalMaleA", 20, 2.2, 1.5, "[crowd, villager, child]"),
    ("girl", "crowd_girl_8", "retro", "humanFemaleA", 20, 2.0, 2, "[crowd, villager, child]"),
]
mothers = random.Random(2651)     # about one woman in three of the village is with child
homes = [r for r in rows if os.path.basename(r[2]).startswith("pers_house_")]
with open(os.path.join(ROOT, "places", "hunter_village_homes.yaml"), "w") as places, \
        open(os.path.join(ROOT, "npcs", "hunter_village_folk.yaml"), "w") as folk:
    places.write("# The doorsteps of the homes of the old father's village (written by tools/build_village.py; do not edit).\n\n")
    folk.write("# The families of the village: a man, a woman, an old man, an old woman and two children at every home\n"
               "# (written by tools/build_village.py; do not edit). Looks and portraits are those of the crowd of Uruk.\n\n")
    for number, (x, z, model, bearing, scale, (w, d)) in enumerate(homes, 1):
        length = math.hypot(x, z)
        step = d / 2.0 + 2.5
        door = (x - x / length * step, z - z / length * step)      # in front of the door, towards the square
        home = "hunter_home_%02d" % number
        places.write("- id: %s\n  kind: landmark\n  name_key: place.hunter_home\n  radius_m: 3\n  locate: %s\n\n" % (home, locate(*door)))
        expecting = mothers.random() < 0.34
        for role, glb, pack, skin, radius, speed, pause, tags in FOLK:
            bio = "village_" + role
            if role == "woman" and expecting:
                glb, bio = "crowd_pregnant_woman", "village_pregnant_woman"
            # One elder knows where the first Gilgamesh tablet lies; all other village elders direct the player to him.
            dialogue = {"old_man": "gilgamesh_tablet_guide" if number == 1 else "gilgamesh_elder_referral",
                        "old_woman": "gilgamesh_elder_referral",
                        "boy": "crowd_child", "girl": "crowd_child"}.get(role, "crowd_passersby")
            # The families sleep at their doorstep at night; elders stay up until they can be knocked up.
            sleeps = dialogue in ("crowd_passersby", "crowd_child")
            folk.write(
                "- id: hv_h%02d_%s\n  name_key: npc.village_%s\n  place: %s\n"
                "  character: {pack: %s, skin: %s, model: media/models/%s.glb}\n"
                "  portrait: media/portraits/%s.jpg\n  dialogue: %s\n  bio_key: npc.%s.bio\n"
                "  movement: {kind: wander, radius_m: %g, speed_m_s: %g, pause_s: %g%s}\n  tags: %s\n\n"
                % (number, role, role, home, pack, skin, glb, glb, dialogue, bio, radius, speed, pause,
                   ", sleeps: true" if sleeps else "", tags.replace("]", ", doorstep]") if sleeps else tags))
print("%d homes, %d villagers" % (len(homes), len(homes) * len(FOLK)))
