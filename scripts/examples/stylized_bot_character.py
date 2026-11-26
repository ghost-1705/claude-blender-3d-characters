"""Example: Complete procedural 3D character ("AtlasBot") built via bpy.

This script demonstrates the exact clean structure Claude generates inside Blender
when given a single procedural character prompt (see prompts/single-prompt-procedural-robot.md).

Run inside Blender:
    blender --background --python scripts/examples/stylized_bot_character.py
or paste into Blender's Scripting workspace and click Run Script.
"""

import math
import bpy
from mathutils import Vector


def clear_scene() -> None:
    """Remove all existing objects, orphan meshes, and materials."""
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)

    for block_collection in (
        bpy.data.meshes,
        bpy.data.materials,
        bpy.data.lights,
        bpy.data.cameras,
        bpy.data.armatures,
    ):
        for block in list(block_collection):
            if block.users == 0:
                block_collection.remove(block)


def set_bsdf_input(bsdf: bpy.types.Node, names: tuple[str, ...], value) -> None:
    """Safely assign a Principled BSDF socket across Blender 3.x and 4.x."""
    for name in names:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return


def make_material(
    name: str,
    base_color: tuple[float, float, float, float],
    metallic: float = 0.0,
    roughness: float = 0.5,
    emission_color: tuple[float, float, float, float] | None = None,
    emission_strength: float = 0.0,
) -> bpy.types.Material:
    """Create a Blender 3.x/4.x compatible Principled BSDF material."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, ("Base Color",), base_color)
        set_bsdf_input(bsdf, ("Metallic",), metallic)
        set_bsdf_input(bsdf, ("Roughness",), roughness)
        if emission_color is not None:
            set_bsdf_input(bsdf, ("Emission Color", "Emission"), emission_color)
            set_bsdf_input(bsdf, ("Emission Strength",), emission_strength)
    return mat


def get_or_create_collection(name: str) -> bpy.types.Collection:
    """Return or create a scene-linked collection."""
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def finalize_part(
    obj: bpy.types.Object,
    name: str,
    collection: bpy.types.Collection,
    parent: bpy.types.Object,
    material: bpy.types.Material,
    subsurf: int = 0,
    bevel: float = 0.0,
) -> bpy.types.Object:
    """Name, smooth, assign modifiers/material, and parent a character part."""
    obj.name = name
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    collection.objects.link(obj)

    if obj.type == "MESH" and obj.data.polygons:
        obj.data.polygons.foreach_set("use_smooth", [True] * len(obj.data.polygons))
        obj.data.update()

    if bevel > 0.0:
        bev = obj.modifiers.new(name="Bevel", type="BEVEL")
        bev.width = bevel
        bev.segments = 3

    if subsurf > 0:
        sub = obj.modifiers.new(name="Subdivision", type="SUBSURF")
        sub.levels = subsurf
        sub.render_levels = subsurf

    if material is not None:
        obj.data.materials.append(material)

    world_mat = obj.matrix_world.copy()
    obj.parent = parent
    obj.matrix_parent_inverse = parent.matrix_world.inverted()
    obj.matrix_world = world_mat
    return obj


def build_atlas_bot() -> bpy.types.Object:
    """Construct the AtlasBot character hierarchy grounded at Z = 0."""
    char_col = get_or_create_collection("AtlasBot_Character")

    root = bpy.data.objects.new("AtlasBot_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.25
    char_col.objects.link(root)

    # Materials
    mat_white = make_material("Ceramic_White", (0.88, 0.87, 0.84, 1.0), metallic=0.05, roughness=0.35)
    mat_metal = make_material("Gunmetal_Dark", (0.14, 0.15, 0.17, 1.0), metallic=0.85, roughness=0.35)
    mat_orange = make_material("Accent_Orange", (0.92, 0.34, 0.08, 1.0), metallic=0.25, roughness=0.28)
    mat_visor = make_material("Visor_Glass", (0.02, 0.03, 0.05, 1.0), metallic=0.1, roughness=0.05)
    mat_glow = make_material(
        "Glow_Cyan",
        (0.15, 0.88, 1.0, 1.0),
        roughness=0.2,
        emission_color=(0.15, 0.88, 1.0, 1.0),
        emission_strength=6.0,
    )

    # Torso & Chest Core
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.82))
    torso = finalize_part(bpy.context.active_object, "AtlasBot_Torso", char_col, root, mat_white, subsurf=2, bevel=0.04)
    torso.scale = (0.44, 0.30, 0.48)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.075, depth=0.05, location=(0.0, -0.145, 0.86), rotation=(math.radians(90), 0.0, 0.0))
    finalize_part(bpy.context.active_object, "AtlasBot_ChestBezel", char_col, root, mat_metal, bevel=0.008)

    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.052, depth=0.055, location=(0.0, -0.15, 0.86), rotation=(math.radians(90), 0.0, 0.0))
    finalize_part(bpy.context.active_object, "AtlasBot_ChestCore", char_col, root, mat_glow)

    # Neck & Pelvis
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.065, depth=0.10, location=(0.0, 0.0, 1.08))
    finalize_part(bpy.context.active_object, "AtlasBot_Neck", char_col, root, mat_metal)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.54))
    pelvis = finalize_part(bpy.context.active_object, "AtlasBot_Pelvis", char_col, root, mat_metal, bevel=0.02)
    pelvis.scale = (0.34, 0.22, 0.14)

    # Head, Visor, Eyes & Twin Antennas
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.28))
    head = finalize_part(bpy.context.active_object, "AtlasBot_Head", char_col, root, mat_white, subsurf=2, bevel=0.05)
    head.scale = (0.42, 0.34, 0.30)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, -0.145, 1.28))
    visor = finalize_part(bpy.context.active_object, "AtlasBot_Visor", char_col, root, mat_visor, subsurf=1, bevel=0.025)
    visor.scale = (0.32, 0.06, 0.18)

    for side, sign in (("L", 1.0), ("R", -1.0)):
        # Expressive eyes
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.036, location=(sign * 0.075, -0.175, 1.29))
        eye = finalize_part(bpy.context.active_object, f"AtlasBot_Eye_{side}", char_col, root, mat_glow)
        eye.scale = (0.9, 0.45, 1.2)
        eye.rotation_euler = (0.0, sign * math.radians(-8.0), 0.0)

        # Ear discs & antennas
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.06, depth=0.04, location=(sign * 0.22, 0.0, 1.28), rotation=(0.0, math.radians(90), 0.0))
        finalize_part(bpy.context.active_object, f"AtlasBot_Ear_{side}", char_col, root, mat_orange, bevel=0.008)

        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.012, depth=0.14, location=(sign * 0.23, 0.0, 1.38))
        finalize_part(bpy.context.active_object, f"AtlasBot_Antenna_{side}", char_col, root, mat_metal)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=10, radius=0.022, location=(sign * 0.23, 0.0, 1.46))
        finalize_part(bpy.context.active_object, f"AtlasBot_AntennaTip_{side}", char_col, root, mat_glow)

        # Arms (A-pose)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=14, radius=0.085, location=(sign * 0.27, 0.0, 0.96))
        finalize_part(bpy.context.active_object, f"AtlasBot_Shoulder_{side}", char_col, root, mat_orange)

        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.05, depth=0.22, location=(sign * 0.32, 0.0, 0.82), rotation=(0.0, sign * math.radians(18.0), 0.0))
        finalize_part(bpy.context.active_object, f"AtlasBot_UpperArm_{side}", char_col, root, mat_metal)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.055, location=(sign * 0.36, -0.01, 0.70))
        finalize_part(bpy.context.active_object, f"AtlasBot_Elbow_{side}", char_col, root, mat_white)

        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.055, depth=0.20, location=(sign * 0.38, -0.04, 0.58), rotation=(math.radians(16.0), sign * math.radians(8.0), 0.0))
        finalize_part(bpy.context.active_object, f"AtlasBot_Forearm_{side}", char_col, root, mat_white, bevel=0.01)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.052, location=(sign * 0.39, -0.07, 0.46))
        hand = finalize_part(bpy.context.active_object, f"AtlasBot_Hand_{side}", char_col, root, mat_metal)
        hand.scale = (0.85, 1.1, 1.1)

        # Legs & Boots (boots rest cleanly on Z = 0)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.065, location=(sign * 0.12, 0.0, 0.48))
        finalize_part(bpy.context.active_object, f"AtlasBot_Hip_{side}", char_col, root, mat_metal)

        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.06, depth=0.20, location=(sign * 0.13, 0.0, 0.36))
        finalize_part(bpy.context.active_object, f"AtlasBot_Thigh_{side}", char_col, root, mat_white)

        bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=0.055, depth=0.20, location=(sign * 0.13, 0.0, 0.18))
        finalize_part(bpy.context.active_object, f"AtlasBot_Shin_{side}", char_col, root, mat_metal)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sign * 0.13, -0.03, 0.055))
        boot = finalize_part(bpy.context.active_object, f"AtlasBot_Boot_{side}", char_col, root, mat_white, subsurf=1, bevel=0.02)
        boot.scale = (0.14, 0.22, 0.11)

    # Basic Armature Rig
    arm_data = bpy.data.armatures.new("AtlasBot_Rig_Data")
    arm_obj = bpy.data.objects.new("AtlasBot_Rig", arm_data)
    char_col.objects.link(arm_obj)
    arm_obj.parent = root
    arm_obj.show_in_front = True

    bpy.context.view_layer.objects.active = arm_obj
    bpy.ops.object.mode_set(mode="EDIT")
    bones = arm_data.edit_bones

    def add_bone(bname: str, head_pos: tuple[float, float, float], tail_pos: tuple[float, float, float], parent_bone=None):
        bone = bones.new(bname)
        bone.head = Vector(head_pos)
        bone.tail = Vector(tail_pos)
        if parent_bone is not None:
            bone.parent = parent_bone
        return bone

    b_root = add_bone("Root", (0.0, 0.0, 0.0), (0.0, 0.0, 0.30))
    b_spine = add_bone("Spine", (0.0, 0.0, 0.54), (0.0, 0.0, 1.05), b_root)
    add_bone("Head", (0.0, 0.0, 1.10), (0.0, 0.0, 1.44), b_spine)
    for side, sign in (("L", 1.0), ("R", -1.0)):
        add_bone(f"Arm.{side}", (sign * 0.27, 0.0, 0.96), (sign * 0.39, -0.07, 0.46), b_spine)
        add_bone(f"Leg.{side}", (sign * 0.13, 0.0, 0.48), (sign * 0.13, 0.0, 0.05), b_root)

    bpy.ops.object.mode_set(mode="OBJECT")
    return root


def build_stage() -> None:
    """Create studio backdrop, 3-point lighting, and camera."""
    stage_col = get_or_create_collection("Studio_Stage")

    bpy.ops.mesh.primitive_plane_add(size=12.0, location=(0.0, 1.5, 0.0))
    floor = bpy.context.active_object
    floor.name = "Studio_Floor"
    for col in list(floor.users_collection):
        col.objects.unlink(floor)
    stage_col.objects.link(floor)
    floor.data.materials.append(make_material("Studio_Mat", (0.04, 0.045, 0.055, 1.0), roughness=0.75))

    def add_light(name: str, loc: tuple[float, float, float], rot_deg: tuple[float, float, float], energy: float, size: float, color: tuple[float, float, float]) -> None:
        ldata = bpy.data.lights.new(name=name, type="AREA")
        ldata.energy = energy
        ldata.size = size
        ldata.color = color
        lobj = bpy.data.objects.new(name, ldata)
        lobj.location = loc
        lobj.rotation_euler = tuple(math.radians(a) for a in rot_deg)
        stage_col.objects.link(lobj)

    add_light("Key_Light", (2.4, -2.6, 2.3), (58.0, 0.0, 42.0), 210.0, 2.0, (1.0, 0.96, 0.90))
    add_light("Fill_Light", (-2.6, -2.0, 1.4), (68.0, 0.0, -52.0), 80.0, 2.8, (0.82, 0.90, 1.0))
    add_light("Rim_Light", (-1.4, 2.4, 2.4), (120.0, 0.0, -148.0), 170.0, 1.6, (0.85, 0.95, 1.0))

    target = bpy.data.objects.new("Camera_Target", None)
    target.location = (0.0, 0.0, 0.78)
    stage_col.objects.link(target)

    cam_data = bpy.data.cameras.new("Studio_Camera")
    cam_data.lens = 50.0
    cam = bpy.data.objects.new("Studio_Camera", cam_data)
    cam.location = (1.45, -3.1, 1.08)
    stage_col.objects.link(cam)

    track = cam.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = cam


def set_material_preview() -> None:
    """Switch available 3D Viewports to Material Preview shading."""
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            for space in area.spaces:
                if space.type == "VIEW_3D":
                    space.shading.type = "MATERIAL"


def main() -> None:
    """Build AtlasBot and its studio stage."""
    clear_scene()
    build_atlas_bot()
    build_stage()
    set_material_preview()
    print("AtlasBot 3D character generated successfully.")


if __name__ == "__main__":
    main()
