#!/usr/bin/env python3
"""Digitises the channel networks of the Uruk region from the published figures and writes the canals the disk lacked.

Source: Jotheri, J., Altaweel, M., Tuji, A., Anma, R., Pennington, B., Rost, S., Watanabe, C.: "Holocene fluvial and anthropogenic
processes in the region of Uruk in southern Mesopotamia", Quaternary International (2018), doi:10.1016/j.quaint.2017.11.037
(research/Jotherietal2017.pdf). Two figures:

* Fig. 6 (research/Channel-networks-of-the-Uruk-region-at-different-time-intervals-A-From-the-early.webp, 850 x 579 px): the
  channel networks at four time intervals: **A** the early 4th to the late 1st millennium BCE (the time of Gilgamesh: an
  anastomosing network, channels that enclose flood basins and rejoin), **B** the late 1st millennium BCE to the middle of the
  2nd millennium CE (fewer, larger channels; its main channel from the north-west by Uruk is **dug in the Sasanian period**), **C**
  after the Islamic period to the 1980s, **D** the 1980s to now (Euphrates only). Only A is of our time. The channels are
  dated there by the occupation of the sites along them (Adams 1981) and by radiocarbon;
* Fig. 4 (research/The-identified-channels-and-archaeological-sites-in-the-present-study-see-also-Fig-1.jpeg, 850 x 634 px, 10 km =
  96 px): all the channels identified, of every period (black ribbons of several lines = the larger channels; grey and bluish
  thin lines = small ones), the active channel (blue: today's Euphrates, which has no ancient channels along it: not used), the
  sites of the 4th, 3rd-2nd and 1st millennium (purple, red, black dots) and the tells of Uruk (yellow) and Larsa (the large red
  blob). It is the more exact map but it does not say which channel is of which time: **a channel is taken from it only if panel
  A of Fig. 6 has it too**; what lies outside A is of a later interval (the Sasanian main channel, the channels of the Islamic
  period) and is kept in tools/data/uruk_region_network.json ("later") and not laid.

Georeference of A: the tells of Uruk (219.1, 115.5 px) and Larsa (325.2, 138.3 px) are the pins of both cities (the second is 20.5 km
east and 4.1 km south of the first), which gives 191 m per pixel (the scale bar of the panel, 10 km = 47 px, gives 213 m: the
panel is not exactly to scale); north is up. Of B: the bar (10 km = 69 px) gives 145 m per pixel, Uruk at (219, 407 px).

What is written:

* panel A alone is laid (it is the only interval of the period, and it is one anastomosing system): its lines are traced as
  a graph, so the channels stay joined; the stubs the site dots leave are cut, breaks under 900 m closed, and the channels
  that end under the dot of Uruk's tell run into the ring canal round the wall, those at Larsa round its tell (those joins are marked "inferred_connector");
* widths follow the hierarchy, not the drawing [G]: ways from upstream to Uruk 20 m, other through ways 14 m, side
  branches 10 m; positions are good to about 300 m;
* rivers/uruk_region_network_*.yaml (carved by server and client outside Uruk's patch) and
  tools/data/uruk_region_network.json (metres from Uruk's tell, carved into the patch by build_landscape.py).

Usage: tools/digitize_channel_network.py      (needs numpy, Pillow, scipy, scikit-image, opencv)
"""
import json
import math
import pathlib
import sys

import cv2
import networkx as nx
import numpy as np
import yaml
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_landscape import ring_course  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIGURE = ROOT / "research" / "Channel-networks-of-the-Uruk-region-at-different-time-intervals-A-From-the-early.webp"
ANCHOR = (31.3228, 45.6389)
A = {"box": (3, 3, 421, 283), "origin": (219.1, 115.5), "m_per_px": 191.0,
     "texts": [(15, 5, 50, 55), (385, 0, 425, 40), (5, 252, 72, 280), (180, 100, 214, 126), (290, 125, 320, 150), (300, 252, 345, 272)],
     "tells": [(219, 115, 10), (325, 138, 9)]}
