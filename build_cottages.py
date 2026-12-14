import math
import os
import bpy
import bmesh
from mathutils import Vector, Matrix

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


def create_box(name, size, loc, mat, bevel=0.02, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    obj.data.materials.append(mat)
    return obj


def create_cylinder(name, radius, depth, loc, mat, vertices=16, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    obj.data.materials.append(mat)
    return obj


def create_sphere(name, radius, loc, mat, segs=14, rings=10, scale=(1, 1, 1)):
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


def create_cone(name, r1, r2, depth, loc, mat, vertices=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(
        vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def create_gable_prism(name, width, depth, base_z, peak_z, mat):
    """Triangular prism along Y (front at -Y, back at +Y)."""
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
    obj.data.materials.append(mat)
    return obj


def build_cottage(variant):
    clear_scene()

    # Palette per variant (linear sRGB approximations for rich PBR look)
    if variant == "chocolate":
        wall_col = (0.16, 0.075, 0.04)
        trim_col = (0.85, 0.62, 0.35)
        roof_col = (0.09, 0.038, 0.02)
        door_col = (0.55, 0.10, 0.08)
        accent_col = (0.95, 0.68, 0.20)
    elif variant == "bakery":
        wall_col = (0.68, 0.44, 0.24)
        trim_col = (0.35, 0.14, 0.06)
        roof_col = (0.52, 0.09, 0.09)
        door_col = (0.10, 0.35, 0.22)
        accent_col = (0.98, 0.78, 0.28)
    else:  # gingerbread
        wall_col = (0.42, 0.20, 0.09)
        trim_col = (0.95, 0.90, 0.82)
        roof_col = (0.22, 0.09, 0.045)
        door_col = (0.65, 0.08, 0.08)
        accent_col = (0.12, 0.50, 0.28)

    m_wall = make_mat(f"{variant}_wall", wall_col, roughness=0.72)
    m_trim = make_mat(f"{variant}_trim", trim_col, roughness=0.52)
    m_roof = make_mat(f"{variant}_roof", roof_col, roughness=0.58)
    m_door = make_mat(f"{variant}_door", door_col, roughness=0.45)
    m_accent = make_mat(f"{variant}_accent", accent_col, roughness=0.35)
    m_icing = make_mat("icing_snow", (0.93, 0.96, 1.0), roughness=0.48)
    m_wood = make_mat("cocoa_wood", (0.18, 0.08, 0.04), roughness=0.78)
    m_gold = make_mat("brass_gold", (0.95, 0.72, 0.22), roughness=0.25, metallic=0.82)
    m_candy_red = make_mat("candy_red", (0.78, 0.07, 0.08), roughness=0.25)
    m_window = make_mat(
        "warm_window",
        (1.0, 0.80, 0.35),
        roughness=0.2,
        emission=(1.0, 0.72, 0.24),
        emission_strength=2.6,
    )
    m_holly = make_mat("holly_green", (0.08, 0.36, 0.14), roughness=0.55)

    # 1. Cookie + cobblestone foundation plinth (3.9 x 3.6, height 0.26)
    create_box("foundation_base", (3.92, 3.62, 0.24), (0, 0, 0.12), m_wood, bevel=0.05)
    create_box("foundation_snow", (3.76, 3.46, 0.08), (0, 0, 0.26), m_icing, bevel=0.03)
    # Front stone steps
    create_box("step_1", (1.35, 0.55, 0.12), (0, -1.92, 0.06), m_wood, bevel=0.03)
    create_box("step_2", (1.15, 0.36, 0.12), (0, -1.78, 0.16), m_icing, bevel=0.025)

    # 2. Main house body (3.44 x 3.04, z=0.26..2.46) + Gable (2.46..4.05)
    create_box("main_body", (3.44, 3.04, 2.20), (0, 0, 1.36), m_wall, bevel=0.04)
    create_gable_prism("gable", 3.40, 3.00, 2.44, 4.06, m_wall)

    # Corner timber / icing pilasters with beveled caps
    for sx in (-1.68, 1.68):
        for sy in (-1.48, 1.48):
            create_box(f"pilaster_{sx}_{sy}", (0.18, 0.18, 2.24), (sx, sy, 1.36), m_trim, bevel=0.03)
            create_sphere(f"pilaster_cap_{sx}_{sy}", 0.12, (sx, sy, 2.48), m_gold, segs=10, rings=8)

    # Horizontal timber belt beam
    create_box("belt_beam", (3.54, 3.14, 0.12), (0, 0, 2.44), m_trim, bevel=0.025)

    # 3. Steep Alpine Pitched Roof with scalloped shingle rows
    roof_pitch = math.atan2(1.68, 1.88)
    slope_len = math.hypot(1.88, 1.68) + 0.35
    for side in (-1, 1):
        cx = side * 0.98
        cz = 3.24
        rot_y = side * roof_pitch
        create_box(
            f"roof_panel_{side}",
            (slope_len, 3.44, 0.16),
            (cx, 0, cz),
            m_roof,
            bevel=0.035,
            rot=(0, rot_y, 0),
        )
        # Snow blanket on roof
        create_box(
            f"roof_snow_{side}",
            (slope_len - 0.08, 3.36, 0.09),
            (cx + side * 0.04, 0, cz + 0.10),
            m_icing,
            bevel=0.035,
            rot=(0, rot_y, 0),
        )

    # Ridge beam & festive gumdrops along the crest
    create_box("ridge_beam", (0.24, 3.52, 0.22), (0, 0, 4.10), m_icing, bevel=0.06)
    for idx, y_pos in enumerate((-1.25, -0.42, 0.42, 1.25)):
        mat_g = m_candy_red if idx % 2 == 0 else m_accent
        create_sphere(f"ridge_gumdrop_{idx}", 0.14, (0, y_pos, 4.28), mat_g, segs=12, rings=8, scale=(1, 1, 1.15))

    # Hanging snow icicles along left & right roof eaves
    for side_x in (-1.82, 1.82):
        for idx, sy in enumerate((-1.45, -0.95, -0.45, 0.0, 0.45, 0.95, 1.45)):
            drop_len = 0.22 + (idx % 3) * 0.08
            create_cone(
                f"icicle_{side_x}_{idx}",
                0.06,
                0.005,
                drop_len,
                (side_x, sy, 2.36 - drop_len * 0.5),
                m_icing,
                vertices=8,
                rot=(math.pi, 0, 0),
            )

    # Half-timbering decorative beams on gable & side walls
    for sy in (-1.51, 1.51):
        create_box(f"gable_beam_v_{sy}", (0.12, 0.08, 1.48), (0, sy, 3.22), m_trim, bevel=0.015)
        for side_x in (-0.82, 0.82):
            create_box(
                f"gable_diag_{sy}_{side_x}",
                (0.10, 0.08, 0.82),
                (side_x * 0.85, sy, 2.88),
                m_trim,
                bevel=0.015,
                rot=(0, side_x * 0.68, 0),
            )

    # Raised wooden shingle strips on roof slopes for rich silhouette
    for side in (-1, 1):
        rot_y = side * roof_pitch
        for r_idx, frac in enumerate((0.25, 0.52, 0.78)):
            rx = side * (1.88 * (1.0 - frac))
            rz = 2.46 + 1.66 * frac + 0.14
            create_box(
                f"shingle_strip_{side}_{r_idx}",
                (0.32, 3.38, 0.06),
                (rx, 0, rz),
                m_roof,
                bevel=0.02,
                rot=(0, rot_y, 0),
            )

    # 4. Front Arched Door (-Y face) + Porch Canopy + Candy-Cane Pillars
    create_box("door_frame", (0.98, 0.14, 1.48), (0, -1.53, 1.02), m_trim, bevel=0.03)
    create_box("door_leaf", (0.78, 0.12, 1.36), (0, -1.55, 0.96), m_door, bevel=0.025)
    create_sphere("doorknob", 0.055, (0.24, -1.64, 0.92), m_gold, segs=10, rings=8)
    # Festive wreath on door
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.20, minor_radius=0.055, location=(0, -1.64, 1.26), rotation=(math.pi / 2, 0, 0)
    )
    wreath = bpy.context.active_object
    wreath.name = "door_wreath"
    wreath.data.materials.append(m_holly)
    create_sphere("wreath_bow", 0.065, (0, -1.69, 1.07), m_candy_red, segs=8, rings=6)

    # Porch awning + two candy pillars
    create_box("porch_awning", (1.42, 0.72, 0.12), (0, -1.86, 1.88), m_roof, bevel=0.03, rot=(0.24, 0, 0))
    create_box("porch_snow", (1.46, 0.74, 0.07), (0, -1.86, 1.96), m_icing, bevel=0.025, rot=(0.24, 0, 0))
    for sx in (-0.60, 0.60):
        create_cylinder(f"porch_pillar_{sx}", 0.065, 1.56, (sx, -2.02, 1.02), m_candy_red, vertices=12)
        create_sphere(f"porch_cap_{sx}", 0.09, (sx, -2.02, 1.80), m_icing, segs=10, rings=8)

    # 5. Recessed Glowing Windows (Front, Left, Right, Gable Attic)
    def add_window(name, loc, size_w=0.62, size_h=0.68, rot_z=0.0):
        wx, wy, wz = loc
        # Frame
        create_box(f"{name}_frame", (size_w + 0.14, 0.10, size_h + 0.14), loc, m_trim, bevel=0.02, rot=(0, 0, rot_z))
        # Glowing glass
        create_box(f"{name}_glass", (size_w, 0.12, size_h), loc, m_window, bevel=0.0, rot=(0, 0, rot_z))
        # Cross mullions
        create_box(f"{name}_mul_v", (0.045, 0.14, size_h), loc, m_wood, bevel=0.0, rot=(0, 0, rot_z))
        create_box(f"{name}_mul_h", (size_w, 0.14, 0.045), loc, m_wood, bevel=0.0, rot=(0, 0, rot_z))
        # Snow sill
        dx = math.sin(rot_z) * 0.06
        dy = -math.cos(rot_z) * 0.06
        create_box(
            f"{name}_sill",
            (size_w + 0.22, 0.18, 0.08),
            (wx + dx, wy + dy, wz - size_h * 0.5 - 0.04),
            m_icing,
            bevel=0.02,
            rot=(0, 0, rot_z),
        )

    # Front flanking windows
    add_window("win_front_L", (-1.12, -1.53, 1.32))
    add_window("win_front_R", (1.12, -1.53, 1.32))
    # Front attic round window
    create_cylinder("attic_frame", 0.34, 0.12, (0, -1.50, 3.12), m_trim, vertices=18, rot=(math.pi / 2, 0, 0), bevel=0.015)
    create_cylinder("attic_glass", 0.26, 0.14, (0, -1.50, 3.12), m_window, vertices=16, rot=(math.pi / 2, 0, 0))

    # Side windows (left & right walls)
    for side_x, rz in ((-1.73, -math.pi / 2), (1.73, math.pi / 2)):
        add_window(f"win_side_{side_x}_1", (side_x, -0.68, 1.36), 0.64, 0.72, rz)
        add_window(f"win_side_{side_x}_2", (side_x, 0.68, 1.36), 0.64, 0.72, rz)

    # Back window
    add_window("win_back", (0, 1.53, 1.36), 0.82, 0.72, math.pi)

    # 6. Brick/Wafer Chimney with snow cap (at x=1.08, y=0.62 -> in Three.js x=1.08, z=-0.62)
    create_box("chimney_stack", (0.52, 0.52, 1.65), (1.08, 0.62, 3.55), m_candy_red, bevel=0.03)
    create_box("chimney_collar", (0.64, 0.64, 0.14), (1.08, 0.62, 4.38), m_icing, bevel=0.035)

    # Export GLB
    glb_path = os.path.join(OUT_DIR, f"cottage_{variant}.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")
    return glb_path


if __name__ == "__main__":
    for v in ("gingerbread", "chocolate", "bakery"):
        build_cottage(v)

    # Render quick preview of the last one (bakery) + gingerbread
    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.samples = 16
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.render.resolution_x = 640
    bpy.context.scene.render.resolution_y = 480

    # Add camera & sun light for preview
    bpy.ops.object.camera_add(location=(5.2, -5.8, 3.6))
    cam = bpy.context.active_object
    direction = Vector((0, 0, 1.8)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type="SUN", location=(6, -6, 10))
    sun = bpy.context.active_object
    sun.data.energy = 3.0

    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.05, 0.09, 0.20, 1.0)
    bg.inputs["Strength"].default_value = 0.8

    preview_path = os.path.join(OUT_DIR, "cottage_preview.png")
    bpy.context.scene.render.filepath = preview_path
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW: {preview_path}")
