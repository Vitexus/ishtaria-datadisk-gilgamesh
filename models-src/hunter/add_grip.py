#!/usr/bin/env python3
"""Adds the morph target "grip_R" (the right hand closed round a tool's handle) to hunter.glb and
records on the mesh node where that handle runs, so the client can put the tool into the fist.
The rig has no finger bones, so the fingers are bent in the mesh itself.

Run after the other build steps: python3 add_grip.py ../../media/models/hunter.glb
"""
import json
import struct
import sys

import numpy as np

D = np.array([-0.45, -0.89, 0.0]) / np.linalg.norm([-0.45, -0.89, 0.0])  # along the straight fingers
N = np.array([-D[1], D[0], 0.0])  # out of the palm
A = np.array([0.0, 0.0, 1.0])  # across the knuckles, little finger to index
# Little, ring, middle and index finger: place across, middle line (along N), knuckle (along D).
FINGER_Z = [-0.014, 0.030, 0.072, 0.119]
FINGER_LENGTH = [0.072, 0.085, 0.090, 0.080]
HANDLE = 0.022  # radius of the handle in the fist, metres
BEND = HANDLE + 0.014  # radius of a finger's middle line round it


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def main(path):
    raw = open(path, "rb").read()
    length = struct.unpack("<I", raw[12:16])[0]
    doc = json.loads(raw[20:20 + length])
    blob = bytearray(raw[28 + length:])
    mesh = doc["meshes"][0]
    primitive = mesh["primitives"][0]
    if "targets" in primitive:
        sys.exit("the model already has morph targets; start from a model without them")

    def read(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        kind = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[accessor["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[accessor["type"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", width * kind().itemsize)
        rows = [np.frombuffer(blob, kind, width, start + i * stride) for i in range(accessor["count"])]
        values = np.array(rows, dtype=np.float64)
        return values / np.iinfo(kind).max if accessor.get("normalized") else values

    attributes = primitive["attributes"]
    position = read(attributes["POSITION"])
    normal = read(attributes["NORMAL"])
    joints = read(attributes["JOINTS_0"]).astype(int)
    weights = read(attributes["WEIGHTS_0"])
    names = [doc["nodes"][n]["name"] for n in doc["skins"][0]["joints"]]
    hand = ((joints == names.index("Hand_R")) * weights).sum(1)

    u, n, z = position @ D, position @ N, position @ A
    thumb = (position[:, 0] > -0.415) & (z > 0.085) & (hand > 0.01)
    middle, knuckle = [], []
    for index, centre in enumerate(FINGER_Z):
        finger = (hand > 0.5) & ~thumb & (np.abs(z - centre) < 0.018) & (position[:, 1] < 0.825)
        middle.append(n[finger].mean())
        knuckle.append(u[finger].max() - FINGER_LENGTH[index])
    n0 = np.interp(z, FINGER_Z, middle)
    u0 = np.interp(z, FINGER_Z, knuckle)

    moved, turned = position.copy(), normal.copy()
    # Fingers: everything beyond the knuckle is wound round the handle.
    for i in np.flatnonzero((hand > 0.01) & ~thumb & (u > u0)):
        angle = min((u[i] - u0[i]) / BEND, 4.2)
        h = n[i] - n0[i]
        radius = max(BEND - h, HANDLE * 0.9)
        point = D * u0[i] + N * (n0[i] + BEND) + A * z[i] + radius * (-N * np.cos(angle) + D * np.sin(angle))
        moved[i] = position[i] + (point - position[i]) * hand[i]
        nn, nd = normal[i] @ N, normal[i] @ D
        bent = (N * np.cos(angle) - D * np.sin(angle)) * nn + (D * np.cos(angle) + N * np.sin(angle)) * nd
        bent += A * (normal[i] @ A)
        turned[i] = bent * hand[i] + normal[i] * (1.0 - hand[i])
    # The handle's axis, at the middle of the hand.
    at_z = 0.05
    grip = D * np.interp(at_z, FINGER_Z, knuckle) + N * (np.interp(at_z, FINGER_Z, middle) + BEND) + A * at_z
    # Thumb: round the handle from the other side, and a little over the forefinger.
    for i in np.flatnonzero(thumb):
        w = smooth(0.885, 0.80, position[i, 1]) * hand[i]
        angle = -0.9 * w
        r = position[i] - grip
        rn, rd = r @ N, r @ D
        c, s = np.cos(angle), np.sin(angle)
        rn, rd = rn * c - rd * s, rn * s + rd * c
        moved[i] = grip + N * rn + D * rd + A * (r @ A - 0.022 * w)
        nn, nd = normal[i] @ N, normal[i] @ D
        turned[i] = N * (nn * c - nd * s) + D * (nn * s + nd * c) + A * (normal[i] @ A)
    turned /= np.maximum(np.linalg.norm(turned, axis=1), 1e-9)[:, None]

    def add(values):
        data = values.astype(np.float32).tobytes()
        while len(blob) % 4:
            blob.append(0)
        doc["bufferViews"].append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": 34962})
        blob.extend(data)
        doc["accessors"].append({
            "bufferView": len(doc["bufferViews"]) - 1, "componentType": 5126, "count": len(values), "type": "VEC3",
            "min": values.astype(np.float32).min(0).tolist(), "max": values.astype(np.float32).max(0).tolist()})
        return len(doc["accessors"]) - 1

    primitive["targets"] = [{"POSITION": add(moved - position), "NORMAL": add(turned - normal)}]
    mesh["weights"] = [0.0]
    mesh.setdefault("extras", {})["targetNames"] = ["grip_R"]
    node = next(node for node in doc["nodes"] if node.get("mesh") == 0)
    # In the mesh's space: a point of the handle's axis, its direction (towards the thumb), its radius.
    node.setdefault("extras", {})["grip_R"] = {
        "at": [round(float(v), 4) for v in grip], "axis": A.tolist(), "radius": HANDLE}

    while len(blob) % 4:
        blob.append(0)
    doc["buffers"][0]["byteLength"] = len(blob)
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as out:
        out.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)))
        out.write(struct.pack("<II", len(text), 0x4E4F534A) + text)
        out.write(struct.pack("<II", len(blob), 0x004E4942) + blob)
    print("grip at", node["extras"]["grip_R"]["at"], "moved", int((np.linalg.norm(moved - position, axis=1) > 1e-4).sum()))


if __name__ == "__main__":
    main(sys.argv[1])