B = {"box": (4, 296, 421, 576), "origin": (219.0, 407.0), "m_per_px": 145.0,
     "texts": [(28, 295, 52, 350), (385, 292, 425, 330), (25, 526, 76, 568), (225, 400, 264, 421)],
     "tells": [(219, 407, 10)]}
DEDUP_M = 700.0

def extract(image, panel):
    x1, y1, x2, y2 = panel["box"]
    mask = np.zeros(image.shape, bool)
    mask[y1:y2, x1:x2] = image[y1:y2, x1:x2] < 110
    for a, b, c, d in panel["texts"]:
        mask[b:d, a:c] = False
    yy, xx = np.ogrid[: image.shape[0], : image.shape[1]]
    for cx, cy, radius in panel["tells"]:
        mask[(xx - cx) ** 2 + (yy - cy) ** 2 <= radius * radius] = False
    # the dots (sites) survive an opening that removes the lines
    opened = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4, 4))) > 0
    labels, count = ndi.label(opened)
    dots = np.zeros_like(mask)
    for i in range(1, count + 1):
        if (labels == i).sum() < 70:
            dots |= labels == i
    lines = ndi.binary_closing(mask & ~ndi.binary_dilation(dots, iterations=1), structure=np.ones((3, 3)), iterations=2)
    skeleton = skeletonize(lines)
    labels, count = ndi.label(skeleton, structure=np.ones((3, 3)))
    sizes = ndi.sum(skeleton, labels, range(1, count + 1))
    keep = np.zeros_like(skeleton)
    for i, size in enumerate(sizes, 1):
        if size >= 14:
            keep |= labels == i
    return keep, ndi.distance_transform_edt(mask | ndi.binary_dilation(dots, iterations=1))


def trace(skeleton, thickness, eps=1.6, min_length=6):
    points = set(zip(*np.nonzero(skeleton)))

    def neighbours(p):
        y, x = p
        return [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (y + dy, x + dx) in points]

    nodes = {p for p in points if len(neighbours(p)) != 2}
    seen, out = set(), []
    for start in nodes:
        for first in neighbours(start):
            if frozenset((start, first)) in seen:
                continue
            path, previous, current = [start, first], start, first
            while current not in nodes:
                candidates = [c for c in neighbours(current) if c != previous]
                if not candidates:
                    break
                previous, current = current, candidates[0]
                path.append(current)
            for a, b in zip(path, path[1:]):
                seen.add(frozenset((a, b)))
            if len(path) >= min_length:
                array = np.array([(x, y) for y, x in path], np.float32).reshape(-1, 1, 2)
                simple = cv2.approxPolyDP(array, eps, False).reshape(-1, 2)
                width_px = 2.0 * float(np.mean([thickness[y, x] for y, x in path]))
                out.append({"px": [[float(x), float(y)] for x, y in simple], "thickness_px": round(width_px, 2)})
    return out


def width_class(thickness_px):
    if thickness_px >= 4.2:
        return 30.0
    if thickness_px >= 3.0:
        return 20.0
    if thickness_px >= 2.2:
        return 14.0
    return 10.0


def local(panel, point):
    return ((point[0] - panel["origin"][0]) * panel["m_per_px"], (point[1] - panel["origin"][1]) * panel["m_per_px"])


def geo(east, south):
    return ANCHOR[0] - south / 110574.0, ANCHOR[1] + east / (111320.0 * math.cos(math.radians(ANCHOR[0])))


def near(point, polylines, limit):
    """Whether a point lies within `limit` metres of any of the polylines (lists of (x, z))."""
    for line in polylines:
        for (x1, z1), (x2, z2) in zip(line, line[1:]):
            dx, dz = x2 - x1, z2 - z1
            length2 = dx * dx + dz * dz
            t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((point[0] - x1) * dx + (point[1] - z1) * dz) / length2))
            if math.hypot(point[0] - (x1 + t * dx), point[1] - (z1 + t * dz)) <= limit:
                return True
    return False


