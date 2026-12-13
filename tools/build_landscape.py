#!/usr/bin/env python3
"""Build the terrain patch of a place from open elevation data (ADR 0013).

The relief around the site is real: the Copernicus DEM (GLO-30, 30 m), downloaded from the
public AWS bucket. OpenStreetMap (Overpass `api/map`) supplies the modern hydrography and the
archaeological footprints, kept in the cache and reported against the historical course.

The water is carved back to the Early Dynastic system (c. 2700 BCE, see
research/URUK_WATER_SYSTEM.md): the Euphrates as a meandering branch east of the city (never
hugging the wall), the ring canal in an abandoned river arm just outside the wall that the
magnetogram documents, a short canal at every gate, and the irrigation network of the
region. The wall outline is the OSM survey. The channel has moved away since, but the
relief of the floodplain stayed. Heights are written relative to the anchor: 0x8000 is the
anchor's height, one step is a decimetre. The water mask is 0 for dry land, otherwise the
surface in decimetres above the anchor.

The patch uses the client's local frame: +x east and +z SOUTH (Godot is right-handed with +y up, so
a map with +x east has -z north; row 0 of the PNGs is the most northern row). The outline of the city wall
and of the Eanna precinct is also written in that frame to tools/data/ for the wall model
(models-src/architecture/uruk_walls.py), so both come from one source.

Usage: tools/build_landscape.py [SITE]      (default: uruk)
Requires: Pillow and numpy (system packages); writes media/terrain/ and caches sources
in tools/cache/ (never shipped: the DEM is ESA data, OSM is ODbL, see datadisk.yaml).
"""
import json
import math
import pathlib
import sys
import urllib.request

from PIL import Image
import numpy as np
import cv2
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "tools" / "cache"
TERRAIN = ROOT / "media" / "terrain"
DEMO = "https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_%s/%s.tif"
OVERPASS = "https://overpass-api.de/api/map?bbox=%.4f,%.4f,%.4f,%.4f"
USER_AGENT = "IshtariaDatadisk/0.2 (research; https://git.vitexsoftware.com/Ishtaria)"

SITES = {
    "uruk": {
        # Centre of the OSM archaeological-site polygon of Uruk (Warka), the disk's anchor.
        "anchor": (31.3228, 45.6389),
        "extent_m": 6000.0,
        "resolution_m": 10.0,
        # The Early Dynastic Euphrates branch east of the city, from EUPHRATES_WAYPOINTS below; the exact
        # course within a kilometre is a reconstruction, see research/URUK_WATER_SYSTEM.md.
        "river_width_m": 160.0,
        "river_bed_m": 3.8,
        "river_water_m": 3.2,
    },
}

METRES_PER_DEGREE_LAT = 110574.0
OUTLINES = {                     # OSM ways whose outline the wall model and the places need
    "wall": "1046022672",        # historic=citywalls
    "eanna": "1311535414",
    "ziggurat": "1311535415",
}


def metres_per_degree_lon(latitude):
    return 111320.0 * math.cos(math.radians(latitude))


def fetch(url, target):
    if target.is_file():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=280) as response, open(target, "wb") as out:
        out.write(response.read())
    return target


def dem_tiles(anchor, extent):
    """The Copernicus GLO-30 tiles covering the patch, keyed by tile bounds."""
    half_lat = extent / 2.0 / METRES_PER_DEGREE_LAT
    half_lon = extent / 2.0 / metres_per_degree_lon(anchor[0])
    west = int(math.floor(anchor[1] - half_lon))
    east = int(math.floor(anchor[1] + half_lon))
    south = int(math.floor(anchor[0] - half_lat))
    north = int(math.floor(anchor[0] + half_lat))
    tiles = []
    for lat in range(south, north + 1):
        for lon in range(west, east + 1):
            name = "N%02d_00_E%03d_00_DEM" % (lat, lon) if lat >= 0 else "S%02d_00_W%03d_00_DEM" % (-lat, -lon)
            folder = "Copernicus_DSM_COG_10_" + name
            file = fetch(DEMO % (folder, folder + "/" + name), CACHE / (name + ".tif"))
            image = Image.open(file)
            if image.mode != "F":
                raise SystemExit(f"{name}: unexpected DEM mode {image.mode}")
            data = np.asarray(image, dtype=np.float64)
            tiles.append((lon, lat, lon + 1, lat + 1, data))
    return tiles


