#!/usr/bin/env python3
"""Fills the city of Uruk with people, workshops and beasts.

    tools/build_population.py

Reads the plan of the city (tools/data/uruk_city.json: the houses, streets, markets, gates) and the looks of the
townsfolk already defined (npcs/crowd.yaml, npcs/historical.yaml), and writes:

  * places/uruk_households.yaml - the doorstep of every chosen house as a place;
  * npcs/uruk_households.yaml - a family at each of them (man and woman, children by chance, an elder now and then),
    wandering about the door and sleeping at night: the city is not empty between the markets;
  * places/uruk_life.yaml - the caravan station by the Ishtar Gate, smithies taken from the plan, the livestock market;
  * npcs/uruk_life.yaml - craftsmen (smiths, potters, weavers, brewers, bakers), vendors, priests and scribes, guards,
    boatmen, farmers, water carriers, carters and herders;
  * buildings/uruk_life.yaml - the caravan and the wagon standing at the station;
  * the names of the new places in i18n/en.yaml and i18n/cs.yaml (between markers).

Homes are chosen per quarter, the houses nearest the wide streets first, `HOMES_PER_QUARTER` of them: a quarter's
population is a sample, not every house, so that the server keeps a sane number of wandering characters (one constant
raises it). Looks, portraits and biography keys are those of the townsfolk already in the disk; only the place names are
new. Deterministic.
"""
import json
import math
import os
import random
import struct

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PLAN = os.path.join(HERE, "data", "uruk_city.json")

HOMES_PER_QUARTER = 20          # a sample of the houses: raise it for a fuller city (the server's load grows with it)
FAMILY_SEED = 2701
SMITHIES = 8
BEGIN = "# BEGIN uruk life (written by tools/build_population.py; do not edit)"
END = "# END uruk life"


def r1(value):
    return round(value, 2)


def locate(x, z, tolerance=0):
    bearing = math.degrees(math.atan2(x, -z)) % 360.0
    return "{from: uruk, bearing_deg: %.2f, distance_m: %.1f, tolerance_m: %g}" % (bearing, math.hypot(x, z), tolerance)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def unit(a):
    length = math.hypot(*a) or 1.0
    return (a[0] / length, a[1] / length)


def along(points, distance):
    """The point `distance` metres along a polyline, and its direction."""
    for a, b in zip(points, points[1:]):
        step = math.dist(a, b)
        if distance <= step:
            t = distance / step
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), unit(sub(b, a))
        distance -= step
    return tuple(points[-1]), unit(sub(points[-1], points[-2]))


def look(entries, name):
    for entry in entries:
        if entry.get("id") == name:
            return entry
    raise KeyError(name)


def character(entry):
    c = entry["character"]
    model = c.get("model")
    parts = ["pack: %s" % c["pack"], "skin: %s" % c["skin"]]
    if model:
        parts.append("model: %s" % model)
    return "{" + ", ".join(parts) + "}"


def npc(ident, entry, place, dialogue, movement, tags, name_key=None, bio_key=None, portrait=True):
    radius, speed, pause, sleeps = movement
    lines = ["- id: %s" % ident,
             "  name_key: %s" % (name_key or entry["name_key"]),
             "  place: %s" % place,
             "  character: %s" % character(entry)]
    if portrait and entry.get("portrait"):
        lines.append("  portrait: %s" % entry["portrait"])
    lines += ["  dialogue: %s" % dialogue,
              "  bio_key: %s" % (bio_key or entry["bio_key"]),
              "  movement: {kind: wander, radius_m: %g, speed_m_s: %g, pause_s: %g%s}" % (
                  radius, speed, pause, ", sleeps: true" if sleeps else ""),
              "  tags: [%s]" % ", ".join(tags),
              ""]
    return "\n".join(lines)


def place(ident, name_key, where, parent="uruk", radius=3, extra=""):
    lines = ["- id: %s" % ident, "  kind: landmark", "  name_key: %s" % name_key]
    if parent:
        lines.append("  parent: %s" % parent)
    lines.append("  radius_m: %g" % radius)
    lines.append("  locate: %s" % where)
    if extra:
        lines.append(extra)
    lines += ["  requires:", "    max_slope_deg: 45", ""]
    return "\n".join(lines)


