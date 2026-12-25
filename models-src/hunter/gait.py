"""Bakes the hunter's gaits: `Walk` (a true walk) and `Jog` (the easy run the player moves at).

    blender -b --python models-src/hunter/gait.py -- media/models/hunter.glb media/models/hunter.glb

Both are built from where the feet are: a foot on the ground goes back exactly at the speed the clip is made for (no
sliding when the client plays it at that speed), the knee follows by two-bone inverse kinematics, the pelvis, spine and
arms follow the step. Run it last, after `rodin_rig.py` and `retarget_clips.py` (it replaces their `Walk`).

`JOG_SPEED` is the server's walking speed; the client knows it as `JOG_CLIP_PACE` (`character_controls.gd`). The walk's
speed is measured by the client from the feet, over `WALK_STANCE_SHARE` (0.6) of the cycle.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

FPS = 24
HEEL = -0.045  # metres forward of the ankle joint where the sole touches first ...
BALL = 0.085  # ... and leaves last
FOOT_X = 0.105  # half the distance between the feet

WALK = dict(
    speed=1.15, frames=25, stance=0.60, strike=15.0, toe_off=-34.0, lift=0.07, kick=0.04,
    reach=1.7, hip=0.875, bob=0.018, bob_low_at=0.0, lean=3.0, hip_yaw=5.0, chest_yaw=6.0, hip_roll=3.0,
    arm=18.0, arm_bias=-3.0, elbow=11.0, elbow_swing=14.0, adduct=11.0,
)
JOG_SPEED = 4.0
JOG = dict(
    speed=JOG_SPEED, frames=16, stance=0.32, strike=5.0, toe_off=-48.0, lift=0.14, kick=0.22,
    reach=0.45, hip=0.855, bob=-0.035, bob_low_at=0.0, lean=9.0, hip_yaw=7.0, chest_yaw=10.0, hip_roll=4.0,
    arm=30.0, arm_bias=-12.0, elbow=68.0, elbow_swing=14.0, adduct=9.0,
)


def rx(deg):
    return Matrix.Rotation(math.radians(deg), 3, "X")


def ry(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Y")


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 3, "Z")


def smooth(u):
    return u * u * (3.0 - 2.0 * u)


def planted(g, ankle_z, u):
    """Ankle (forward, up) and foot pitch of a foot on the ground, `u` of the way through the stance."""
    travel = g["speed"] * g["stance"] * g["frames"] / FPS
    if u < 0.22:
        pitch = g["strike"] * (1.0 - smooth(u / 0.22))
    elif u > 0.62:
        pitch = g["toe_off"] * smooth((u - 0.62) / 0.38)
    else:
        pitch = 0.0
    pivot = HEEL if pitch > 0 else BALL
    c, s = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    f, z = -pivot, ankle_z
    return pivot + c * f - s * z + travel * (0.5 - u), s * f + c * z, pitch


def foot_path(g, ankle_z, t):
    """Ankle (forward, up) and foot pitch of one foot at `t` of the cycle; it lands at t = 0."""
    stance = g["stance"]
    if t < stance:
        f, z, pitch = planted(g, ankle_z, t / stance)
        # The whole path is centred under the hips: heel and ball offsets would push it forward.
        return f - (HEEL + BALL) * 0.25, z, pitch
    u = (t - stance) / (1.0 - stance)
    f0, z0, p0 = planted(g, ankle_z, 1.0)
    f1, z1, p1 = planted(g, ankle_z, 0.0)
    shift = (HEEL + BALL) * 0.25
    f0, f1 = f0 - shift, f1 - shift
    # A cubic from toe-off to landing that leaves and arrives with the ground's own speed.
    travel = g["speed"] * g["stance"] * g["frames"] / FPS
    m = -travel / stance * (1.0 - stance) * g["reach"]
    u2, u3 = u * u, u * u * u
    f = (2 * u3 - 3 * u2 + 1) * f0 + (u3 - 2 * u2 + u) * m + (-2 * u3 + 3 * u2) * f1 + (u3 - u2) * m
    z = z0 + (z1 - z0) * smooth(u) + g["lift"] * math.sin(math.pi * u) ** 2 + g["kick"] * math.sin(math.pi * u ** 0.65) ** 2
    pitch = p0 + (p1 - p0) * smooth(min(1.0, u * 1.15))
    return f, z, pitch


class Rig:
    def __init__(self, arm):
        self.arm = arm
        self.bones = arm.data.bones
        self.head = {b.name: b.head_local.copy() for b in self.bones}
        self.thigh = (self.head["Shin_L"] - self.head["Thigh_L"]).length
        self.shin = (self.head["Foot_L"] - self.head["Shin_L"]).length
        self.ankle_z = self.head["Foot_L"].z

    def turn(self, name, rot):
        """Turns the pose bone by `rot` (armature space) from its rest orientation, at the place its parent puts it."""
        bpy.context.view_layer.update()
        bone = self.arm.pose.bones[name]
        world = (rot @ bone.bone.matrix_local.to_3x3()).to_4x4()
        world.translation = bone.matrix.translation
        bone.matrix = world

    def pose(self, g, t):
        a = 2.0 * math.pi * t
        legs = {side: foot_path(g, self.ankle_z, (t + phase) % 1.0) for side, phase in (("L", 0.0), ("R", 0.5))}
        # Walking is highest over the standing leg, running is lowest there: two waves a cycle.
        mid = g["stance"] * 0.5
        hip_z = g["hip"] + g["bob"] * math.cos(4.0 * math.pi * (t - mid))
        yaw = g["hip_yaw"] * math.cos(a)  # the left hip leads when the left foot lands
        # The pelvis tips down on the side of the swinging leg.
        roll = g["hip_roll"] * math.sin(a)
        pelvis = rz(-yaw) @ ry(-roll)
        # No standing leg may be stretched beyond its length.
        for side, (f, z, _pitch) in legs.items():
            if (t + (0.0 if side == "L" else 0.5)) % 1.0 < g["stance"]:
                reach = (self.thigh + self.shin) * 0.995
                hip_z = min(hip_z, z + math.sqrt(max(reach * reach - f * f, 0.04)) + (self.head["Hips"].z - self.head["Thigh_L"].z))

        hips = self.arm.pose.bones["Hips"]
        hips.location = Vector((0, 0, 0))
        hips.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()
        world = (pelvis @ hips.bone.matrix_local.to_3x3()).to_4x4()
        world.translation = Vector((0.012 * math.sin(a), 0.0, hip_z))
        hips.matrix = world
        chest_yaw = g["chest_yaw"] * math.cos(a)
        self.turn("Spine", rz(chest_yaw * 0.2) @ rx(g["lean"] * 0.6))
        self.turn("Chest", rz(chest_yaw) @ rx(g["lean"]))
        self.turn("Neck", rz(chest_yaw * 0.3) @ rx(g["lean"] * 0.5))
        self.turn("Head", rx(g["lean"] * 0.2))

        for side, sign in (("L", 1.0), ("R", -1.0)):
            f, z, pitch = legs[side]
            bpy.context.view_layer.update()
            hip = self.arm.pose.bones["Thigh_" + side].head.copy()
            ankle = Vector((sign * FOOT_X, -f, z))
            line = ankle - hip
            d = min(line.length, (self.thigh + self.shin) * 0.999)
            along = line.normalized()
            bend = math.acos(max(-1.0, min(1.0, (self.thigh ** 2 + d * d - self.shin ** 2) / (2 * self.thigh * d))))
            forward = Vector((0, -1, 0))
            out = (forward - along * forward.dot(along)).normalized()
            knee = hip + (along * math.cos(bend) + out * math.sin(bend)) * self.thigh
            for name, start, end, child in (("Thigh_", hip, knee, "Shin_"), ("Shin_", knee, hip + along * d, "Foot_")):
                rest = self.head[child + side] - self.head[name + side]
                self.turn(name + side, rest.rotation_difference(end - start).to_matrix())
            self.turn("Foot_" + side, rx(-pitch))
            # The arm goes with the opposite leg.
            swing = -sign * math.cos(a)
            angle = g["arm_bias"] + g["arm"] * swing
            elbow = g["elbow"] + g["elbow_swing"] * max(0.0, swing)
            inward = ry(sign * g["adduct"])
            self.turn("UpperArm_" + side, rz(chest_yaw) @ rx(-angle) @ inward)
            fore = rz(chest_yaw) @ rx(-(angle + elbow)) @ inward
            self.turn("Forearm_" + side, fore)
            self.turn("Hand_" + side, fore)


KEYED = ["Hips", "Spine", "Chest", "Neck", "Head"] + [
    part + side for side in ("_L", "_R") for part in ("Thigh", "Shin", "Foot", "UpperArm", "Forearm", "Hand")
]


def bake(rig, name, g):
    arm = rig.arm
    for track in list(arm.animation_data.nla_tracks):
        if track.name.split("_")[0] == name:
            arm.animation_data.nla_tracks.remove(track)
    for action in list(bpy.data.actions):
        if action.name.split("_")[0] == name:
            bpy.data.actions.remove(action)
    for bone in arm.pose.bones:
        bone.rotation_mode = "QUATERNION"
        bone.matrix_basis = Matrix.Identity(4)
    action = bpy.data.actions.new(name)
    arm.animation_data.action = action
    previous = {}
    for i in range(g["frames"] + 1):
        rig.pose(g, (i % g["frames"]) / g["frames"])
        bpy.context.view_layer.update()
        for bone_name in KEYED:
            bone = arm.pose.bones[bone_name]
            quat = bone.rotation_quaternion.copy()
            if bone_name in previous and quat.dot(previous[bone_name]) < 0:
                quat.negate()
                bone.rotation_quaternion = quat
            previous[bone_name] = quat
            bone.keyframe_insert("rotation_quaternion", frame=i + 1)
        arm.pose.bones["Hips"].keyframe_insert("location", frame=i + 1)
    arm.animation_data.action = None
    track = arm.animation_data.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action)
    for bone in arm.pose.bones:
        bone.matrix_basis = Matrix.Identity(4)
    print("baked", name, g["frames"], "frames at", g["speed"], "m/s", flush=True)


def main():
    source, out = sys.argv[sys.argv.index("--") + 1:][:2]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = FPS
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(source))
    arm = max((o for o in bpy.data.objects if o.type == "ARMATURE"), key=lambda o: len(o.data.bones))
    mesh = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.polygons))
    arm.animation_data_create()
    arm.animation_data.action = None
    for track in arm.animation_data.nla_tracks:
        track.mute = True
    rig = Rig(arm)
    bake(rig, "Walk", WALK)
    bake(rig, "Jog", JOG)
    for track in arm.animation_data.nla_tracks:
        track.mute = False
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    mesh.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(out), export_format="GLB", use_selection=True, export_animations=True,
        export_animation_mode="NLA_TRACKS", export_skins=True, export_image_format="JPEG",
    )
    print("wrote", out, os.path.getsize(out), flush=True)


if __name__ == "__main__":
    main()
