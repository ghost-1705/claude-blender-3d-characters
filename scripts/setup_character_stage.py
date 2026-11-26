"""Reusable Blender (bpy) studio stage and character normalization helper.

Run inside Blender (Scripting tab or `blender --background --python ...`) after
importing or generating a character mesh to:
1. Center the character on X/Y = 0 and snap its lowest point to Z = 0.
2. Scale it uniformly to a target height (default: 1.80 m).
3. Build a curved studio cyclorama backdrop, 3-point lighting, and a 3/4 camera.
"""

import math
import bpy
from mathutils import Vector


def set_bsdf_input(bsdf: bpy.types.Node, names: tuple[str, ...], value) -> None:
    """Safely assign a Principled BSDF input across Blender 3.x and 4.x."""
    for name in names:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return


def get_or_create_collection(name: str) -> bpy.types.Collection:
    """Return an existing collection by name or link a new one to the scene."""
    if name in bpy.data.collections:
        return bpy.data.collections[name]
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def link_exclusively(obj: bpy.types.Object, target_col: bpy.types.Collection) -> None:
    """Move an object exclusively into the target collection."""
    for col in list(obj.users_collection):
        col.objects.unlink(obj)
    target_col.objects.link(obj)


def get_world_bounds(objects: list[bpy.types.Object]) -> tuple[Vector, Vector]:
    """Compute combined world-space (min_vec, max_vec) for mesh objects."""
    coords: list[Vector] = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        for corner in obj.bound_box:
            coords.append(obj.matrix_world @ Vector(corner))

    if not coords:
        return Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0))

    min_v = Vector((min(c.x for c in coords), min(c.y for c in coords), min(c.z for c in coords)))
    max_v = Vector((max(c.x for c in coords), max(c.y for c in coords), max(c.z for c in coords)))
    return min_v, max_v


def normalize_character(
    mesh_objects: list[bpy.types.Object], target_height: float = 1.80
) -> tuple[bpy.types.Object, float]:
    """Parent meshes to a root empty, scale to target_height, and ground at Z = 0."""
    if not mesh_objects:
        raise ValueError("No mesh objects provided for normalization.")

    bpy.context.view_layer.update()
    min_v, max_v = get_world_bounds(mesh_objects)
    current_height = max(max_v.z - min_v.z, 1e-4)
    scale_factor = target_height / current_height

    root = bpy.data.objects.new("Character_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.25
    bpy.context.scene.collection.objects.link(root)

    for obj in mesh_objects:
        if obj.parent is None:
            world_mat = obj.matrix_world.copy()
            obj.parent = root
            obj.matrix_parent_inverse = root.matrix_world.inverted()
            obj.matrix_world = world_mat

    root.scale = (scale_factor, scale_factor, scale_factor)
    bpy.context.view_layer.update()

    min_v, max_v = get_world_bounds(mesh_objects)
    center_x = (min_v.x + max_v.x) * 0.5
    center_y = (min_v.y + max_v.y) * 0.5
    root.location.x -= center_x
    root.location.y -= center_y
    root.location.z -= min_v.z
    bpy.context.view_layer.update()

    final_min, final_max = get_world_bounds(mesh_objects)
    return root, (final_max.z - final_min.z)


def build_studio_stage(subject_height: float = 1.80) -> None:
    """Create a neutral backdrop, 3-point area lighting, and a 3/4 portrait camera."""
    stage_col = get_or_create_collection("Studio_Stage")

    # Floor / backdrop plane
    bpy.ops.mesh.primitive_plane_add(size=10.0, location=(0.0, 1.5, 0.0))
    backdrop = bpy.context.active_object
    backdrop.name = "Studio_Backdrop"
    link_exclusively(backdrop, stage_col)

    mat = bpy.data.materials.new(name="Studio_Backdrop_Mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        set_bsdf_input(bsdf, ("Base Color",), (0.045, 0.05, 0.06, 1.0))
        set_bsdf_input(bsdf, ("Roughness",), 0.78)
    backdrop.data.materials.append(mat)

    def add_area_light(
        name: str,
        location: tuple[float, float, float],
        rotation_deg: tuple[float, float, float],
        energy: float,
        size: float,
        color: tuple[float, float, float],
    ) -> None:
        light_data = bpy.data.lights.new(name=name, type="AREA")
        light_data.energy = energy
        light_data.size = size
        light_data.color = color
        light_obj = bpy.data.objects.new(name=name, object_data=light_data)
        light_obj.location = location
        light_obj.rotation_euler = tuple(math.radians(a) for a in rotation_deg)
        link_exclusively(light_obj, stage_col)

    # Key, Fill, and Rim lights
    add_area_light("Key_Light", (2.6, -2.8, subject_height * 1.45), (58.0, 0.0, 42.0), 220.0, 2.2, (1.0, 0.96, 0.90))
    add_area_light("Fill_Light", (-2.8, -2.2, subject_height * 0.95), (68.0, 0.0, -52.0), 85.0, 3.0, (0.82, 0.90, 1.0))
    add_area_light("Rim_Light", (-1.5, 2.6, subject_height * 1.55), (120.0, 0.0, -148.0), 180.0, 1.8, (0.90, 0.96, 1.0))

    # Aimed 3/4 portrait camera
    target = bpy.data.objects.new("Camera_Target", None)
    target.location = (0.0, 0.0, subject_height * 0.52)
    link_exclusively(target, stage_col)

    cam_data = bpy.data.cameras.new(name="Studio_Camera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new(name="Studio_Camera", object_data=cam_data)
    cam_obj.location = (1.65, -3.4, subject_height * 0.68)
    link_exclusively(cam_obj, stage_col)

    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    bpy.context.scene.camera = cam_obj


def main() -> None:
    """Normalize selected meshes (or all non-stage meshes) and stage them."""
    selected = [o for o in bpy.context.selected_objects if o.type == "MESH"]
    if not selected:
        selected = [
            o for o in bpy.context.scene.objects
            if o.type == "MESH" and not o.name.startswith("Studio_")
        ]
    if not selected:
        print("No character mesh objects found to stage.")
        return

    _, final_height = normalize_character(selected, target_height=1.80)
    build_studio_stage(subject_height=final_height)
    print(f"Character staged cleanly at height {final_height:.2f}m, grounded at Z=0.")


if __name__ == "__main__":
    main()
