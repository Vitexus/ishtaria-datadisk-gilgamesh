#!/usr/bin/env python3
"""Traces the trade routes of the Uruk expansion into tools/data/trade_routes.json (written by this tool).

    tools/digitize_trade_routes.py FRAME

FRAME is the last (LC5) frame of the animated map in G. Benati, "How ancient Mesopotamians built the world's first
trade networks", The Conversation, 23 Dec 2026 (study: Benati et al., Science Advances, doi:10.1126/sciadv.aee5162),
saved as a 1920x1280 image. The image has no stated licence, so it is not kept in the repository; only the traced
course of the lines is. The map is georeferenced by eight lakes and sites (errors up to about 0.2 degrees, 20 km).
The routes are the study's modelled corridors, not excavated roads.
"""
import json
import pathlib
import sys

import networkx as nx
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.morphology import skeletonize

ROOT = pathlib.Path(__file__).resolve().parent.parent
# pixel x, pixel y, longitude, latitude: Urmia, Van, Sevan, Tharthar, Razazza, Susa, Uruk, Tepe Yahya
CONTROL = [(892.7, 458.7, 45.45, 37.65), (685.3, 384.8, 42.95, 38.65), (885.5, 241.9, 45.35, 40.35),
           (716.6, 761.5, 43.40, 33.95), (746.4, 860.3, 43.65, 32.70), (1128, 908, 48.25, 32.19),
           (915, 955, 45.64, 31.32), (1826, 1101, 56.87, 28.33)]


# pixel positions: the Euphrates route stops short of Uruk in the cluster of site dots; this stretch is added [inferred]
TO_URUK = [(890.0, 925.0), (915.0, 955.0)]


def terms(x, y):
    """The map's parallels are curved, hence the square term."""
    return np.stack([np.ones_like(x), x, y, (x - 960.0) ** 2 / 1000.0], -1)


def main():
    rgb = np.array(Image.open(sys.argv[1]).convert("RGB")).astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    red = (r - g > 45) & (r - b > 40) & (r > 95)
    red[1050:, :460] = False                                   # the period label
    red = ndi.binary_closing(red, np.ones((3, 3)), iterations=4)  # the site dots interrupt the lines
    labels, _ = ndi.label(red, np.ones((3, 3)))
    sizes = np.bincount(labels.ravel())
    red = (sizes[labels] > 120) & red
    pixels = {tuple(p) for p in np.argwhere(skeletonize(red))}
    graph = nx.Graph()
    for y, x in pixels:
        for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
            if (y + dy, x + dx) in pixels:
                graph.add_edge((y, x), (y + dy, x + dx))
    close_gaps(graph, 22.0)
    # walk the chains between junctions and ends
    lines, seen = [], set()
    for start in [n for n in graph if graph.degree(n) != 2]:
        for step in graph[start]:
            if frozenset((start, step)) in seen:
                continue
            chain = [start, step]
            seen.add(frozenset((start, step)))
            while graph.degree(chain[-1]) == 2:
                after = next(n for n in graph[chain[-1]] if n != chain[-2])
                seen.add(frozenset((chain[-1], after)))
                chain.append(after)
            ends = graph.degree(chain[0]), graph.degree(chain[-1])
            if len(chain) > (14 if 1 in ends else 3):           # shorter dead ends are burrs of the dots
                lines.append(chain)
    control = np.array(CONTROL, float)
    a = terms(control[:, 0], control[:, 1])
    fit = [np.linalg.lstsq(a, control[:, i], rcond=None)[0] for i in (2, 3)]
    out = []
    for chain in lines:
        xy = [(float(x), float(y)) for y, x in chain]
        xy = simplify(xy, 2.0)
        t = terms(np.array([p[0] for p in xy]), np.array([p[1] for p in xy]))
        out.append([[round(float(lat), 3), round(float(lon), 3)] for lon, lat in zip(t @ fit[0], t @ fit[1])])
    t = terms(*np.array(TO_URUK).T)
    inferred = [[[round(float(lat), 3), round(float(lon), 3)] for lon, lat in zip(t @ fit[0], t @ fit[1])]]
    target = ROOT / "tools" / "data" / "trade_routes.json"
    target.write_text(json.dumps({"source": "Benati et al. 2026, doi:10.1126/sciadv.aee5162 (LC5 map)",
                                  "routes": sorted(out), "inferred": inferred}, separators=(",", ":")) + "\n")
    print(f"{len(out)} stretches written to {target.relative_to(ROOT)}")


def close_gaps(graph, reach):
    """Joins a loose end to the nearest pixel of another piece: the site dots cut the drawn lines."""
    while True:
        part = {n: i for i, c in enumerate(nx.connected_components(graph)) for n in c}
        nodes = np.array(list(part))
        best = None
        for end in (n for n in graph if graph.degree(n) == 1):
            d = np.hypot(*(nodes - end).T)
            for j in np.argsort(d):
                if d[j] > reach:
                    break
                if part[tuple(nodes[j])] != part[end]:
                    if best is None or d[j] < best[0]:
                        best = d[j], end, tuple(int(v) for v in nodes[j])
                    break
        if best is None:
            return
        graph.add_edge(best[1], best[2])


def simplify(points, eps):
    """Douglas-Peucker."""
    p = np.array(points)
    if len(p) < 3:
        return [tuple(q) for q in p]
    d = p[-1] - p[0]
    length = float(np.hypot(*d))
    rel = p - p[0]
    off = np.abs(d[0] * rel[:, 1] - d[1] * rel[:, 0]) / length if length else np.hypot(*rel.T)
    i = int(off.argmax())
    if off[i] <= eps:
        return [tuple(p[0]), tuple(p[-1])]
    return simplify(p[:i + 1], eps)[:-1] + simplify(p[i:], eps)


if __name__ == "__main__":
    main()
