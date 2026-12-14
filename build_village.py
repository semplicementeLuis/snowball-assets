import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, base_color, roughness=0.65, metallic=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*base_color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_bevel(obj, width=0.025, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)


def box(name, size, loc, mat, bevel=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    obj.data.materials.append(mat)
    return obj


def cyl(name, radius, depth, loc, mat, verts=14, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    obj.data.materials.append(mat)
    return obj


def sphere(name, radius, loc, mat, segs=12, rings=8, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segs, ring_count=rings, radius=radius, location=loc
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def cone(name, r1, r2, depth, loc, mat, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(
        vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def gable_prism(name, width, depth, base_z, peak_z, mat, center=(0, 0), rot_z=0.0):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    hw = width / 2.0
    hd = depth / 2.0
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, -hd, base_z))
    v1 = bm.verts.new((hw, -hd, base_z))
    v2 = bm.verts.new((0, -hd, peak_z))
    v3 = bm.verts.new((-hw, hd, base_z))
    v4 = bm.verts.new((hw, hd, base_z))
    v5 = bm.verts.new((0, hd, peak_z))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v3, v0, v2, v5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = (center[0], center[1], 0)
    obj.rotation_euler = (0, 0, rot_z)
    obj.data.materials.append(mat)
    return obj


def shared_mats():
    return {
        "icing": make_mat("icing_snow", (0.93, 0.96, 1.0), roughness=0.48),
        "wood": make_mat("cocoa_wood", (0.17, 0.08, 0.04), roughness=0.78),
        "stone": make_mat("cobble_stone", (0.36, 0.34, 0.35), roughness=0.82),
        "gold": make_mat("brass_gold", (0.95, 0.72, 0.22), roughness=0.25, metallic=0.82),
        "candy_red": make_mat("candy_red", (0.76, 0.07, 0.08), roughness=0.28),
        "holly": make_mat("holly_green", (0.08, 0.36, 0.14), roughness=0.55),
        "window": make_mat(
            "warm_window",
            (1.0, 0.80, 0.35),
            roughness=0.2,
            emission=(1.0, 0.72, 0.24),
            emission_strength=2.6,
        ),
    }


def add_window(name, loc, w, h, rot_z, m_trim, m_win, m_wood, m_icing, shutters=False, m_shut=None):
    wx, wy, wz = loc
    box(f"{name}_fr", (w + 0.12, 0.10, h + 0.12), loc, m_trim, bevel=0.015, rot=(0, 0, rot_z))
    box(f"{name}_gl", (w, 0.12, h), loc, m_win, bevel=0.0, rot=(0, 0, rot_z))
    box(f"{name}_mv", (0.04, 0.14, h), loc, m_wood, bevel=0.0, rot=(0, 0, rot_z))
    box(f"{name}_mh", (w, 0.14, 0.04), loc, m_wood, bevel=0.0, rot=(0, 0, rot_z))
    dx = math.sin(rot_z) * 0.06
    dy = -math.cos(rot_z) * 0.06
    box(
        f"{name}_sill",
        (w + 0.20, 0.16, 0.07),
        (wx + dx, wy + dy, wz - h * 0.5 - 0.04),
        m_icing,
        bevel=0.015,
        rot=(0, 0, rot_z),
    )
    if shutters and m_shut:
        tx = math.cos(rot_z) * (w * 0.5 + 0.18)
        ty = math.sin(rot_z) * (w * 0.5 + 0.18)
        box(f"{name}_shL", (0.20, 0.07, h + 0.04), (wx - tx, wy - ty, wz), m_shut, bevel=0.01, rot=(0, 0, rot_z))
        box(f"{name}_shR", (0.20, 0.07, h + 0.04), (wx + tx, wy + ty, wz), m_shut, bevel=0.01, rot=(0, 0, rot_z))


def add_door(name, loc, rot_z, m_trim, m_door, m_gold, m_holly, m_red):
    dx, dy, dz = loc
    fx = math.sin(rot_z)
    fy = -math.cos(rot_z)
    box(f"{name}_fr", (0.94, 0.14, 1.48), loc, m_trim, bevel=0.025, rot=(0, 0, rot_z))
    box(f"{name}_lf", (0.76, 0.12, 1.36), (dx + fx * 0.02, dy + fy * 0.02, dz - 0.04), m_door, bevel=0.02, rot=(0, 0, rot_z))
    rx = math.cos(rot_z) * 0.22
    ry = math.sin(rot_z) * 0.22
    sphere(f"{name}_knob", 0.05, (dx + fx * 0.10 + rx, dy + fy * 0.10 + ry, dz - 0.06), m_gold, segs=8, rings=6)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.18,
        minor_radius=0.045,
        location=(dx + fx * 0.10, dy + fy * 0.10, dz + 0.24),
        rotation=(math.pi / 2, 0, rot_z),
    )
    w = bpy.context.active_object
    w.name = f"{name}_wreath"
    w.data.materials.append(m_holly)
    sphere(f"{name}_bow", 0.055, (dx + fx * 0.13, dy + fy * 0.13, dz + 0.07), m_red, segs=8, rings=6)


def add_pitched_roof(prefix, width, depth, base_z, peak_z, m_roof, m_icing, center=(0, 0), rot_z=0.0, overhang=0.28):
    hw = width / 2.0 + overhang
    rise = peak_z - base_z
    pitch = math.atan2(rise, hw)
    slope = math.hypot(hw, rise)
    cx, cy = center
    cos_z = math.cos(rot_z)
    sin_z = math.sin(rot_z)

    for side in (-1, 1):
        lx = side * (hw * 0.5)
        wx = cx + lx * cos_z
        wy = cy + lx * sin_z
        cz = base_z + rise * 0.5
        box(
            f"{prefix}_rp_{side}",
            (slope, depth + overhang * 2, 0.14),
            (wx, wy, cz),
            m_roof,
            bevel=0.03,
            rot=(0, side * pitch, rot_z),
        )
        box(
            f"{prefix}_rs_{side}",
            (slope - 0.06, depth + overhang * 1.8, 0.08),
            (wx + side * 0.03 * cos_z, wy + side * 0.03 * sin_z, cz + 0.09),
            m_icing,
            bevel=0.025,
            rot=(0, side * pitch, rot_z),
        )
    box(f"{prefix}_ridge", (0.22, depth + overhang * 2.1, 0.20), (cx, cy, peak_z + 0.04), m_icing, bevel=0.05, rot=(0, 0, rot_z))


def export_glb(name):
    path = os.path.join(OUT_DIR, f"{name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {path} ({os.path.getsize(path)} bytes)")


# 1. TWO-STORY CHALET + CLOCK TOWER
def build_tower_chalet():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("tw_wall", (0.38, 0.19, 0.09), roughness=0.72)
    m_upper = make_mat("tw_upper", (0.58, 0.34, 0.16), roughness=0.68)
    m_roof = make_mat("tw_roof", (0.16, 0.07, 0.04), roughness=0.58)
    m_door = make_mat("tw_door", (0.62, 0.09, 0.09), roughness=0.45)
    m_trim = make_mat("tw_trim", (0.94, 0.89, 0.80), roughness=0.5)

    # Stone foundation
    box("main_base", (3.7, 3.3, 0.30), (-0.2, 0, 0.15), s["stone"], bevel=0.05)
    # 1st floor
    box("main_body_1", (3.2, 2.8, 1.95), (-0.2, 0, 1.25), m_wall, bevel=0.035)
    # 2nd floor overhanging (jettied)
    box("main_body_2", (3.5, 3.1, 1.75), (-0.2, 0, 3.08), m_upper, bevel=0.04)
    box("floor_belt", (3.62, 3.22, 0.14), (-0.2, 0, 2.22), m_trim, bevel=0.025)
    gable_prism("gable", 3.46, 3.06, 3.92, 5.45, m_upper, center=(-0.2, 0))
    add_pitched_roof("main_roof", 3.46, 3.06, 3.92, 5.45, m_roof, s["icing"], center=(-0.2, 0))

    # Front 2nd-floor balcony + railing
    box("balcony_deck", (2.2, 0.68, 0.12), (-0.2, -1.82, 2.26), s["wood"], bevel=0.02)
    box("balcony_rail", (2.2, 0.08, 0.10), (-0.2, -2.12, 2.74), m_trim, bevel=0.015)
    for bx in (-1.2, -0.7, -0.2, 0.3, 0.8):
        box(f"bal_post_{bx}", (0.07, 0.07, 0.44), (bx, -2.12, 2.52), m_trim, bevel=0.01)

    # Attached Clock Tower on +X side
    box("tower_base", (1.35, 1.35, 4.95), (1.72, -0.35, 2.48), m_wall, bevel=0.04)
    cone("tower_spire", 1.05, 0.04, 1.85, (1.72, -0.35, 5.85), s["candy_red"], verts=4, rot=(0, 0, math.pi / 4))
    cone("tower_snow", 1.09, 0.06, 0.45, (1.72, -0.35, 5.20), s["icing"], verts=4, rot=(0, 0, math.pi / 4))
    sphere("tower_finial", 0.14, (1.72, -0.35, 6.82), s["gold"], segs=10, rings=8)
    # Glowing clock face on front of tower
    cyl("clock_rim", 0.42, 0.10, (1.72, -1.04, 4.35), s["gold"], verts=18, rot=(math.pi / 2, 0, 0))
    cyl("clock_face", 0.34, 0.12, (1.72, -1.04, 4.35), s["window"], verts=18, rot=(math.pi / 2, 0, 0))

    # Door & windows
    add_door("door", (-0.2, -1.42, 1.02), 0.0, m_trim, m_door, s["gold"], s["holly"], s["candy_red"])
    box("step", (1.2, 0.45, 0.14), (-0.2, -1.78, 0.07), s["stone"], bevel=0.025)
    add_window("w1L", (-1.18, -1.42, 1.25), 0.56, 0.64, 0.0, m_trim, s["window"], s["wood"], s["icing"], True, m_door)
    add_window("w2L", (-0.95, -1.56, 3.05), 0.58, 0.66, 0.0, m_trim, s["window"], s["wood"], s["icing"])
    add_window("w2R", (0.55, -1.56, 3.05), 0.58, 0.66, 0.0, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wSideL1", (-1.82, -0.5, 1.25), 0.58, 0.66, -math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wSideL2", (-1.96, 0.4, 3.05), 0.58, 0.66, -math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])

    # Chimney
    box("chimney", (0.48, 0.48, 1.4), (-1.1, 0.65, 4.9), s["stone"], bevel=0.03)
    box("chimney_cap", (0.58, 0.58, 0.12), (-1.1, 0.65, 5.62), s["icing"], bevel=0.025)
    export_glb("cottage_tower")


# 2. L-SHAPED COURTYARD COTTAGE
def build_lshape_cottage():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("ls_wall", (0.18, 0.09, 0.05), roughness=0.72)
    m_roof = make_mat("ls_roof", (0.48, 0.10, 0.10), roughness=0.58)
    m_trim = make_mat("ls_trim", (0.88, 0.68, 0.40), roughness=0.52)
    m_door = make_mat("ls_door", (0.10, 0.36, 0.22), roughness=0.45)

    # L-shaped stone patio + foundation
    box("base_main", (3.6, 2.3, 0.24), (0.0, 0.55, 0.12), s["stone"], bevel=0.04)
    box("base_wing", (2.1, 2.2, 0.24), (-0.75, -1.25, 0.12), s["stone"], bevel=0.04)
    box("patio_slab", (1.65, 1.65, 0.12), (0.95, -1.05, 0.06), s["stone"], bevel=0.03)

    # Main back wing (wide along X)
    box("main_body_A", (3.3, 2.0, 2.05), (0.0, 0.55, 1.24), m_wall, bevel=0.035)
    gable_prism("gable_A", 2.0, 3.26, 2.24, 3.55, m_wall, center=(0.0, 0.55), rot_z=math.pi / 2)
    add_pitched_roof("roof_A", 2.0, 3.26, 2.24, 3.55, m_roof, s["icing"], center=(0.0, 0.55), rot_z=math.pi / 2)

    # Perpendicular front-left wing (along Y)
    box("main_body_B", (1.85, 2.0, 2.05), (-0.75, -1.25, 1.24), m_wall, bevel=0.035)
    gable_prism("gable_B", 1.85, 1.98, 2.24, 3.45, m_wall, center=(-0.75, -1.25), rot_z=0.0)
    add_pitched_roof("roof_B", 1.85, 1.98, 2.24, 3.45, m_roof, s["icing"], center=(-0.75, -1.25), rot_z=0.0)

    # Courtyard entrance door facing into courtyard (+X on wing B or -Y on wing A)
    add_door("door", (0.75, -0.46, 0.98), 0.0, m_trim, m_door, s["gold"], s["holly"], s["candy_red"])
    # Courtyard porch awning
    box("awning", (1.35, 0.72, 0.10), (0.75, -0.82, 1.82), m_roof, bevel=0.025, rot=(0.22, 0, 0))
    box("awning_snow", (1.38, 0.74, 0.06), (0.75, -0.82, 1.88), s["icing"], bevel=0.02, rot=(0.22, 0, 0))
    cyl("porch_post", 0.06, 1.56, (1.32, -1.06, 0.96), s["candy_red"], verts=10)

    # Woodpile shed on right side
    box("shed_roof", (0.75, 1.35, 0.08), (1.92, 0.55, 1.28), s["wood"], bevel=0.02, rot=(0, 0.35, 0))
    for i in range(4):
        cyl(f"log_{i}", 0.10, 0.85, (1.82, 0.25 + i * 0.20, 0.42), s["wood"], verts=8, rot=(0, math.pi / 2, 0))

    # Windows
    add_window("wFrontB", (-0.75, -2.26, 1.28), 0.62, 0.68, 0.0, m_trim, s["window"], s["wood"], s["icing"], True, m_roof)
    add_window("wWingRight", (0.18, -1.25, 1.28), 0.54, 0.62, math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wBack", (-0.4, 1.56, 1.28), 0.76, 0.68, math.pi, m_trim, s["window"], s["wood"], s["icing"])

    # Chimney at junction
    box("chimney", (0.46, 0.46, 1.5), (-0.75, 0.55, 3.65), s["stone"], bevel=0.03)
    box("chimney_cap", (0.56, 0.56, 0.12), (-0.75, 0.55, 4.42), s["icing"], bevel=0.025)
    export_glb("cottage_lshape")


# 3. WIDE ALPINE BAKERY / TAVERN (Extended horizontal footprint)
def build_wide_bakery():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("bk_wall", (0.72, 0.48, 0.26), roughness=0.68)
    m_roof = make_mat("bk_roof", (0.56, 0.09, 0.09), roughness=0.55)
    m_trim = make_mat("bk_trim", (0.30, 0.13, 0.06), roughness=0.6)
    m_door = make_mat("bk_door", (0.12, 0.38, 0.24), roughness=0.45)

    box("foundation_base", (4.8, 2.7, 0.24), (0, 0, 0.12), s["stone"], bevel=0.04)
    box("main_body", (4.5, 2.4, 2.05), (0, 0, 1.26), m_wall, bevel=0.035)
    gable_prism("gable", 2.4, 4.46, 2.26, 3.72, m_wall, center=(0, 0), rot_z=math.pi / 2)
    add_pitched_roof("roof", 2.4, 4.46, 2.26, 3.72, m_roof, s["icing"], center=(0, 0), rot_z=math.pi / 2)

    # Two dormer windows on front roof slope
    for dx in (-1.15, 1.15):
        box(f"dormer_b_{dx}", (0.78, 0.65, 0.70), (dx, -0.78, 2.95), m_wall, bevel=0.02)
        gable_prism(f"dormer_g_{dx}", 0.78, 0.65, 3.28, 3.68, m_wall, center=(dx, -0.78))
        add_pitched_roof(f"dormer_r_{dx}", 0.78, 0.65, 3.28, 3.68, m_roof, s["icing"], center=(dx, -0.78), overhang=0.12)
        add_window(f"dormer_w_{dx}", (dx, -1.12, 2.95), 0.44, 0.44, 0.0, m_trim, s["window"], s["wood"], s["icing"])

    # Wide glowing bakery display window + striped awning
    add_window("bakery_display", (-0.95, -1.21, 1.24), 1.48, 0.88, 0.0, m_trim, s["window"], s["wood"], s["icing"])
    box("shop_awning", (1.85, 0.65, 0.10), (-0.95, -1.52, 1.88), s["candy_red"], bevel=0.025, rot=(0.28, 0, 0))
    box("shop_awning_snow", (1.88, 0.67, 0.06), (-0.95, -1.52, 1.94), s["icing"], bevel=0.02, rot=(0.28, 0, 0))

    # Door on right half + hanging golden sign
    add_door("door", (1.15, -1.21, 0.98), 0.0, m_trim, m_door, s["gold"], s["holly"], s["candy_red"])
    box("sign_arm", (0.06, 0.55, 0.06), (1.85, -1.48, 1.95), m_trim, bevel=0.01)
    cyl("sign_disc", 0.24, 0.06, (1.85, -1.68, 1.68), s["gold"], verts=16, rot=(0, math.pi / 2, 0))

    # Chimney
    box("chimney", (0.50, 0.50, 1.4), (-1.55, 0.45, 3.55), s["stone"], bevel=0.03)
    box("chimney_cap", (0.60, 0.60, 0.12), (-1.55, 0.45, 4.28), s["icing"], bevel=0.025)
    export_glb("cottage_wide")


# 4. TINY STORYBOOK ELF COTTAGE (Compact, steep whimsical roof, round door)
def build_tiny_cottage():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("tn_wall", (0.46, 0.23, 0.11), roughness=0.72)
    m_roof = make_mat("tn_roof", (0.10, 0.34, 0.20), roughness=0.55)
    m_trim = make_mat("tn_trim", (0.95, 0.91, 0.84), roughness=0.5)
    m_door = make_mat("tn_door", (0.72, 0.12, 0.10), roughness=0.45)

    cyl("base_round", 1.55, 0.24, (0, 0, 0.12), s["stone"], verts=18, bevel=0.03)
    box("main_body", (2.3, 2.2, 1.65), (0, 0, 1.04), m_wall, bevel=0.05)
    gable_prism("gable", 2.26, 2.16, 1.84, 3.72, m_wall)
    add_pitched_roof("roof", 2.26, 2.16, 1.84, 3.72, m_roof, s["icing"], overhang=0.34)

    # Round hobbit-style front door
    cyl("door_frame", 0.56, 0.14, (0, -1.12, 0.88), m_trim, verts=20, rot=(math.pi / 2, 0, 0), bevel=0.02)
    cyl("door_leaf", 0.46, 0.16, (0, -1.12, 0.88), m_door, verts=20, rot=(math.pi / 2, 0, 0))
    sphere("doorknob", 0.05, (0.20, -1.22, 0.86), s["gold"], segs=8, rings=6)

    # Attic round window + side windows with holly flowerboxes
    cyl("attic_fr", 0.28, 0.12, (0, -1.09, 2.52), m_trim, verts=16, rot=(math.pi / 2, 0, 0))
    cyl("attic_gl", 0.21, 0.14, (0, -1.09, 2.52), s["window"], verts=16, rot=(math.pi / 2, 0, 0))
    add_window("wL", (-1.16, 0, 1.08), 0.54, 0.58, -math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wR", (1.16, 0, 1.08), 0.54, 0.58, math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])

    # Crooked whimsical chimney
    box("chimney", (0.40, 0.40, 1.45), (0.62, 0.45, 3.25), s["candy_red"], bevel=0.03, rot=(0, 0.08, 0))
    box("chimney_cap", (0.50, 0.50, 0.12), (0.68, 0.45, 3.98), s["icing"], bevel=0.025, rot=(0, 0.08, 0))
    export_glb("cottage_tiny")


# 5. TWO-STORY MANSARD VERANDA HOUSE
def build_mansard_house():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("ms_wall", (0.22, 0.11, 0.06), roughness=0.72)
    m_roof = make_mat("ms_roof", (0.14, 0.22, 0.38), roughness=0.52)
    m_trim = make_mat("ms_trim", (0.94, 0.88, 0.78), roughness=0.5)
    m_door = make_mat("ms_door", (0.65, 0.10, 0.10), roughness=0.45)

    box("foundation_base", (3.8, 3.4, 0.28), (0, 0, 0.14), s["stone"], bevel=0.04)
    # 1st floor
    box("main_body", (3.4, 2.7, 2.05), (0, 0.22, 1.30), m_wall, bevel=0.035)

    # Full-width front veranda porch
    box("veranda_deck", (3.5, 0.95, 0.14), (0, -1.48, 0.26), s["wood"], bevel=0.02)
    box("veranda_roof", (3.6, 1.15, 0.12), (0, -1.48, 2.26), m_roof, bevel=0.025, rot=(0.20, 0, 0))
    box("veranda_snow", (3.64, 1.17, 0.07), (0, -1.48, 2.34), s["icing"], bevel=0.02, rot=(0.20, 0, 0))
    for px in (-1.55, -0.65, 0.65, 1.55):
        cyl(f"ver_post_{px}", 0.06, 1.92, (px, -1.86, 1.24), m_trim, verts=10)

    # 2nd floor mansard roof volume (tapered frustum-like box + flat snow cap)
    box("mansard_body", (3.56, 2.86, 1.35), (0, 0.22, 2.98), m_roof, bevel=0.14)
    box("mansard_cap", (3.15, 2.45, 0.14), (0, 0.22, 3.70), s["icing"], bevel=0.05)

    # 2 Dormer windows on 2nd floor
    for dx in (-0.85, 0.85):
        box(f"mdorm_{dx}", (0.76, 0.55, 0.72), (dx, -1.10, 3.02), m_wall, bevel=0.02)
        add_window(f"mdorm_w_{dx}", (dx, -1.39, 3.02), 0.48, 0.48, 0.0, m_trim, s["window"], s["wood"], s["icing"])

    add_door("door", (0, -1.14, 1.04), 0.0, m_trim, m_door, s["gold"], s["holly"], s["candy_red"])
    add_window("w1L", (-1.05, -1.14, 1.32), 0.58, 0.68, 0.0, m_trim, s["window"], s["wood"], s["icing"], True, m_roof)
    add_window("w1R", (1.05, -1.14, 1.32), 0.58, 0.68, 0.0, m_trim, s["window"], s["wood"], s["icing"], True, m_roof)
    add_window("wSL", (-1.71, 0.22, 1.32), 0.62, 0.68, -math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wSR", (1.71, 0.22, 1.32), 0.62, 0.68, math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])

    # Side stone chimney climbing up the outside wall
    box("chimney_ext", (0.55, 0.65, 4.45), (-1.85, 0.35, 2.24), s["stone"], bevel=0.04)
    box("chimney_cap", (0.65, 0.75, 0.14), (-1.85, 0.35, 4.50), s["icing"], bevel=0.03)
    export_glb("cottage_mansard")


# 6. ASYMMETRIC ELF WORKSHOP (Main Hall + Lean-to Side Annex)
def build_elf_workshop():
    clear_scene()
    s = shared_mats()
    m_wall = make_mat("ws_wall", (0.48, 0.26, 0.12), roughness=0.7)
    m_roof = make_mat("ws_roof", (0.52, 0.14, 0.08), roughness=0.55)
    m_trim = make_mat("ws_trim", (0.94, 0.88, 0.76), roughness=0.5)
    m_door = make_mat("ws_door", (0.12, 0.42, 0.26), roughness=0.45)

    box("foundation_base", (4.2, 3.0, 0.24), (0.15, 0, 0.12), s["stone"], bevel=0.04)
    # Main taller hall on left
    box("main_body", (2.6, 2.6, 2.25), (-0.55, 0, 1.36), m_wall, bevel=0.035)
    gable_prism("gable", 2.56, 2.56, 2.46, 3.92, m_wall, center=(-0.55, 0))
    add_pitched_roof("roof", 2.56, 2.56, 2.46, 3.92, m_roof, s["icing"], center=(-0.55, 0))

    # Lower lean-to workshop annex on right
    box("annex_body", (1.45, 2.2, 1.55), (1.42, 0.1, 1.02), m_wall, bevel=0.03)
    box("annex_roof", (1.65, 2.45, 0.12), (1.45, 0.1, 1.98), m_roof, bevel=0.025, rot=(0, 0.32, 0))
    box("annex_snow", (1.62, 2.40, 0.07), (1.47, 0.1, 2.06), s["icing"], bevel=0.02, rot=(0, 0.32, 0))

    # Glowing skylight on annex roof
    box("skylight_fr", (0.72, 0.85, 0.16), (1.42, 0.1, 2.08), m_trim, bevel=0.02, rot=(0, 0.32, 0))
    box("skylight_gl", (0.58, 0.70, 0.18), (1.42, 0.1, 2.09), s["window"], bevel=0.0, rot=(0, 0.32, 0))

    add_door("door", (-0.55, -1.31, 0.98), 0.0, m_trim, m_door, s["gold"], s["holly"], s["candy_red"])
    add_window("wMainL", (-1.86, 0, 1.38), 0.66, 0.72, -math.pi / 2, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wAnnexF", (1.42, -1.01, 1.08), 0.72, 0.58, 0.0, m_trim, s["window"], s["wood"], s["icing"])
    add_window("wAttic", (-0.55, -1.29, 3.02), 0.44, 0.48, 0.0, m_trim, s["window"], s["wood"], s["icing"])

    box("chimney", (0.46, 0.46, 1.35), (-1.15, 0.55, 3.65), s["candy_red"], bevel=0.03)
    box("chimney_cap", (0.56, 0.56, 0.12), (-1.15, 0.55, 4.35), s["icing"], bevel=0.025)
    export_glb("cottage_workshop")


def render_contact_sheet():
    """Render a quick 2x3 overview of all 6 unique houses together."""
    clear_scene()
    models = [
        ("cottage_tower", (-6.0, 3.5, 0)),
        ("cottage_lshape", (0.0, 3.5, 0)),
        ("cottage_wide", (6.2, 3.5, 0)),
        ("cottage_tiny", (-5.5, -3.5, 0)),
        ("cottage_mansard", (0.0, -3.5, 0)),
        ("cottage_workshop", (5.8, -3.5, 0)),
    ]
    for name, loc in models:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_DIR, f"{name}.glb"))
        # Move newly imported root objects
        for obj in bpy.context.selected_objects:
            if obj.parent is None:
                obj.location.x += loc[0]
                obj.location.y += loc[1]
                obj.location.z += loc[2]

    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.samples = 16
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.render.resolution_x = 960
    bpy.context.scene.render.resolution_y = 540

    bpy.ops.object.camera_add(location=(0, -17.5, 10.5))
    cam = bpy.context.active_object
    cam.rotation_euler = (Vector((0, 0.5, 1.6)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type="SUN", location=(8, -10, 16))
    bpy.context.active_object.data.energy = 3.2

    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.05, 0.09, 0.20, 1.0)
    bg.inputs["Strength"].default_value = 0.9

    out_png = os.path.join(OUT_DIR, "village_6_preview.png")
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW: {out_png}")


if __name__ == "__main__":
    build_tower_chalet()
    build_lshape_cottage()
    build_wide_bakery()
    build_tiny_cottage()
    build_mansard_house()
    build_elf_workshop()
    render_contact_sheet()
