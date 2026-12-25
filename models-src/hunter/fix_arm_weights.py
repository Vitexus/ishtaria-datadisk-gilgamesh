#!/usr/bin/env python3
"""Takes the arms' pull off the tunic of the hunter's finished model.

    python3 models-src/hunter/fix_arm_weights.py media/models/hunter.glb

The folds above the belt are skinned to the arm beside them, so a raised arm drew the cloth after it like a web.
A vertex of the trunk under the shoulder that lies farther from the arm's bones than the arm is
thick gives that arm's weight to the spine. Only JOINTS_0 and WEIGHTS_0 are rewritten, in place: clips, mesh and
texture stay byte for byte. Run it last, after `gait.py`.
"""
import json
import math
import struct
import sys

ARM_RADIUS = (0.085, 0.115)  # metres from the arm's bones: fully the arm's, then fully the body's
SHOULDER = (1.22, 1.32)  # heights over which the rule fades out; the shoulder keeps its weights
HAND_LENGTH = 0.17
TRUNK_HALF_WIDTH = 0.26  # the hands hang farther out; fingers reach far from their bones and stay the arm's
FORMAT = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}
WIDTH = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def smooth(low, high, value):
    t = max(0.0, min(1.0, (value - low) / (high - low)))
    return t * t * (3.0 - 2.0 * t)


def segment_distance(point, start, end):
    along = [e - s for s, e in zip(start, end)]
    offset = [p - s for s, p in zip(start, point)]
    t = max(0.0, min(1.0, sum(a * o for a, o in zip(along, offset)) / sum(a * a for a in along)))
    return math.dist(point, [s + t * a for s, a in zip(start, along)])


def main(path):
    with open(path, "rb") as handle:
        data = bytearray(handle.read())
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20 : 20 + length])
    binary = 20 + length + 8

    def layout(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        form = "<%d%s" % (WIDTH[accessor["type"]], FORMAT[accessor["componentType"]])
        start = binary + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", struct.calcsize(form))
        return form, [start + i * stride for i in range(accessor["count"])]

    def read(index):
        form, offsets = layout(index)
        return [struct.unpack_from(form, data, offset) for offset in offsets]

    skin = doc["skins"][0]
    names = [doc["nodes"][node]["name"] for node in skin["joints"]]
    joint = {name: index for index, name in enumerate(names)}
    origin = {}
    for name, matrix in zip(names, read(skin["inverseBindMatrices"])):
        origin[name] = [-sum(matrix[column * 4 + row] * matrix[12 + row] for row in range(3)) for column in range(3)]

    arms = {}
    for side in "LR":
        shoulder, elbow, wrist = (origin[f"{bone}_{side}"] for bone in ("UpperArm", "Forearm", "Hand"))
        reach = math.dist(elbow, wrist)
        tip = [w + (w - e) / reach * HAND_LENGTH for e, w in zip(elbow, wrist)]
        bones = {joint[f"{bone}_{side}"] for bone in ("UpperArm", "Forearm", "Hand")}
        arms[side] = (bones, [shoulder, elbow, wrist, tip])

    spine = [(origin[name][1], joint[name]) for name in ("Hips", "Spine", "Chest")]

    def torso(height):
        if height <= spine[0][0]:
            return {spine[0][1]: 1.0}
        for (low, first), (high, second) in zip(spine, spine[1:]):
            if height <= high:
                t = (height - low) / (high - low)
                return {first: 1.0 - t, second: t}
        return {spine[-1][1]: 1.0}

    changed = 0
    for mesh in doc["meshes"]:
        for primitive in mesh["primitives"]:
            attributes = primitive["attributes"]
            joint_form, joint_offsets = layout(attributes["JOINTS_0"])
            weight_form, weight_offsets = layout(attributes["WEIGHTS_0"])
            assert weight_form == "<4f", "float weights expected"
            for i, position in enumerate(read(attributes["POSITION"])):
                x, height = position[0], position[1]
                bones, chain = arms["L" if x >= 0.0 else "R"]
                weights = {}
                for bone, weight in zip(
                    struct.unpack_from(joint_form, data, joint_offsets[i]),
                    struct.unpack_from(weight_form, data, weight_offsets[i]),
                ):
                    weights[bone] = weights.get(bone, 0.0) + weight
                pulled = sum(weight for bone, weight in weights.items() if bone in bones)
                if pulled <= 0.001 or height >= SHOULDER[1] or abs(x) >= TRUNK_HALF_WIDTH:
                    continue
                distance = min(segment_distance(position, s, e) for s, e in zip(chain, chain[1:]))
                share = smooth(*ARM_RADIUS, distance) * (1.0 - smooth(*SHOULDER, height))
                if share <= 0.001:
                    continue
                for bone in bones & weights.keys():
                    weights[bone] *= 1.0 - share
                for bone, weight in torso(height).items():
                    weights[bone] = weights.get(bone, 0.0) + pulled * share * weight
                top = sorted(weights.items(), key=lambda item: -item[1])[:4]
                top += [(0, 0.0)] * (4 - len(top))
                total = sum(weight for _, weight in top)
                struct.pack_into(joint_form, data, joint_offsets[i], *[bone if weight > 0 else 0 for bone, weight in top])
                struct.pack_into(weight_form, data, weight_offsets[i], *[weight / total for _, weight in top])
                changed += 1

    with open(path, "wb") as handle:
        handle.write(data)
    print(f"arm weights taken off {changed} vertices")


if __name__ == "__main__":
    main(sys.argv[1])