def densify(points, step=200.0):
    out = []
    for a, b in zip(points, points[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out.extend((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n))
    out.append(points[-1])
    return out


def meander(points, seed, step=65.0):
    """Interpolate a gently wandering channel while keeping digitized joins fixed."""
    out = []
    phase = (seed * 2.399963229728653) % (2.0 * math.pi)
    for a, b in zip(points, points[1:]):
        length = math.dist(a, b)
        if length == 0:
            continue
        count = max(1, math.ceil(length / step))
        dx, dz = b[0] - a[0], b[1] - a[1]
        nx, nz = -dz / length, dx / length
        amplitude = min(24.0, max(5.0, length * 0.035))
        wavelength = max(180.0, min(520.0, length * 0.62))
        for i in range(count):
            t = i / count
            offset = amplitude * math.sin(math.pi * t) * math.sin(2.0 * math.pi * length * t / wavelength + phase)
            out.append([round(a[0] + dx * t + nx * offset, 1), round(a[1] + dz * t + nz * offset, 1)])
    out.append([round(points[-1][0], 1), round(points[-1][1], 1)])
    return out


# The channel graph of panel A is traced on the panel enlarged this many times
UPSCALE = 4
SPUR_M = 1200.0             # shorter dead ends are dots of sites touching a line
ISLAND_M = 3500.0           # shorter separate pieces are dots and label rests
GAP_M = 900.0               # breaks of the drawn line that are closed
TELL_REACH_M = 2800.0       # channels ending this near Uruk's tell run into the city's ring canal (the dot of the tell hides them)
LARSA_REACH_M, LARSA_ARC_M = 3200.0, 1300.0


def panel_skeleton(image):
    """Skeleton of the lines of panel A, enlarged; the panel's frame, labels and compass are blanked."""
    x1, y1, x2, y2 = A["box"]
    crop = image[y1 + 3:y2 - 3, x1 + 7:x2 - 3]
    big = cv2.resize(crop.astype(np.uint8), None, fx=UPSCALE, fy=UPSCALE, interpolation=cv2.INTER_CUBIC)
    mask = big < 180
    off = (x1 + 7, y1 + 3)
    for a, b, c, d in A["texts"]:
        mask[max(0, b - off[1]) * UPSCALE:max(0, d - off[1]) * UPSCALE, max(0, a - off[0]) * UPSCALE:max(0, c - off[0]) * UPSCALE] = False
    mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    for cx, cy, radius in A["tells"]:
        yy, xx = np.ogrid[: mask.shape[0], : mask.shape[1]]
        mask[(xx - (cx - off[0]) * UPSCALE) ** 2 + (yy - (cy - off[1]) * UPSCALE) ** 2 <= (radius * UPSCALE) ** 2] = False
    # only the pinholes of the drawing are filled: the large enclosures are the flood basins between the channels
    holes = ndi.binary_fill_holes(mask) & ~mask
    labels, count = ndi.label(holes)
    sizes = ndi.sum(holes, labels, range(1, count + 1))
    mask |= np.isin(labels, 1 + np.nonzero(sizes < 250)[0])
    return skeletonize(mask), off


def pixel_graph(skeleton, off):
    """The skeleton as a graph: nodes are ends and junctions, edges carry their course in metres from Uruk's tell."""
    pixels = set(zip(*(int_list.tolist() for int_list in np.nonzero(skeleton))))

    def around(p):
        return [(p[0] + dy, p[1] + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy or dx) and (p[0] + dy, p[1] + dx) in pixels]

    def metres(p):
        return local(A, (off[0] + p[1] / UPSCALE, off[1] + p[0] / UPSCALE))

    special = {p for p in pixels if len(around(p)) != 2}
    node_of, nodes = {}, []
    for start in sorted(special):
        if start in node_of:
            continue
        cluster, stack = [start], [start]
        node_of[start] = len(nodes)
        while stack:
            for q in around(stack.pop()):
                if q in special and q not in node_of:
                    node_of[q] = len(nodes)
                    cluster.append(q)
                    stack.append(q)
        nodes.append(metres(tuple(np.mean(cluster, axis=0))))
    graph = nx.MultiGraph()
    graph.add_nodes_from((i, {"pos": pos}) for i, pos in enumerate(nodes))
    seen = set()
    for start in sorted(special):
        for first in around(start):
            if first in special or first in seen:
                continue
            path, previous, current = [start], start, first
            while current not in special:
                seen.add(current)
                path.append(current)
                ahead = [q for q in around(current) if q != previous and q not in seen and (q not in special or len(path) > 2)]
                ahead.sort(key=lambda q: (q not in special, abs(q[0] - current[0]) + abs(q[1] - current[1])))
                if not ahead:
                    break
                previous, current = current, ahead[0]
            if current in special:
                path.append(current)
                a, b = node_of[start], node_of[current]
                if a == b and len(path) < 30:
                    continue
                array = np.array([(x, y) for y, x in path], np.float32).reshape(-1, 1, 2)
                simple = cv2.approxPolyDP(array, 1.4 * UPSCALE, False).reshape(-1, 2)
                points = [nodes[a]] + [metres((float(y), float(x))) for x, y in simple[1:-1]] + [nodes[b]]
                graph.add_edge(a, b, points=points, length=length_m(points))
    return graph


def prune(graph, border):
    """Removes the stubs the site dots leave and the separate specks."""
    for _ in range(3):
        stubs = [(a, b, k) for a, b, k, d in graph.edges(keys=True, data=True)
                 if d["length"] < SPUR_M and (graph.degree(a) == 1 or graph.degree(b) == 1) and not (a in border or b in border)]
        graph.remove_edges_from(stubs)
        graph.remove_nodes_from([n for n in list(graph) if graph.degree(n) == 0])
    for part in list(nx.connected_components(graph)):
        if sum(d["length"] for _, _, d in graph.subgraph(part).edges(data=True)) < ISLAND_M:
            graph.remove_nodes_from(part)


def close_gaps(graph):
    """Joins the separate parts of the network across the shortest breaks, then returns how many parts remain."""
    joins = 0
    while True:
        parts = list(nx.connected_components(graph))
        part_of = {n: i for i, part in enumerate(parts) for n in part}
        best = (GAP_M, None, None)
        for a in graph:
            if graph.degree(a) != 1:
                continue
            for b in graph:
                distance = math.dist(graph.nodes[a]["pos"], graph.nodes[b]["pos"])
                if part_of[a] != part_of[b] and distance < best[0]:
                    best = (distance, a, b)
        distance, a, b = best
        if a is None:
            return joins, len(parts)
        graph.add_edge(a, b, points=[graph.nodes[a]["pos"], graph.nodes[b]["pos"]], length=distance, inferred=True)
        joins += 1


def city_ring():
    """The canal round Uruk's wall (tools/build_landscape.py): where the channels of the map meet the city."""
    wall = json.loads((ROOT / "tools" / "data" / "uruk_outlines.json").read_text(encoding="utf-8"))["wall"]
    return ring_course([(p[0], p[1]) for p in wall])


def connect_city(graph):
    """Runs every channel that ends at the tell of the map into the ring canal; returns the nodes on the ring."""
    ring = city_ring()
    mouths = []
    for node in [n for n in graph if graph.degree(n) == 1]:
        pos = graph.nodes[node]["pos"]
        if math.hypot(*pos) > TELL_REACH_M:
            continue
        target = min(ring, key=lambda p: math.dist(p, pos))
        mouth = "ring_%d" % len(mouths)
        graph.add_node(mouth, pos=(float(target[0]), float(target[1])))
        graph.add_edge(node, mouth, points=[pos, graph.nodes[mouth]["pos"]], length=math.dist(pos, target), inferred=True)
        mouths.append(mouth)
    return mouths


def connect_larsa(graph):
    """Takes the channels that end under the dot of Larsa's tell round the city: an arc 1.3 km from the tell [R]."""
    tell = local(A, A["tells"][1][:2])
    ends = [n for n in graph if graph.degree(n) == 1 and math.dist(graph.nodes[n]["pos"], tell) <= LARSA_REACH_M]
    angle = lambda n: math.atan2(graph.nodes[n]["pos"][1] - tell[1], graph.nodes[n]["pos"][0] - tell[0])
    ends.sort(key=angle)
    for a, b in zip(ends, ends[1:]):
        start, turn = angle(a), (angle(b) - angle(a)) % (2.0 * math.pi)
        if turn > math.pi:
            start, turn = angle(b), 2.0 * math.pi - turn
            a, b = b, a
        arc = [(tell[0] + LARSA_ARC_M * math.cos(start + turn * i / 8), tell[1] + LARSA_ARC_M * math.sin(start + turn * i / 8))
               for i in range(9)]
        points = [graph.nodes[a]["pos"]] + arc + [graph.nodes[b]["pos"]]
        graph.add_edge(a, b, points=points, length=length_m(points), inferred=True)
    return len(ends)


def widths(graph, border, mouths):
    """Water widths by the channel's place in the hierarchy [G: the figure draws all lines alike]: the ways from the north
    edge of the map (upstream) to Uruk 20 m, the through ways to the other edges 14 m, side branches 10 m."""
    for _, _, data in graph.edges(data=True):
        data["width"] = 10.0
    north = min(graph.nodes[n]["pos"][1] for n in border) + 1500.0
    sources = {n for n in border if graph.nodes[n]["pos"][1] <= north}
    lengths, paths = nx.multi_source_dijkstra(graph, sources, weight="length")
    for targets, width in (([n for n in border if n not in sources], 14.0), (mouths, 20.0)):
        for target in targets:
            path = paths.get(target, [])
            for a, b in zip(path, path[1:]):
                edge = min(graph[a][b].values(), key=lambda d: d["length"])
                edge["width"] = max(edge["width"], width)


def network(image):
    skeleton, off = panel_skeleton(image)
    graph = pixel_graph(skeleton, off)
    x1, y1, x2, y2 = A["box"]
    west, north = local(A, (x1 + 7, y1 + 3))
    east, south = local(A, (x2 - 3, y2 - 3))

    def on_border(n):
        x, z = graph.nodes[n]["pos"]
        return min(x - west, east - x, z - north, south - z) < 600.0

    prune(graph, {n for n in graph if on_border(n)})
    joins, parts = close_gaps(graph)
    mouths = connect_city(graph)
    connect_larsa(graph)
    border = {n for n in graph if not str(n).startswith("ring") and graph.degree(n) == 1 and on_border(n)}
    widths(graph, border, mouths)
    return graph, joins, parts, len(mouths)


FIGURE_IDENTIFIED = ROOT / "research" / "The-identified-channels-and-archaeological-sites-in-the-present-study-see-also-Fig-1.jpeg"
# figure labels, boreholes (rings) and the scale bar, as boxes (x1, y1, x2, y2) and discs (x, y, r) to blank out
IDENTIFIED_BOXES = [(8, 420, 80, 520), (5, 540, 130, 572), (78, 160, 330, 195), (370, 185, 440, 215), (455, 155, 500, 195),
                    (570, 140, 640, 178), (95, 435, 190, 465), (240, 282, 335, 310)]
IDENTIFIED_DISCS = [(424, 193, 13), (480, 162, 13), (612, 168, 13), (311, 318, 13), (171, 447, 13)]


def tell_pixels(rgb):
    """Centres of the tell of Uruk (yellow) and of Larsa (the largest red blob) in the identified-channels figure."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    height = rgb.shape[0]
    yellow = (r > 200) & (g > 180) & (b < 120)
    yellow[540:] = False
    ys, xs = np.nonzero(yellow)
    uruk = (float(xs.mean()), float(ys.mean()))
    red = (r > 140) & (g < 110) & (b < 110)
    red[540:] = False
    labels, count = ndi.label(red)
    sizes = ndi.sum(red, labels, range(1, count + 1))
    ys, xs = np.nonzero(labels == int(np.argmax(sizes)) + 1)
    return uruk, (float(xs.mean()), float(ys.mean()))


def extract_identified(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    h, w = r.shape
    valid = np.zeros((h, w), bool)
    valid[6:567, 6:845] = True
    active = (b > r + 45) & (b > g + 25) & (r < 140)
    active_near = ndi.binary_dilation(active, iterations=3)
    sites = ndi.binary_dilation(((r > 90) & (b > 90) & (g < r - 30) & (g < b - 30)) | ((r > 140) & (g < 110) & (b < 110)) | ((r > 200) & (g > 180) & (b < 120)), iterations=1)
    ground = (abs(r - 156) < 28) & (abs(g - 200) < 22) & (abs(b - 122) < 30)
    black = (r < 150) & (g < 165) & (b < 150) & ~ground
    bluish = (b > g) & (b > r + 15) & (g < 178) & ~ground      # the thin bluish-grey lines: small channels
    line = (black | bluish) & valid & ~active_near & ~sites
    for x1, y1, x2, y2 in IDENTIFIED_BOXES:
        line[y1:y2, x1:x2] = False
    yy, xx = np.ogrid[:h, :w]
    uruk, larsa = tell_pixels(rgb)
    for cx, cy, radius in IDENTIFIED_DISCS + [(uruk[0], uruk[1], 17), (larsa[0], larsa[1], 15)]:
        line[(xx - cx) ** 2 + (yy - cy) ** 2 <= radius * radius] = False
    opened = cv2.morphologyEx(line.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (4, 4))) > 0
    labels, count = ndi.label(opened)
    dots = np.zeros_like(line)
    for i in range(1, count + 1):
        if (labels == i).sum() < 60:
            dots |= labels == i
    lines = ndi.binary_closing(line & ~ndi.binary_dilation(dots, iterations=1), structure=np.ones((3, 3)), iterations=1)
    skeleton = skeletonize(lines)
    labels, count = ndi.label(skeleton, structure=np.ones((3, 3)))
    sizes = ndi.sum(skeleton, labels, range(1, count + 1))
    keep = np.zeros_like(skeleton)
    for i, size in enumerate(sizes, 1):
        if size >= 12:
            keep |= labels == i
    return keep, ndi.distance_transform_edt(lines), uruk, larsa


def length_m(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def main():
    # panel A of Fig. 6: the network of our time, one connected system
    image = np.array(Image.open(FIGURE).convert("L")).astype(int)
    graph, joins, parts, mouths = network(image)
    lines = []
    for number, (_, _, data) in enumerate(sorted(graph.edges(data=True), key=lambda e: e[2]["points"][0])):
        record = {"class_width_m": data["width"], "points": meander(data["points"], number)}
        if data.get("inferred"):
            record["inferred_connector"] = True
        lines.append(record)
    panel_a_lines = [line["points"] for line in lines]
    # Fig. 4: the finer map; only what panel A lacks is kept, aside, as the channels of later intervals
    rgb = np.array(Image.open(FIGURE_IDENTIFIED).convert("RGB")).astype(int)
    skeleton, thickness, uruk, larsa = extract_identified(rgb)
    pixel_m = 20900.0 / math.dist(uruk, larsa)      # Uruk to Larsa is 20.9 km: 96.8 m per pixel (the boreholes of the paper agree)
    panel = {"origin": uruk, "m_per_px": pixel_m}
    later = []
    for line in trace(skeleton, thickness):
        points = [local(panel, p) for p in line["px"]]
        samples = densify(points, 120.0)
        if length_m(points) >= 600.0 and sum(near(s, panel_a_lines, DEDUP_M) for s in samples) < 0.6 * len(samples):
            later.append({"class_width_m": width_class(line["thickness_px"]), "points": [[round(x, 1), round(z, 1)] for x, z in points]})
    result = {"earlier": [], "later": later}
    skeleton, thickness = extract(image, B)
    for line in trace(skeleton, thickness):
        result["earlier"].append({"class_width_m": width_class(line["thickness_px"]),
                                  "points": [[round(x, 1), round(z, 1)] for x, z in (local(B, p) for p in line["px"])]})

    # Tie the channel mouths that the source map places on the Euphrates itself.
    euphrates = yaml.safe_load((ROOT / "rivers" / "euphrates.yaml").read_text(encoding="utf-8"))["points"]
    river = [((lon - ANCHOR[1]) * 111320.0 * math.cos(math.radians(ANCHOR[0])),
              (ANCHOR[0] - lat) * 110574.0) for lat, lon, _width in euphrates]
    for node in [n for n in graph if graph.degree(n) == 1 and not str(n).startswith("ring")]:
        end = graph.nodes[node]["pos"]
        candidates = []
        for a, b in zip(river, river[1:]):
            dx, dz = b[0] - a[0], b[1] - a[1]
            t = max(0.0, min(1.0, ((end[0] - a[0]) * dx + (end[1] - a[1]) * dz) / (dx * dx + dz * dz or 1.0)))
            target = (a[0] + t * dx, a[1] + t * dz)
            candidates.append((math.dist(end, target), target))
        distance, target = min(candidates, key=lambda item: item[0])
        if 1.0 < distance <= 400.0:
            lines.append({"class_width_m": 10.0, "points": meander([end, target], len(lines), step=25.0), "inferred_connector": True})
    lacking = lines
    connectors = [line for line in lines if line.get("inferred_connector")]
    result["polylines"] = lacking
    result["description"] = ("The channel network of the time of Gilgamesh (Fig. 6 A of Jotheri et al. 2018) "
                             "(tools/digitize_channel_network.py): metres east (x) and south "
                             "(z) of Uruk's tell. 'earlier' is panel B (a later interval), 'later' the channels of Fig. 4 that panel A lacks; "
                             "neither is laid.")
    (ROOT / "tools" / "data" / "uruk_region_network.json").write_text(json.dumps(result, separators=(",", ":")), encoding="utf-8")
    rows = []
    for number, line in enumerate(lacking, 1):
        pts = ", ".join("[%.5f, %.5f, %.0f]" % (*geo(x, z), line["class_width_m"]) for x, z in line["points"])
        prefix = "join" if line.get("inferred_connector") else "region"
        rows.append("- {id: %s_%03d, points: [%s]}\n" % (prefix, number, pts))
    header = ("# The channel network of the time of Gilgamesh round Uruk and Larsa (tools/digitize_channel_network.py): "
              "[latitude, longitude, width_m]. Jotheri et al. 2018, see research/RIVER_NETWORK.md.\n")
    out = ROOT / "rivers"
    for old in out.glob("uruk_region_network*.yaml"):
        old.unlink()
    chunks, current, size = [], [], 0
    for row in rows:
        if size + len(row) > 800_000:
            chunks.append(current)
            current, size = [], 0
        current.append(row)
        size += len(row)
    chunks.append(current)
    for number, chunk in enumerate(chunks, 1):
        (out / ("uruk_region_network_%02d.yaml" % number)).write_text(header + "".join(chunk), encoding="utf-8")
    total = sum(length_m([tuple(p) for p in l["points"]]) for l in lacking) / 1000.0
    print("%d lines laid (%.0f km, %d points; %d inferred); network in %d part(s), %d gaps closed, %d city mouths; "
          "later-interval channels kept aside: %d; panel B: %d lines"
          % (len(lacking), total, sum(len(l["points"]) for l in lacking), len(connectors), parts, joins, mouths, len(later), len(result["earlier"])))


if __name__ == "__main__":
    main()