def sample_dem(tiles, longitude, latitude):
    """Bilinear DEM sample in metres; tiles cover [lon, lon+1) x [lat, lat+1)."""
    for west, south, east, north, data in tiles:
        if west <= longitude < east and south <= latitude < north:
            x = (longitude - west) * data.shape[1]
            y = (north - latitude) * data.shape[0]
            return bilinear(data, x, y)
    raise SystemExit(f"DEM does not cover {latitude}, {longitude}")


def bilinear(grid, x, y):
    columns = grid.shape[1] - 1
    rows = grid.shape[0] - 1
    x = min(max(x, 0.0), columns)
    y = min(max(y, 0.0), rows)
    column = min(int(x), columns - 1)
    row = min(int(y), rows - 1)
    fx, fy = x - column, y - row
    upper = grid[row, column] * (1 - fx) + grid[row, column + 1] * fx
    lower = grid[row + 1, column] * (1 - fx) + grid[row + 1, column + 1] * fx
    return float(upper * (1 - fy) + lower * fy)


def box_blur(grid, radius_px):
    """A flat smoothing of the DEM: the local plain the river carves its bed into."""
    padded = np.pad(grid, radius_px, mode="edge")
    cumulative = padded.cumsum(0).cumsum(1)
    cumulative = np.pad(cumulative, ((1, 0), (1, 0)))
    size = 2 * radius_px + 1
    inner = (
        cumulative[size:, size:]
        - cumulative[:-size, size:]
        - cumulative[size:, :-size]
        + cumulative[:-size, :-size]
    )
    return inner / (size * size)