def main():
    plan = json.load(open(PLAN))
    houses, districts, streets = plan["houses"], plan["districts"], plan["streets"]
    crowd = yaml.safe_load(open(os.path.join(ROOT, "npcs", "crowd.yaml")))
    historical = yaml.safe_load(open(os.path.join(ROOT, "npcs", "historical.yaml")))
    workshops = yaml.safe_load(open(os.path.join(ROOT, "npcs", "workshops.yaml")))
    r = random.Random(FAMILY_SEED)

    # the wide streets: homes near them are met first by a walker
    wide = [p for st in streets if st["width"] >= 10.0 for p in st["pts"]]

    def near_wide(p):
        return min(math.hypot(p[0] - q[0], p[1] - q[1]) for q in wide)

    looks = {
        "man": ["crowd_carpenter", "crowd_fisherman", "crowd_baker", "crowd_shepherd", "crowd_copper_merchant",
                "crowd_textile_merchant", "crowd_spearman"],
        "woman": ["crowd_young_woman", "crowd_market_woman", "crowd_washwoman", "crowd_pregnant_woman"],
        "old_man": ["crowd_old_man"],
        "old_woman": ["crowd_grandmother"],
        "boy": ["crowd_boy_8", "crowd_apprentice_boy"],
        "girl": ["crowd_girl_8", "crowd_teen_girl"],
        "toddler": ["crowd_toddler_boy"],
    }
    by_id = {entry["id"]: entry for entry in crowd}

    home_places, household_npcs = [], []
    number = 0
    for district in districts:
        a, b, c, d = district["rect"]
        x0, x1, z0, z1 = min(a, b), max(a, b), min(c, d), max(c, d)
        inside = [h for h in houses if x0 <= h[0] < x1 and z0 <= h[1] < z1]
        doors = [add((h[0], h[1]), mul((h[2], h[3]), h[5] / 2.0 + 1.6)) for h in inside]
        order = sorted(range(len(inside)), key=lambda k: near_wide(doors[k]))
        for k in order[:HOMES_PER_QUARTER]:
            number += 1
            home = "uruk_home_%04d" % number
            door = doors[k]
            home_places.append(place(home, "place.uruk_home", locate(*door)))
            family = [("man", "crowd_passersby", (14, 1.0, 5.0, True)), ("woman", "crowd_passersby", (12, 0.9, 6.0, True))]
            for _ in range(r.choices((0, 1, 2, 3, 4), weights=(22, 30, 25, 16, 7))[0]):
                role = r.choice(("boy", "girl", "toddler"))
                family.append((role, "crowd_child", (24, 2.1, 2.0, True) if role != "toddler" else (10, 1.2, 3.0, True)))
            if r.random() < 0.3:
                family.append((r.choice(("old_man", "old_woman")), "crowd_passersby", (7, 0.45, 8.0, False)))
            for slot, (role, dialogue, movement) in enumerate(family):
                entry = by_id[r.choice(looks[role])]
                household_npcs.append(npc("crowd_%s_%s_%d" % (home, role, slot), entry, home, dialogue, movement,
                                          ["crowd", "citizen", "doorstep", "uruk"]))

    # ---- the working city: places of its own
    life_places, life_npcs, buildings = [], [], []
    gates = {g["name"]: g for g in plan["gates"]}
    avenues = {st["name"]: st["pts"] for st in streets if st["name"].startswith("avenue_")}

    # the caravan station inside the Ishtar Gate
    at, direction = along(avenues["avenue_ishtar"], 170.0)
    side = (-direction[1], direction[0])
    station = add(at, mul(side, 34.0))
    life_places.append(place("uruk_carters_yard", "place.uruk_carters_yard", locate(*station), radius=25))
    # ox carts, not the camel caravan: the camel is a beast of the later millenniums in Mesopotamia
    for dx, dz, yaw in ((0.0, 0.0, 90.0), (9.0, 5.0, 210.0)):
        buildings.append("  - {model: media/models/wagon.glb, x: %.2f, z: %.2f, yaw_deg: %.1f, scale: [1.0, 1.0, 1.0], footprint: [3.39, 1.74], sink_m: 0}"
                         % (dx, dz, yaw))
    for k in range(3):
        entry = by_id["crowd_caravaneer"]
        life_npcs.append(npc("crowd_uruk_carter_%d" % (k + 1), entry, "uruk_carters_yard", "crowd_passersby",
                             (10, 0.9, 6.0, True), ["crowd", "carter", "uruk"]))

    # smithies drawn from the plan's smith houses
    smith = look(workshops, "smith_furnace")
    smith_houses = [h for h in houses if int(h[10]) == 1]
    smith_houses.sort(key=lambda h: near_wide((h[0], h[1])))
    for k in range(SMITHIES):
        h = smith_houses[int(len(smith_houses) * (k + 0.5) / SMITHIES)]
        spot = add((h[0], h[1]), mul((h[2], h[3]), h[5] / 2.0 + 3.0))
        name = "uruk_smithy_%02d" % (k + 4)     # 1-3 already stand in places/workshops.yaml
        life_places.append(place(name, "place.uruk_smithy", locate(*spot), radius=10))
        life_npcs.append(npc("crowd_smith_%02d" % (k + 4), smith, name, "smith", (6, 0.7, 12.0, False),
                             ["craftsman", "smith", "uruk"]))

    # the livestock market inside the river gate, with herds
    at, direction = along(avenues["avenue_river"], 140.0)
    side = (-direction[1], direction[0])
    market = add(at, mul(side, 48.0))
    life_places.append(place("uruk_livestock_market", "place.uruk_livestock_market", locate(*market), radius=60,
                             extra="  wildlife:\n    radius_m: 150\n    density: 5.0\n    fauna:\n"
                                   "      - {id: animal.sheep, weight: 8}\n      - {id: zeroad.sheep, weight: 4}\n"
                                   "      - {id: animal.goat, weight: 7}\n      - {id: zeroad.goat, weight: 4}\n"
                                   "      - {id: animal.cow, weight: 4}\n      - {id: animal.donkey, weight: 3}\n"
                                   "      - {id: animal.pig, weight: 2}"))
    for k, role in enumerate(("crowd_shepherd", "crowd_shepherd", "crowd_market_woman")):
        entry = by_id[role]
        life_npcs.append(npc("crowd_uruk_herder_%d" % (k + 1), entry, "uruk_livestock_market", "crowd_passersby",
                             (16, 0.9, 5.0, False), ["crowd", "herder", "uruk"]))

    # vendors at the markets, priests and scribes at the temples, guards, boatmen, farmers, water carriers
    stations = [
        ("uruk_market", "crowd_market_woman", "crowd_passersby", ("crowd", "vendor", "uruk"), 2),
        ("uruk_market", "crowd_textile_merchant", "crowd_passersby", ("crowd", "vendor", "uruk"), 1),
        ("uruk_market", "crowd_copper_merchant", "crowd_passersby", ("crowd", "vendor", "uruk"), 1),
        ("uruk_market", "crowd_caravaneer", "crowd_passersby", ("crowd", "vendor", "uruk"), 1),
        ("uruk_market", "crowd_baker", "crowd_passersby", ("crowd", "vendor", "uruk"), 1),
        ("uruk_market", "crowd_washwoman", "crowd_passersby", ("crowd", "vendor", "uruk"), 1),
        ("eanna_temple", "crowd_priest_minor", "crowd_passersby", ("crowd", "priest", "uruk"), 2),
        ("eanna_temple", "crowd_court_official", "crowd_passersby", ("crowd", "scribe", "uruk"), 1),
        ("ishtar_temple", "crowd_priest_minor", "crowd_passersby", ("crowd", "priest", "uruk"), 2),
        ("uruk_palace", "crowd_spearman", "crowd_passersby", ("crowd", "guard", "uruk"), 2),
        ("uruk_palace", "crowd_court_official", "crowd_passersby", ("crowd", "official", "uruk"), 1),
        ("uruk_palace", "crowd_axeman", "crowd_passersby", ("crowd", "guard", "uruk"), 1),
        ("city_gate", "crowd_spearman", "crowd_passersby", ("crowd", "guard", "uruk"), 1),
        ("uruk_gate_river", "crowd_archer", "crowd_passersby", ("crowd", "guard", "uruk"), 1),
        ("processional_way", "crowd_slinger", "crowd_passersby", ("crowd", "guard", "uruk"), 1),
        ("uruk_harbour", "crowd_fisherman", "crowd_passersby", ("crowd", "boatman", "uruk"), 2),
        ("uruk_fields", "crowd_shepherd", "crowd_passersby", ("crowd", "farmer", "uruk"), 2),
    ]
    counter = {}
    for where, role, dialogue, tags, count in stations:
        entry = by_id[role]
        for _ in range(count):
            counter[where] = counter.get(where, 0) + 1
            life_npcs.append(npc("crowd_%s_worker_%02d" % (where, counter[where]), entry, where, dialogue,
                                 (12, 0.95, 5.0, True), list(tags)))

    for k, well in enumerate(yaml.safe_load(open(os.path.join(ROOT, "places", "uruk_wells.yaml")))[:10]):
        carrier = look(historical, "uruk_water_carrier")
        life_npcs.append(npc("crowd_uruk_well_carrier_%02d" % (k + 1), carrier, well["id"], "crowd_passersby",
                             (8, 0.9, 6.0, True), ["crowd", "water_carrier", "uruk"]))

    # ---- write
    open(os.path.join(ROOT, "places", "uruk_households.yaml"), "w").write(
        "# The doorsteps of the houses of Uruk with a family (written by tools/build_population.py; do not edit).\n\n"
        + "\n".join(home_places))
    open(os.path.join(ROOT, "npcs", "uruk_households.yaml"), "w").write(
        "# The families of Uruk: at every home of places/uruk_households.yaml (written by tools/build_population.py;\n"
        "# do not edit). Looks, portraits and biographies are those of the townsfolk of npcs/crowd.yaml.\n\n"
        + "\n".join(household_npcs))
    open(os.path.join(ROOT, "places", "uruk_life.yaml"), "w").write(
        "# The working places of Uruk: caravan station, smithies, livestock market (written by tools/build_population.py;\n"
        "# do not edit).\n\n" + "\n".join(life_places))
    open(os.path.join(ROOT, "npcs", "uruk_life.yaml"), "w").write(
        "# Craftsmen, vendors, priests, guards, boatmen, carters and herders of Uruk (written by\n"
        "# tools/build_population.py; do not edit).\n\n" + "\n".join(life_npcs))
    open(os.path.join(ROOT, "buildings", "uruk_life.yaml"), "w").write(
        "# The ox carts at the carters' yard of Uruk (written by tools/build_population.py; do not edit).\n"
        "place: uruk_carters_yard\nitems:\n" + "\n".join(buildings) + "\n")

    entries = {"place.uruk_home": ("House of Uruk", "Dům v Uruku"),
               "place.uruk_carters_yard": ("Carters' yard", "Povoznický dvůr"),
               "place.uruk_livestock_market": ("Livestock market", "Trh s dobytkem")}
    for index, language in ((0, "en"), (1, "cs")):
        path = os.path.join(ROOT, "i18n", language + ".yaml")
        text = open(path, encoding="utf-8").read()
        start, end = text.find(BEGIN), text.find(END)
        if start >= 0 and end > start:
            text = text[:start].rstrip("\n") + "\n" + text[end + len(END):].lstrip("\n")
        block = [BEGIN] + ["%s: %s" % (key, json.dumps(entries[key][index], ensure_ascii=False)) for key in sorted(entries)] + [END]
        open(path, "w", encoding="utf-8").write(text.rstrip("\n") + "\n\n" + "\n".join(block) + "\n")

    print("%d homes, %d family members; %d working places, %d workers; %d buildings"
          % (number, len(household_npcs), len(life_places), len(life_npcs), len(buildings)))


if __name__ == "__main__":
    main()