def window_extreme(grid, radius_px, func):
    """Separable running maximum/minimum over a (2r+1) square."""
    out = grid
    for axis in (0, 1):
        padded = np.pad(out, [(radius_px, radius_px) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        stack = [np.take(padded, range(k, k + out.shape[axis]), axis=axis) for k in range(2 * radius_px + 1)]
        out = func.reduce(stack)
    return out


def fill_trenches(grid, width_m, step):
    """A grey closing: the modern canals, drains and road cuts of the DEM (narrow trenches) are filled, since
    they did not exist in the Early Dynastic landscape; the broad relief and the tell are untouched."""
    radius = int(round(width_m / 2.0 / step))
    return window_extreme(window_extreme(grid, radius, np.maximum), radius, np.minimum)


def smoothstep(value):
    return value * value * (3.0 - 2.0 * value)


def distance_to_polyline(points, x, z):
    """Distance of every grid position to the polyline, in metres: rows are z, columns are x."""
    xx = x[None, :]
    zz = z[:, None]
    best = np.full((len(z), len(x)), math.inf)
    for (x1, z1), (x2, z2) in zip(points, points[1:]):
        length_sq = (x2 - x1) ** 2 + (z2 - z1) ** 2
        if length_sq == 0:
            continue
        t = np.clip(((xx - x1) * (x2 - x1) + (zz - z1) * (z2 - z1)) / length_sq, 0.0, 1.0)
        dx = xx - (x1 + t * (x2 - x1))
        dz = zz - (z1 + t * (z2 - z1))
        best = np.minimum(best, np.sqrt(dx * dx + dz * dz))
    return best


def write_png16(path, grid):
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.fromarray(np.clip(grid, 0, 65535).astype(np.uint16), mode="I;16")
    image.save(path)
    print(f"  {path.relative_to(ROOT)}: {image.size[0]}x{image.size[1]}, {path.stat().st_size} bytes")


def local_xz(anchor, lat, lon):
    """Client local frame of a coordinate: x east, z south, in metres from the anchor."""
    return ((lon - anchor[1]) * metres_per_degree_lon(anchor[0]), -(lat - anchor[0]) * METRES_PER_DEGREE_LAT)


def outlines(site, anchor, extent):
    """The OSM outlines of the wall, the Eanna precinct and the Anu ziggurat in the local frame."""
    import xml.etree.ElementTree as ET

    half_lat = extent / 2.0 / METRES_PER_DEGREE_LAT * 1.4
    half_lon = extent / 2.0 / metres_per_degree_lon(anchor[0]) * 1.4
    bbox = (anchor[1] - half_lon, anchor[0] - half_lat, anchor[1] + half_lon, anchor[0] + half_lat)
    root = ET.parse(fetch(OVERPASS % bbox, CACHE / f"osm_{site}.osm")).getroot()
    nodes = {node.get("id"): (float(node.get("lat")), float(node.get("lon"))) for node in root.findall("node")}
    result = {}
    for way in root.findall("way"):
        for name, way_id in OUTLINES.items():
            if way.get("id") == way_id:
                points = [nodes[ref.get("ref")] for ref in way.findall("nd") if ref.get("ref") in nodes]
                result[name] = [[round(v, 1) for v in local_xz(anchor, lat, lon)] for lat, lon in points]
    missing = sorted(set(OUTLINES) - set(result))
    if missing:
        raise SystemExit(f"OSM ways missing from the extract: {', '.join(missing)}")
    return result


def densify(points, spacing):
    """A closed outline cut into pieces of at most `spacing` metres (the corners stay)."""
    result = []
    for (x1, z1), (x2, z2) in zip(points, points[1:]):
        pieces = max(1, int(math.ceil(math.hypot(x2 - x1, z2 - z1) / spacing)))
        result += [(x1 + (x2 - x1) * k / pieces, z1 + (z2 - z1) * k / pieces) for k in range(pieces)]
    return result + [result[0]]


def write_outlines(site, shapes, ground, anchor_height, step):
    """tools/data/<site>_outlines.json: the outlines in the local frame, the wall densified with the height of the
    final terrain (metres above the anchor) at every point, so that the wall model can follow the relief."""
    size = ground.shape[0]

    def height(x, z):
        column = x / step + (size - 1) / 2.0
        row = z / step + (size - 1) / 2.0
        return bilinear(ground, column, row) - anchor_height

    result = {name: [list(p) for p in points] for name, points in shapes.items()}
    # the Anu ziggurat stands on the lowest ground under its footprint, so that its terrace never floats
    zig = shapes["ziggurat"]
    cx = sum(p[0] for p in zig[:-1]) / (len(zig) - 1)
    cz = sum(p[1] for p in zig[:-1]) / (len(zig) - 1)
    result["ziggurat_centre"] = [round(cx, 1), round(cz, 1)]
    result["ziggurat_base_h"] = round(min(height(x, z) for x, z in densify(zig, 8.0)) - 0.3, 2)
    result["wall"] = [[round(x, 1), round(z, 1), round(height(x, z), 2)] for x, z in densify(shapes["wall"], 30.0)]
    target = ROOT / "tools" / "data" / f"{site}_outlines.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(f"  {target.relative_to(ROOT)}: " + ", ".join(f"{name} {len(points)} points" for name, points in result.items() if name in OUTLINES))


# The Euphrates at Uruk in local metres (x east, z south), c. 2700 BCE. Adams (1981) puts the
# settlement of the Uruk and Jemdet Nasr periods on a Euphrates channel and reads levee and
# canal traces east of Warka; Jotheri et al. (2017) document repeated avulsions and an
# anastomosing network. The exact course within a kilometre is not recoverable, so this is a
# documented reconstruction: a meandering branch east of the city, at least 200 m from the
# wall, joined at the patch edges to the Early Dynastic course of build_world_map.py.
EUPHRATES_WAYPOINTS = [
    (1100.0, -3000.0), (1200.0, -2400.0), (1350.0, -1900.0), (1480.0, -1400.0),
    (1580.0, -900.0), (1660.0, -400.0), (1700.0, 0.0), (1650.0, 400.0),
    (1500.0, 800.0), (1350.0, 1200.0), (1300.0, 1600.0), (1450.0, 2200.0),
    (2000.0, 3000.0),
]


def chaikin(points, rounds=2):
    """Corner cutting: control points become a calm, bending line (the ends stay)."""
    for _ in range(rounds):
        cut = [points[0]]
        for a, b in zip(points, points[1:]):
            cut.append((0.75 * a[0] + 0.25 * b[0], 0.75 * a[1] + 0.25 * b[1]))
            cut.append((0.25 * a[0] + 0.75 * b[0], 0.25 * a[1] + 0.75 * b[1]))
        cut.append(points[-1])
        points = cut
    return points


def river_course():
    """The Euphrates east of Uruk as (x, z) points, smoothed from EUPHRATES_WAYPOINTS."""
    return chaikin(EUPHRATES_WAYPOINTS, 2)


def ring_course(wall, offset=90.0, wobble=22.0):
    """The canal just outside the wall, in the abandoned river arm the magnetogram shows: the wall
    outline pushed outwards, with a gentle wobble so that it is a watercourse, not a drawn ring.
    The outward normal is the one whose 10 m probe falls outside the wall polygon."""
    n = len(wall)
    polygon = np.array(wall, np.float32)
    out = []
    for i, (x, z) in enumerate(wall):
        x1, z1 = wall[(i - 1) % n]
        x2, z2 = wall[(i + 1) % n]
        tx, tz = x2 - x1, z2 - z1
        length = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / length, tx / length
        if cv2.pointPolygonTest(polygon, (float(x + nx * 10.0), float(z + nz * 10.0)), False) >= 0:
            nx, nz = -nx, -nz
        distance = offset + wobble * math.sin(i * 0.9) + 0.5 * wobble * math.sin(i * 2.3)
        out.append((x + nx * distance, z + nz * distance))
    return out + [out[0]]


def gate_stubs(ring):
    """A short canal from the ring canal to every gate of the city plan but the Ishtar Gate: the
    wall's water gates are where the city's canals meet the river system (URUK_CANALS.md)."""
    path = ROOT / "tools" / "data" / "uruk_city.json"
    if not path.exists():
        return []
    gates = json.loads(path.read_text(encoding="utf-8")).get("gates", [])
    stubs = []
    for gate in gates:
        if gate.get("name") == "ishtar":
            continue
        x, z = gate["pos"]
        ox, oz = gate["out"]
        inner = (x + ox * 18.0, z + oz * 18.0)
        outer = (x + ox * 130.0, z + oz * 130.0)
        nearest = min(ring, key=lambda p: (p[0] - inner[0]) ** 2 + (p[1] - inner[1]) ** 2)
        stubs.append((gate.get("name", "gate"), [inner, nearest, outer]))
    return stubs


def river_at(z, river):
    """x of the river's centre line at z."""
    return float(np.interp(z, [p[1] for p in river], [p[0] for p in river]))



CANALS = {
    # Irrigation canals of the Euphrates at Uruk, after the layout of a barrage with its crevasse splay and herringbone
    # of farm canals on the Euphrates (tools/data/canal_template.json, research/RIVER_NETWORK.md). Each place: the row
    # (z, metres, +z south) of the river where the barrage stands, the bank (+1 east, -1 west) the canals leave it on and,
    # with "flip": -1, the template turned over so that it spreads north instead of south along the river.
    "uruk": [
        {"z": -1750.0, "bank": 1},
        {"z": 1600.0, "bank": 1},
        {"z": -1500.0, "bank": -1, "flip": -1},
    ],
}
CANAL_BANK_M = 14.0          # the canal's own bank: how far the bed eases up to the plain beyond the water
CANAL_DEPTH_M = {True: 1.5, False: 0.9}   # trunk, farm canal
CANAL_WATER_BELOW_PLAIN_M = 0.6          # the river's surface (bed 3.8, water 3.2 below the plain)


def canal_polylines(site_name, river, ground_shape):
    """The canals of a site as polylines [(width_m, [(x, z), ...])] in the local frame: the template turned so that its
    north points away from the river (east of an east bank, west of a west bank), its barrage on the river's bank."""
    template = json.loads((ROOT / "tools" / "data" / "canal_template.json").read_text(encoding="utf-8"))
    out = []
    for spec in CANALS.get(site_name, []):
        # the river's centre line at that row; the barrage stands 60 m off it, on the bank
        rows = [(x, z) for x, z in river]
        x_river = float(np.interp(spec["z"], [z for _, z in rows], [x for x, _ in rows]))
        origin = (x_river + spec["bank"] * 60.0, spec["z"])
        for line in template["polylines"]:
            points = []
            for fx, fz in line["points"]:
                # figure east -> local south; figure north (fz negative) -> away from the river
                dx = -fz * spec["bank"]
                dz = fx * spec.get("flip", 1)
                points.append((origin[0] + dx, origin[1] + dz))
            out.append((float(line["width_m"]), points))
    if site_name == "uruk":
        # The canals of the survey between Uruk and Larsa (tools/build_uruk_larsa_canals.py), in metres from the tell.
        survey = json.loads((ROOT / "tools" / "data" / "uruk_larsa_canals.json").read_text(encoding="utf-8"))
        for line in survey["polylines"]:
            out.append((float(line["width_m"]), [tuple(p) for p in line["points"]]))
    if site_name == "uruk":
        # The channel network of the two published figures (tools/digitize_channel_network.py), in metres from the tell.
        region = json.loads((ROOT / "tools" / "data" / "uruk_region_network.json").read_text(encoding="utf-8"))
        for line in region["polylines"]:
            points = [tuple(p) for p in line["points"]]
            out.append((min(float(line["class_width_m"]), 20.0), points))
    return [(width, chaikin(points, 2)) for width, points in out]


def add_canals(polylines, x, z, ground, plain, water, anchor_height, size, step, blocked=None):
    """Carves the canals into `ground` (bed under the plain, easing to it on the banks) and puts their water into the mask
    `water` (decimetres above the anchor, as the river's), where the river has none. A polyline is
    (width_m, points) or (width_m, points, depth_m, water_below_plain_m)."""
    X, Z = np.meshgrid(x, z)
    count = 0
    for entry in polylines:
        width, points = float(entry[0]), entry[1]
        depth = float(entry[2]) if len(entry) > 2 else CANAL_DEPTH_M[width >= 12.0]
        below = float(entry[3]) if len(entry) > 3 else CANAL_WATER_BELOW_PLAIN_M
        half = max(width / 2.0, step * 0.55)
        for (x1, z1), (x2, z2) in zip(points, points[1:]):
            x_min, x_max = min(x1, x2) - half - CANAL_BANK_M, max(x1, x2) + half + CANAL_BANK_M
            z_min, z_max = min(z1, z2) - half - CANAL_BANK_M, max(z1, z2) + half + CANAL_BANK_M
            columns = np.nonzero((x >= x_min) & (x <= x_max))[0]
            rows = np.nonzero((z >= z_min) & (z <= z_max))[0]
            if not len(columns) or not len(rows):
                continue
            window = np.ix_(rows, columns)
            px, pz = X[window] - x1, Z[window] - z1
            dx, dz = x2 - x1, z2 - z1
            length2 = dx * dx + dz * dz
            t = np.clip((px * dx + pz * dz) / length2, 0.0, 1.0) if length2 > 0 else np.zeros_like(px)
            distance = np.hypot(px - t * dx, pz - t * dz)
            ease = np.clip((distance - half) / CANAL_BANK_M, 0.0, 1.0)
            bed = plain[window] - depth * (1.0 - smoothstep(ease))
            free = np.ones(bed.shape, bool) if blocked is None else ~blocked[window]
            ground[window] = np.where(free, np.minimum(ground[window], bed), ground[window])
            wet = (distance <= half + step * 0.4) & free
            surface = np.round((plain[window] - below - anchor_height) * 10.0).astype(np.int32) + 32768
            current = water[window]
            lower = (ground[window] - anchor_height) * 10.0 + 32768 < surface
            water[window] = np.where(wet & lower & (current == 0), surface, current)
        count += 1
    return count


def osm_summary(site, anchor, extent):
    """Distance from the anchor to today's mapped waterways: how far the river has moved."""
    half_lat = extent / 2.0 / METRES_PER_DEGREE_LAT * 1.4
    half_lon = extent / 2.0 / metres_per_degree_lon(anchor[0]) * 1.4
    bbox = (anchor[1] - half_lon, anchor[0] - half_lat, anchor[1] + half_lon, anchor[0] + half_lat)
    file = fetch(OVERPASS % bbox, CACHE / f"osm_{site}.osm")
    import xml.etree.ElementTree as ET

    root = ET.parse(file).getroot()
    nodes = {node.get("id"): (float(node.get("lat")), float(node.get("lon"))) for node in root.findall("node")}
    nearest = math.inf
    waterways = 0
    for way in root.findall("way"):
        tags = {tag.get("k"): tag.get("v") for tag in way.findall("tag")}
        if tags.get("waterway") is None and tags.get("natural") != "water":
            continue
        waterways += 1
        for ref in way.findall("nd"):
            point = nodes.get(ref.get("ref"))
            if point is None:
                continue
            north = (point[0] - anchor[0]) * METRES_PER_DEGREE_LAT
            east = (point[1] - anchor[1]) * metres_per_degree_lon(anchor[0])
            nearest = min(nearest, math.hypot(east, north))
    if nearest is math.inf:
        print(f"  OSM: no mapped water within {half_lat * METRES_PER_DEGREE_LAT:.0f} m of the site")
    else:
        print(f"  OSM: {waterways} mapped water features, nearest {nearest:.0f} m from the anchor today")


def build(site_name):
    site = SITES[site_name]
    anchor = site["anchor"]
    extent = site["extent_m"]
    step = site["resolution_m"]
    size = int(round(extent / step))
    print(f"Building the terrain patch of {site_name} "
          f"({extent:.0f} x {extent:.0f} m at {step} m, anchor {anchor[0]:.4f}N {anchor[1]:.4f}E)")
    shapes = outlines(site_name, anchor, extent)
    tiles = dem_tiles(anchor, extent)
    print(f"  DEM: {len(tiles)} Copernicus GLO-30 tile(s)")
    osm_summary(site_name, anchor, extent)

    # Local frame: +x east, +z south (see the header), the anchor at the centre of the patch.
    x = (np.arange(size) - (size - 1) / 2.0) * step
    z = (np.arange(size) - (size - 1) / 2.0) * step
    lon = anchor[1] + x / metres_per_degree_lon(anchor[0])
    lat = anchor[0] - z / METRES_PER_DEGREE_LAT
    ground = np.empty((size, size))
    for row in range(size):
        for column in range(size):
            ground[row, column] = sample_dem(tiles, lon[column], lat[row])
    anchor_height = sample_dem(tiles, anchor[1], anchor[0])
    ground = fill_trenches(ground, 120.0, step)
    plain = box_blur(ground, int(round(150.0 / step)))

    # The Euphrates at its Early Dynastic course: carve the bed, keep the relief everywhere else.
    wall = [(px_, pz_) for px_, pz_, *_ in shapes["wall"]]
    river = river_course()
    wall_distance = float(np.diag(distance_to_polyline(
        river, np.array([p[0] for p in wall]), np.array([p[1] for p in wall]))).min())
    print(f"  Euphrates: nearest wall {wall_distance:.0f} m")
    if wall_distance < 180.0:
        raise SystemExit("the Euphrates course is too close to the city wall")
    distance = distance_to_polyline(river, x, z)
    half = site["river_width_m"] / 2.0
    bank = 60.0
    carved = np.where(
        distance <= half,
        plain - site["river_bed_m"],
        plain - site["river_bed_m"] * (1.0 - smoothstep(np.clip((distance - half) / bank, 0.0, 1.0))),
    )
    ground = np.minimum(ground, carved)
    canals = canal_polylines(site_name, river, ground.shape)
    (ROOT / "tools" / "data" / f"{site_name}_canals_used.json").write_text(
        json.dumps([{"width_m": w, "points": [[round(float(px_), 1), round(float(pz_), 1)] for px_, pz_ in pts]} for w, pts in canals], separators=(",", ":")),
        encoding="utf-8")
    ground[size // 2, size // 2] = anchor_height

    heightmap = np.round((ground - anchor_height) * 10.0).astype(np.int32) + 32768
    surface = plain - site["river_bed_m"] + site["river_water_m"] - anchor_height
    water = np.zeros((size, size), dtype=np.int32)
    # Water stands wherever the ground lies below the surface, on the banks as well as in the channel: a bank that is
    # dry on the mask but lower than the water drew sand three metres under a plane of water, with whatever stood on
    # it (the landing) hanging above.
    riverbed = (distance <= half + bank) & (surface > ground - anchor_height)
    water[riverbed] = np.round(surface * 10.0).astype(np.int32)[riverbed] + 32768

    # The city's water system (research/URUK_CANALS.md, research/URUK_WATER_SYSTEM.md): the canal that
    # circled the wall in an abandoned river arm, joined to the Euphrates above and below the city, and
    # a short canal to every gate of the plan (the south-west floodgate is the wide one, with its harbour).
    ring = ring_course(wall)
    connectors = []
    for row in (-1100.0, 1100.0):
        p = (river_at(row, river), row)
        q = min(ring, key=lambda r: (r[0] - p[0]) ** 2 + (r[1] - p[1]) ** 2)
        connectors.append([p, q])
    stubs = gate_stubs(ring)
    works = [(20.0, ring, 1.6, CANAL_WATER_BELOW_PLAIN_M)]
    works += [(20.0, line, 2.1, CANAL_WATER_BELOW_PLAIN_M) for line in connectors]
    works += [((40.0 if name == "southwest" else 15.0 if name == "water" else 12.0), line, 1.6, CANAL_WATER_BELOW_PLAIN_M)
              for name, line in stubs]
    # A regional feeder joins the NW ring canal at the edge of Uruk's patch. The
    # overlapping hunter-village patch continues it back to the waterhole.
    village_end = (-2700.0, -2250.0)
    ring_join = min(ring, key=lambda p: (p[0] - -624.0) ** 2 + (p[1] - -1225.0) ** 2)
    works.append((14.0, chaikin([village_end, (-2110.0, -1910.0), (-1530.0, -1550.0), ring_join], 2),
                  1.8, CANAL_WATER_BELOW_PLAIN_M))
    carved_works = add_canals(works, x, z, ground, plain, water, anchor_height, size, step)

    # Irrigation canals leave the river by barrages, on both banks, away from the city's walls.
    # No canal through the city: the wall and 40 m round it, and what lies inside, stay as the city plan has them.
    inside = np.zeros(ground.shape, np.uint8)
    outline = np.array([[(px_ + (size - 1) * step / 2.0) / step, (pz_ + (size - 1) * step / 2.0) / step] for px_, pz_, *_ in shapes["wall"]], np.int32)
    cv2.fillPoly(inside, [outline], 1)
    blocked = ndi.binary_dilation(inside > 0, iterations=int(round(40.0 / step)))
    built = add_canals(canals, x, z, ground, plain, water, anchor_height, size, step, blocked)
    heightmap = np.round((ground - anchor_height) * 10.0).astype(np.int32) + 32768
    print(f"  water works: {carved_works} lines (ring {len(ring) - 1} points, {len(stubs)} gate canals); "
          f"irrigation: {built} lines; {int((water > 0).sum() * step * step / 10000)} ha of water in all")
    write_outlines(site_name, shapes, ground, anchor_height, step)
    write_png16(TERRAIN / f"{site_name}_height.png", heightmap)
    write_png16(TERRAIN / f"{site_name}_water.png", water)
    print(f"  relief: {ground.min() - anchor_height:+.1f} to {ground.max() - anchor_height:+.1f} m "
          f"around the anchor ({anchor_height:.1f} m above sea level)")
    print(f"  river: {site['river_width_m']:.0f} m wide, {int(riverbed.sum() * step * step / 10000)} ha of water")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "uruk")
