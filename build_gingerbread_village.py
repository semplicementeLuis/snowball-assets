import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def save_np_image(name, rgba_float):
    """rgba_float: (H, W, 4) float32 in 0..1"""
    h, w, _ = rgba_float.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(np.clip(rgba_float, 0.0, 1.0).ravel())
    path = os.path.join(TEX_DIR, f"{name}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return path


def generate_all_textures():
    """Generate crisp 512x512 gingerbread, wafer, shingle, candy cane, and peppermint PNGs."""
    rng = np.random.default_rng(42)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S

    def fbm_noise(scale=16):
        # Smooth tiled value noise
        grid = rng.random((scale, scale)).astype(np.float32)
        gy = (yy * scale) % scale
        gx = (xx * scale) % scale
        y0 = np.floor(gy).astype(np.int32) % scale
        x0 = np.floor(gx).astype(np.int32) % scale
        y1 = (y0 + 1) % scale
        x1 = (x0 + 1) % scale
        fy = gy - np.floor(gy)
        fx = gx - np.floor(gx)
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        v00 = grid[y0, x0]
        v10 = grid[y0, x1]
        v01 = grid[y1, x0]
        v11 = grid[y1, x1]
        return (v00 * (1 - fx) + v10 * fx) * (1 - fy) + (v01 * (1 - fx) + v11 * fx) * fy

    n_coarse = fbm_noise(8)
    n_med = fbm_noise(24)
    n_fine = rng.normal(0.0, 0.035, (S, S)).astype(np.float32)

    # 1. Baked Gingerbread Cookie Wall (porous spice cookie + sugar crystals + piped icing border)
    gb = np.zeros((S, S, 4), dtype=np.float32)
    shade = 0.85 + 0.22 * n_coarse + 0.14 * n_med + n_fine
    gb[..., 0] = 0.56 * shade
    gb[..., 1] = 0.27 * shade
    gb[..., 2] = 0.11 * shade
    # Spice speckles (cinnamon/clove)
    specks = rng.random((S, S)) > 0.985
    gb[specks, 0] *= 0.45
    gb[specks, 1] *= 0.42
    gb[specks, 2] *= 0.40
    # Sugar sparkles
    sugar = rng.random((S, S)) > 0.992
    gb[sugar, :3] = 0.96
    gb[..., 3] = 1.0
    save_np_image("tex_gingerbread", gb)

    # 2. Dark Chocolate Wafer / Cookie Grid
    ch = np.zeros((S, S, 4), dtype=np.float32)
    wafer_u = np.abs(np.sin(xx * math.pi * 8.0))
    wafer_v = np.abs(np.sin(yy * math.pi * 8.0))
    groove = np.minimum(wafer_u, wafer_v)
    groove_mask = np.clip((groove - 0.08) / 0.12, 0.0, 1.0)
    c_shade = (0.72 + 0.28 * groove_mask) * (0.90 + 0.15 * n_med + n_fine * 0.5)
    ch[..., 0] = 0.22 * c_shade
    ch[..., 1] = 0.10 * c_shade
    ch[..., 2] = 0.055 * c_shade
    # Powdered sugar dusting in grooves
    dust = (1.0 - groove_mask) * 0.35
    ch[..., 0] = np.clip(ch[..., 0] + dust * 0.7, 0, 1)
    ch[..., 1] = np.clip(ch[..., 1] + dust * 0.65, 0, 1)
    ch[..., 2] = np.clip(ch[..., 2] + dust * 0.65, 0, 1)
    ch[..., 3] = 1.0
    save_np_image("tex_chocolate", ch)

    # 3. Golden Bakery Shortbread Biscuit
    bk = np.zeros((S, S, 4), dtype=np.float32)
    b_shade = 0.88 + 0.18 * n_coarse + 0.12 * n_med + n_fine
    bk[..., 0] = 0.78 * b_shade
    bk[..., 1] = 0.52 * b_shade
    bk[..., 2] = 0.26 * b_shade
    bk[sugar, :3] = 0.98
    bk[..., 3] = 1.0
    save_np_image("tex_bakery", bk)

    # 4. Scalloped Cookie Roof Shingles with white royal icing piping
    sh = np.zeros((S, S, 4), dtype=np.float32)
    rows = 6.0
    cols = 8.0
    ry = yy * rows
    row_idx = np.floor(ry)
    fy = ry - row_idx
    rx = (xx * cols + (row_idx % 2) * 0.5) % 1.0
    # Rounded scallop curve
    scallop_edge = 0.78 + 0.18 * np.sin(rx * math.pi)
    is_icing_rim = (fy > scallop_edge - 0.11) & (fy < scallop_edge + 0.05)
    is_shadow = fy >= scallop_edge + 0.05
    r_shade = 0.88 + 0.16 * n_med + n_fine * 0.6
    sh[..., 0] = 0.44 * r_shade
    sh[..., 1] = 0.14 * r_shade
    sh[..., 2] = 0.08 * r_shade
    sh[is_shadow, :3] *= 0.65
    sh[is_icing_rim, 0] = 0.96
    sh[is_icing_rim, 1] = 0.95
    sh[is_icing_rim, 2] = 0.98
    sh[..., 3] = 1.0
    save_np_image("tex_shingle_red", sh)

    # Green scalloped cookie shingles for tiny cottage
    sh_g = sh.copy()
    sh_g[..., 0] = 0.11 * r_shade
    sh_g[..., 1] = 0.36 * r_shade
    sh_g[..., 2] = 0.20 * r_shade
    sh_g[is_shadow, :3] *= 0.65
    sh_g[is_icing_rim, 0] = 0.96
    sh_g[is_icing_rim, 1] = 0.95
    sh_g[is_icing_rim, 2] = 0.98
    save_np_image("tex_shingle_green", sh_g)

    # Cocoa scalloped cookie shingles
    sh_c = sh.copy()
    sh_c[..., 0] = 0.26 * r_shade
    sh_c[..., 1] = 0.12 * r_shade
    sh_c[..., 2] = 0.06 * r_shade
    sh_c[is_shadow, :3] *= 0.65
    sh_c[is_icing_rim, 0] = 0.96
    sh_c[is_icing_rim, 1] = 0.95
    sh_c[is_icing_rim, 2] = 0.98
    save_np_image("tex_shingle_cocoa", sh_c)

    # 5. Candy Cane Diagonal Stripes
    cc = np.zeros((S, S, 4), dtype=np.float32)
    diag = (xx * 4.0 + yy * 4.0) % 1.0
    red_stripe = (diag < 0.42)
    thin_green = (diag > 0.48) & (diag < 0.54)
    cc[..., 0] = 0.96
    cc[..., 1] = 0.95
    cc[..., 2] = 0.97
    cc[red_stripe, 0] = 0.82
    cc[red_stripe, 1] = 0.08
    cc[red_stripe, 2] = 0.10
    cc[thin_green, 0] = 0.10
    cc[thin_green, 1] = 0.52
    cc[thin_green, 2] = 0.22
    cc[..., 3] = 1.0
    save_np_image("tex_candy_cane", cc)

    # 6. Peppermint Swirl Disc
    pm = np.zeros((S, S, 4), dtype=np.float32)
    dx = xx - 0.5
    dy = yy - 0.5
    rad = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    swirl = np.sin(ang * 6.0 + rad * 18.0) > 0.0
    pm[..., 0] = 0.97
    pm[..., 1] = 0.96
    pm[..., 2] = 0.98
    pm[swirl, 0] = 0.85
    pm[swirl, 1] = 0.09
    pm[swirl, 2] = 0.11
    pm[..., 3] = 1.0
    save_np_image("tex_peppermint", pm)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_tex_mat(name, png_name, roughness=0.68, metallic=0.0, uv_scale=1.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

    tex_node = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, f"{png_name}.png"), check_existing=True)
    tex_node.image = img

    if uv_scale != 1.0:
        uv_node = nt.nodes.new("ShaderNodeTexCoord")
        map_node = nt.nodes.new("ShaderNodeMapping")
        map_node.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
        nt.links.new(uv_node.outputs["UV"], map_node.inputs["Vector"])
        nt.links.new(map_node.outputs["Vector"], tex_node.inputs["Vector"])

    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_mat(name, base_color, roughness=0.55, metallic=0.0, emission=None, emission_strength=0.0):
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


def cube_uv(obj, cube_size=2.0):
    """Apply clean box UV projection so procedural PNG textures tile properly."""
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=cube_size)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def add_bevel(obj, width=0.025, segments=2):
    mod = obj.modifiers.new(name="Bevel", type="BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)


def box(name, size, loc, mat, bevel=0.025, rot=(0, 0, 0), uv_size=2.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    cube_uv(obj, cube_size=uv_size)
    obj.data.materials.append(mat)
    return obj


def cyl(name, radius, depth, loc, mat, verts=14, rot=(0, 0, 0), bevel=0.0, uv_size=1.2):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    cube_uv(obj, cube_size=uv_size)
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
    cube_uv(obj, cube_size=2.0)
    obj.data.materials.append(mat)
    return obj


def shared_mats():
    return {
        "gb": make_tex_mat("gingerbread_wall", "tex_gingerbread", roughness=0.72),
        "choc": make_tex_mat("chocolate_wall", "tex_chocolate", roughness=0.45),
        "bakery": make_tex_mat("bakery_wall", "tex_bakery", roughness=0.68),
        "sh_red": make_tex_mat("shingle_red", "tex_shingle_red", roughness=0.52),
        "sh_green": make_tex_mat("shingle_green", "tex_shingle_green", roughness=0.52),
        "sh_cocoa": make_tex_mat("shingle_cocoa", "tex_shingle_cocoa", roughness=0.52),
        "candy_cane": make_tex_mat("candy_cane", "tex_candy_cane", roughness=0.25),
        "peppermint": make_tex_mat("peppermint", "tex_peppermint", roughness=0.28),
        "icing": make_mat("royal_icing", (0.96, 0.96, 0.99), roughness=0.42),
        "wood": make_mat("cocoa_wood", (0.19, 0.08, 0.04), roughness=0.75),
        "gold": make_mat("brass_gold", (0.96, 0.74, 0.22), roughness=0.24, metallic=0.82),
        "candy_red": make_mat("gum_red", (0.84, 0.08, 0.10), roughness=0.24),
        "candy_green": make_mat("gum_green", (0.10, 0.56, 0.24), roughness=0.24),
        "candy_gold": make_mat("gum_gold", (0.98, 0.76, 0.14), roughness=0.24),
        "candy_blue": make_mat("gum_blue", (0.16, 0.56, 0.92), roughness=0.24),
        "holly": make_mat("holly_green", (0.08, 0.38, 0.14), roughness=0.52),
        "window": make_mat(
            "warm_window",
            (1.0, 0.82, 0.36),
            roughness=0.18,
            emission=(1.0, 0.72, 0.22),
            emission_strength=2.8,
        ),
        "bulb_red": make_mat("bulb_red", (1.0, 0.15, 0.15), emission=(1.0, 0.15, 0.15), emission_strength=3.2),
        "bulb_gold": make_mat("bulb_gold", (1.0, 0.80, 0.20), emission=(1.0, 0.80, 0.20), emission_strength=3.2),
        "bulb_green": make_mat("bulb_green", (0.20, 0.95, 0.40), emission=(0.20, 0.95, 0.40), emission_strength=3.2),
    }


def add_icing_drips_line(prefix, start_pt, end_pt, count, mat_icing, drop_scale=1.0):
    """Creates royal icing scallop blobs + dripping teardrops along an eave or trim."""
    sx, sy, sz = start_pt
    ex, ey, ez = end_pt
    for i in range(count):
        t = i / max(1, count - 1)
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        pz = sz + (ez - sz) * t
        r = (0.085 + (i % 2) * 0.025) * drop_scale
        sphere(f"{prefix}_blob_{i}", r, (px, py, pz), mat_icing, segs=8, rings=6, scale=(1, 1, 1.35))
        if i % 2 == 0:
            drop_h = (0.16 + (i % 3) * 0.06) * drop_scale
            cone(
                f"{prefix}_drip_{i}",
                r * 0.65,
                0.008,
                drop_h,
                (px, py, pz - drop_h * 0.55),
                mat_icing,
                verts=7,
                rot=(math.pi, 0, 0),
            )


def add_fairy_lights_line(prefix, start_pt, end_pt, count, s):
    bulbs = [s["bulb_red"], s["bulb_gold"], s["bulb_green"]]
    sx, sy, sz = start_pt
    ex, ey, ez = end_pt
    for i in range(count):
        t = i / max(1, count - 1)
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        pz = sz + (ez - sz) * t - math.sin(t * math.pi) * 0.08
        sphere(f"{prefix}_b_{i}", 0.055, (px, py, pz), bulbs[i % 3], segs=8, rings=6)


def add_candy_buttons_row(prefix, start_pt, end_pt, count, s):
    candies = [s["candy_red"], s["candy_green"], s["candy_gold"], s["candy_blue"]]
    sx, sy, sz = start_pt
    ex, ey, ez = end_pt
    for i in range(count):
        t = i / max(1, count - 1)
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        pz = sz + (ez - sz) * t
        sphere(f"{prefix}_c_{i}", 0.075, (px, py, pz), candies[i % 4], segs=8, rings=6, scale=(1, 0.55, 1))


def add_peppermint(name, loc, rot_x, rot_z, s, radius=0.26):
    cyl(name, radius, 0.08, loc, s["peppermint"], verts=16, rot=(rot_x, 0, rot_z), uv_size=radius * 2.2)


def add_window(name, loc, w, h, rot_z, s, shutters=False, m_shut=None):
    wx, wy, wz = loc
    box(f"{name}_fr", (w + 0.14, 0.10, h + 0.14), loc, s["icing"], bevel=0.02, rot=(0, 0, rot_z))
    box(f"{name}_gl", (w, 0.12, h), loc, s["window"], bevel=0.0, rot=(0, 0, rot_z))
    box(f"{name}_mv", (0.045, 0.14, h), loc, s["icing"], bevel=0.0, rot=(0, 0, rot_z))
    box(f"{name}_mh", (w, 0.14, 0.045), loc, s["icing"], bevel=0.0, rot=(0, 0, rot_z))
    dx = math.sin(rot_z) * 0.06
    dy = -math.cos(rot_z) * 0.06
    box(
        f"{name}_sill",
        (w + 0.24, 0.18, 0.09),
        (wx + dx, wy + dy, wz - h * 0.5 - 0.04),
        s["icing"],
        bevel=0.025,
        rot=(0, 0, rot_z),
    )
    if shutters and m_shut:
        tx = math.cos(rot_z) * (w * 0.5 + 0.19)
        ty = math.sin(rot_z) * (w * 0.5 + 0.19)
        box(f"{name}_shL", (0.20, 0.07, h + 0.04), (wx - tx, wy - ty, wz), m_shut, bevel=0.015, rot=(0, 0, rot_z))
        box(f"{name}_shR", (0.20, 0.07, h + 0.04), (wx + tx, wy + ty, wz), m_shut, bevel=0.015, rot=(0, 0, rot_z))


def add_door(name, loc, rot_z, m_door, s):
    dx, dy, dz = loc
    fx = math.sin(rot_z)
    fy = -math.cos(rot_z)
    box(f"{name}_fr", (0.98, 0.14, 1.50), loc, s["icing"], bevel=0.03, rot=(0, 0, rot_z))
    box(f"{name}_lf", (0.76, 0.12, 1.36), (dx + fx * 0.02, dy + fy * 0.02, dz - 0.04), m_door, bevel=0.02, rot=(0, 0, rot_z))
    rx = math.cos(rot_z) * 0.22
    ry = math.sin(rot_z) * 0.22
    sphere(f"{name}_knob", 0.055, (dx + fx * 0.10 + rx, dy + fy * 0.10 + ry, dz - 0.06), s["gold"], segs=8, rings=6)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.19,
        minor_radius=0.05,
        location=(dx + fx * 0.10, dy + fy * 0.10, dz + 0.24),
        rotation=(math.pi / 2, 0, rot_z),
    )
    w = bpy.context.active_object
    w.name = f"{name}_wreath"
    w.data.materials.append(s["holly"])
    sphere(f"{name}_bow", 0.06, (dx + fx * 0.14, dy + fy * 0.14, dz + 0.06), s["candy_red"], segs=8, rings=6)
    # Two candy cane posts flanking the door
    for side in (-0.56, 0.56):
        cx = dx + math.cos(rot_z) * side + fx * 0.12
        cy = dy + math.sin(rot_z) * side + fy * 0.12
        cyl(f"{name}_cc_{side}", 0.05, 1.38, (cx, cy, dz - 0.04), s["candy_cane"], verts=10)


def add_pitched_roof(prefix, width, depth, base_z, peak_z, m_roof, m_icing, center=(0, 0), rot_z=0.0, overhang=0.30):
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
            uv_size=1.5,
        )
        # Sculpted royal icing snow cap on top of cookie shingles
        box(
            f"{prefix}_rs_{side}",
            (slope * 0.72, depth + overhang * 1.6, 0.08),
            (wx - side * 0.15 * cos_z, wy - side * 0.15 * sin_z, cz + 0.14),
            m_icing,
            bevel=0.03,
            rot=(0, side * pitch, rot_z),
        )
    # Thick royal icing ridge + gumdrops along the crest
    box(f"{prefix}_ridge", (0.26, depth + overhang * 2.1, 0.22), (cx, cy, peak_z + 0.04), m_icing, bevel=0.06, rot=(0, 0, rot_z))


def export_glb(name):
    path = os.path.join(OUT_DIR, f"{name}.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED: {path} ({os.path.getsize(path)} bytes)")


# 1. TWO-STORY GINGERBREAD CHALET + PEPPERMINT CLOCK TOWER
def build_tower_chalet():
    clear_scene()
    s = shared_mats()

    box("main_base", (3.7, 3.3, 0.30), (-0.2, 0, 0.15), s["choc"], bevel=0.05)
    box("main_body_1", (3.2, 2.8, 1.95), (-0.2, 0, 1.25), s["gb"], bevel=0.04)
    box("main_body_2", (3.5, 3.1, 1.75), (-0.2, 0, 3.08), s["bakery"], bevel=0.04)
    # Piped royal icing corners & belt
    for sx in (-1.78, 1.38):
        for sy in (-1.38, 1.38):
            cyl(f"pipe_1_{sx}_{sy}", 0.065, 1.95, (sx, sy, 1.25), s["icing"], verts=8)
    box("floor_belt", (3.64, 3.24, 0.14), (-0.2, 0, 2.22), s["icing"], bevel=0.03)
    add_icing_drips_line("tw_eave_f", (-1.9, -1.62, 2.16), (1.5, -1.62, 2.16), 11, s["icing"], 0.85)
    add_fairy_lights_line("tw_fl", (-1.9, -1.65, 2.08), (1.5, -1.65, 2.08), 9, s)

    gable_prism("gable", 3.46, 3.06, 3.92, 5.45, s["bakery"], center=(-0.2, 0))
    add_pitched_roof("main_roof", 3.46, 3.06, 3.92, 5.45, s["sh_red"], s["icing"], center=(-0.2, 0))
    add_peppermint("tw_gable_pm", (-0.2, -1.56, 4.55), math.pi / 2, 0, s, 0.28)
    add_candy_buttons_row("tw_ridge_gd", (-0.2, -1.2, 5.62), (-0.2, 1.2, 5.62), 5, s)

    # Balcony with candy cane railings
    box("balcony_deck", (2.2, 0.68, 0.12), (-0.2, -1.82, 2.26), s["choc"], bevel=0.025)
    box("balcony_rail", (2.2, 0.08, 0.10), (-0.2, -2.12, 2.74), s["candy_cane"], bevel=0.015)
    for bx in (-1.2, -0.7, -0.2, 0.3, 0.8):
        cyl(f"bal_post_{bx}", 0.04, 0.44, (bx, -2.12, 2.52), s["icing"], verts=8)

    # Gingerbread Clock Tower
    box("tower_base", (1.35, 1.35, 4.95), (1.72, -0.35, 2.48), s["gb"], bevel=0.04)
    cone("tower_spire", 1.08, 0.04, 1.85, (1.72, -0.35, 5.85), s["sh_red"], verts=4, rot=(0, 0, math.pi / 4))
    cone("tower_snow", 1.12, 0.06, 0.45, (1.72, -0.35, 5.20), s["icing"], verts=4, rot=(0, 0, math.pi / 4))
    sphere("tower_finial", 0.15, (1.72, -0.35, 6.82), s["gold"], segs=10, rings=8)
    cyl("clock_rim", 0.44, 0.10, (1.72, -1.04, 4.35), s["gold"], verts=18, rot=(math.pi / 2, 0, 0))
    cyl("clock_face", 0.35, 0.12, (1.72, -1.04, 4.35), s["window"], verts=18, rot=(math.pi / 2, 0, 0))

    add_door("door", (-0.2, -1.42, 1.02), 0.0, s["candy_red"], s)
    box("step", (1.2, 0.45, 0.14), (-0.2, -1.78, 0.07), s["icing"], bevel=0.025)
    add_window("w1L", (-1.18, -1.42, 1.25), 0.56, 0.64, 0.0, s, True, s["candy_red"])
    add_window("w2L", (-0.95, -1.56, 3.05), 0.58, 0.66, 0.0, s)
    add_window("w2R", (0.55, -1.56, 3.05), 0.58, 0.66, 0.0, s)
    add_window("wSideL1", (-1.82, -0.5, 1.25), 0.58, 0.66, -math.pi / 2, s)
    add_window("wSideL2", (-1.96, 0.4, 3.05), 0.58, 0.66, -math.pi / 2, s)

    box("chimney", (0.48, 0.48, 1.4), (-1.1, 0.65, 4.9), s["candy_cane"], bevel=0.03)
    box("chimney_cap", (0.58, 0.58, 0.12), (-1.1, 0.65, 5.62), s["icing"], bevel=0.025)
    export_glb("cottage_tower")


# 2. L-SHAPED CHOCOLATE WAFER COTTAGE
def build_lshape_cottage():
    clear_scene()
    s = shared_mats()

    box("base_main", (3.6, 2.3, 0.24), (0.0, 0.55, 0.12), s["gb"], bevel=0.04)
    box("base_wing", (2.1, 2.2, 0.24), (-0.75, -1.25, 0.12), s["gb"], bevel=0.04)
    box("patio_slab", (1.65, 1.65, 0.12), (0.95, -1.05, 0.06), s["icing"], bevel=0.03)

    box("main_body_A", (3.3, 2.0, 2.05), (0.0, 0.55, 1.24), s["choc"], bevel=0.04)
    gable_prism("gable_A", 2.0, 3.26, 2.24, 3.55, s["choc"], center=(0.0, 0.55), rot_z=math.pi / 2)
    add_pitched_roof("roof_A", 2.0, 3.26, 2.24, 3.55, s["sh_red"], s["icing"], center=(0.0, 0.55), rot_z=math.pi / 2)

    box("main_body_B", (1.85, 2.0, 2.05), (-0.75, -1.25, 1.24), s["choc"], bevel=0.04)
    gable_prism("gable_B", 1.85, 1.98, 2.24, 3.45, s["choc"], center=(-0.75, -1.25), rot_z=0.0)
    add_pitched_roof("roof_B", 1.85, 1.98, 2.24, 3.45, s["sh_red"], s["icing"], center=(-0.75, -1.25), rot_z=0.0)

    # Icing drips & candy buttons along front gable & eaves
    add_icing_drips_line("ls_drip_f", (-1.65, -2.26, 2.22), (0.15, -2.26, 2.22), 7, s["icing"], 0.8)
    add_candy_buttons_row("ls_cb_f", (-1.4, -2.28, 2.38), (-0.1, -2.28, 2.38), 5, s)
    add_peppermint("ls_pm", (-0.75, -2.26, 2.95), math.pi / 2, 0, s, 0.24)
    add_fairy_lights_line("ls_fl", (0.18, -0.52, 2.15), (1.62, -0.52, 2.15), 6, s)

    add_door("door", (0.75, -0.46, 0.98), 0.0, s["candy_green"], s)
    box("awning", (1.35, 0.72, 0.10), (0.75, -0.82, 1.82), s["sh_red"], bevel=0.025, rot=(0.22, 0, 0))
    box("awning_snow", (1.38, 0.74, 0.06), (0.75, -0.82, 1.88), s["icing"], bevel=0.02, rot=(0.22, 0, 0))
    cyl("porch_post", 0.065, 1.56, (1.32, -1.06, 0.96), s["candy_cane"], verts=10)

    # Cinnamon-stick woodpile shed
    box("shed_roof", (0.75, 1.35, 0.08), (1.92, 0.55, 1.28), s["icing"], bevel=0.02, rot=(0, 0.35, 0))
    for i in range(4):
        cyl(f"log_{i}", 0.10, 0.85, (1.82, 0.25 + i * 0.20, 0.42), s["wood"], verts=8, rot=(0, math.pi / 2, 0))

    add_window("wFrontB", (-0.75, -2.26, 1.28), 0.62, 0.68, 0.0, s, True, s["candy_green"])
    add_window("wWingRight", (0.18, -1.25, 1.28), 0.54, 0.62, math.pi / 2, s)
    add_window("wBack", (-0.4, 1.56, 1.28), 0.76, 0.68, math.pi, s)

    box("chimney", (0.46, 0.46, 1.5), (-0.75, 0.55, 3.65), s["candy_cane"], bevel=0.03)
    box("chimney_cap", (0.56, 0.56, 0.12), (-0.75, 0.55, 4.42), s["icing"], bevel=0.025)
    export_glb("cottage_lshape")


# 3. WIDE GINGERBREAD BAKERY (Extended horizontal footprint)
def build_wide_bakery():
    clear_scene()
    s = shared_mats()

    box("foundation_base", (4.8, 2.7, 0.24), (0, 0, 0.12), s["choc"], bevel=0.04)
    box("main_body", (4.5, 2.4, 2.05), (0, 0, 1.26), s["bakery"], bevel=0.04)
    gable_prism("gable", 2.4, 4.46, 2.26, 3.72, s["bakery"], center=(0, 0), rot_z=math.pi / 2)
    add_pitched_roof("roof", 2.4, 4.46, 2.26, 3.72, s["sh_cocoa"], s["icing"], center=(0, 0), rot_z=math.pi / 2)

    add_icing_drips_line("bk_drip_f", (-2.25, -1.35, 2.20), (2.25, -1.35, 2.20), 13, s["icing"], 0.9)
    add_fairy_lights_line("bk_fl", (-2.25, -1.38, 2.12), (2.25, -1.38, 2.12), 11, s)
    add_candy_buttons_row("bk_ridge_gd", (-2.0, 0, 3.88), (2.0, 0, 3.88), 7, s)

    for dx in (-1.15, 1.15):
        box(f"dormer_b_{dx}", (0.78, 0.65, 0.70), (dx, -0.78, 2.95), s["gb"], bevel=0.02)
        gable_prism(f"dormer_g_{dx}", 0.78, 0.65, 3.28, 3.68, s["gb"], center=(dx, -0.78))
        add_pitched_roof(f"dormer_r_{dx}", 0.78, 0.65, 3.28, 3.68, s["sh_red"], s["icing"], center=(dx, -0.78), overhang=0.12)
        add_window(f"dormer_w_{dx}", (dx, -1.12, 2.95), 0.44, 0.44, 0.0, s)

    add_window("bakery_display", (-0.95, -1.21, 1.24), 1.48, 0.88, 0.0, s)
    box("shop_awning", (1.85, 0.65, 0.10), (-0.95, -1.52, 1.88), s["candy_cane"], bevel=0.025, rot=(0.28, 0, 0))
    box("shop_awning_snow", (1.88, 0.67, 0.06), (-0.95, -1.52, 1.94), s["icing"], bevel=0.02, rot=(0.28, 0, 0))

    add_door("door", (1.15, -1.21, 0.98), 0.0, s["candy_green"], s)
    box("sign_arm", (0.06, 0.55, 0.06), (1.85, -1.48, 1.95), s["wood"], bevel=0.01)
    add_peppermint("sign_disc", (1.85, -1.68, 1.68), 0, math.pi / 2, s, 0.26)

    box("chimney", (0.50, 0.50, 1.4), (-1.55, 0.45, 3.55), s["candy_cane"], bevel=0.03)
    box("chimney_cap", (0.60, 0.60, 0.12), (-1.55, 0.45, 4.28), s["icing"], bevel=0.025)
    export_glb("cottage_wide")


# 4. TINY STORYBOOK ELF GINGERBREAD COTTAGE
def build_tiny_cottage():
    clear_scene()
    s = shared_mats()

    cyl("base_round", 1.55, 0.24, (0, 0, 0.12), s["choc"], verts=18, bevel=0.03)
    box("main_body", (2.3, 2.2, 1.65), (0, 0, 1.04), s["gb"], bevel=0.05)
    gable_prism("gable", 2.26, 2.16, 1.84, 3.72, s["gb"])
    add_pitched_roof("roof", 2.26, 2.16, 1.84, 3.72, s["sh_green"], s["icing"], overhang=0.34)

    add_icing_drips_line("tn_drip_f", (-1.1, -1.12, 1.82), (1.1, -1.12, 1.82), 7, s["icing"], 0.85)
    add_candy_buttons_row("tn_cb", (-0.8, -1.14, 2.02), (0.8, -1.14, 2.02), 5, s)
    add_peppermint("tn_pm", (0, -1.12, 3.12), math.pi / 2, 0, s, 0.22)
    add_candy_buttons_row("tn_ridge", (0, -0.9, 3.90), (0, 0.9, 3.90), 4, s)

    cyl("door_frame", 0.56, 0.14, (0, -1.12, 0.88), s["icing"], verts=20, rot=(math.pi / 2, 0, 0), bevel=0.02)
    cyl("door_leaf", 0.46, 0.16, (0, -1.12, 0.88), s["candy_red"], verts=20, rot=(math.pi / 2, 0, 0))
    sphere("doorknob", 0.05, (0.20, -1.22, 0.86), s["gold"], segs=8, rings=6)

    cyl("attic_fr", 0.28, 0.12, (0, -1.09, 2.48), s["icing"], verts=16, rot=(math.pi / 2, 0, 0))
    cyl("attic_gl", 0.21, 0.14, (0, -1.09, 2.48), s["window"], verts=16, rot=(math.pi / 2, 0, 0))
    add_window("wL", (-1.16, 0, 1.08), 0.54, 0.58, -math.pi / 2, s)
    add_window("wR", (1.16, 0, 1.08), 0.54, 0.58, math.pi / 2, s)

    box("chimney", (0.40, 0.40, 1.45), (0.62, 0.45, 3.25), s["candy_cane"], bevel=0.03, rot=(0, 0.08, 0))
    box("chimney_cap", (0.50, 0.50, 0.12), (0.68, 0.45, 3.98), s["icing"], bevel=0.025, rot=(0, 0.08, 0))
    export_glb("cottage_tiny")


# 5. TWO-STORY GINGERBREAD MANSARD VERANDA HOUSE
def build_mansard_house():
    clear_scene()
    s = shared_mats()

    box("foundation_base", (3.8, 3.4, 0.28), (0, 0, 0.14), s["choc"], bevel=0.04)
    box("main_body", (3.4, 2.7, 2.05), (0, 0.22, 1.30), s["gb"], bevel=0.04)

    # Full-width festive veranda with candy-cane pillars & fairy lights
    box("veranda_deck", (3.5, 0.95, 0.14), (0, -1.48, 0.26), s["bakery"], bevel=0.025)
    box("veranda_roof", (3.6, 1.15, 0.12), (0, -1.48, 2.26), s["sh_red"], bevel=0.025, rot=(0.20, 0, 0))
    box("veranda_snow", (3.64, 1.17, 0.07), (0, -1.48, 2.34), s["icing"], bevel=0.02, rot=(0.20, 0, 0))
    add_icing_drips_line("ms_drip_v", (-1.7, -2.04, 2.12), (1.7, -2.04, 2.12), 11, s["icing"], 0.85)
    add_fairy_lights_line("ms_fl", (-1.7, -2.06, 2.04), (1.7, -2.06, 2.04), 9, s)
    for px in (-1.55, -0.65, 0.65, 1.55):
        cyl(f"ver_post_{px}", 0.065, 1.92, (px, -1.86, 1.24), s["candy_cane"], verts=10)

    # 2nd floor Chocolate Wafer Mansard Roof + thick royal icing snow cap
    box("mansard_body", (3.56, 2.86, 1.35), (0, 0.22, 2.98), s["sh_cocoa"], bevel=0.14, uv_size=1.4)
    box("mansard_cap", (3.15, 2.45, 0.16), (0, 0.22, 3.70), s["icing"], bevel=0.06)
    add_candy_buttons_row("ms_top_gd", (-1.3, -0.95, 3.82), (1.3, -0.95, 3.82), 6, s)

    for dx in (-0.85, 0.85):
        box(f"mdorm_{dx}", (0.76, 0.55, 0.72), (dx, -1.10, 3.02), s["bakery"], bevel=0.02)
        add_window(f"mdorm_w_{dx}", (dx, -1.39, 3.02), 0.48, 0.48, 0.0, s)

    add_door("door", (0, -1.14, 1.04), 0.0, s["candy_red"], s)
    add_window("w1L", (-1.05, -1.14, 1.32), 0.58, 0.68, 0.0, s, True, s["candy_green"])
    add_window("w1R", (1.05, -1.14, 1.32), 0.58, 0.68, 0.0, s, True, s["candy_green"])
    add_window("wSL", (-1.71, 0.22, 1.32), 0.62, 0.68, -math.pi / 2, s)
    add_window("wSR", (1.71, 0.22, 1.32), 0.62, 0.68, math.pi / 2, s)

    box("chimney_ext", (0.55, 0.65, 4.45), (-1.85, 0.35, 2.24), s["choc"], bevel=0.04)
    box("chimney_cap", (0.65, 0.75, 0.14), (-1.85, 0.35, 4.50), s["icing"], bevel=0.03)
    export_glb("cottage_mansard")


# 6. ASYMMETRIC ELF GINGERBREAD WORKSHOP
def build_elf_workshop():
    clear_scene()
    s = shared_mats()

    box("foundation_base", (4.2, 3.0, 0.24), (0.15, 0, 0.12), s["choc"], bevel=0.04)
    box("main_body", (2.6, 2.6, 2.25), (-0.55, 0, 1.36), s["gb"], bevel=0.04)
    gable_prism("gable", 2.56, 2.56, 2.46, 3.92, s["gb"], center=(-0.55, 0))
    add_pitched_roof("roof", 2.56, 2.56, 2.46, 3.92, s["sh_red"], s["icing"], center=(-0.55, 0))

    add_icing_drips_line("ws_drip_f", (-1.8, -1.32, 2.42), (0.7, -1.32, 2.42), 9, s["icing"], 0.85)
    add_peppermint("ws_pm", (-0.55, -1.32, 3.45), math.pi / 2, 0, s, 0.24)
    add_candy_buttons_row("ws_ridge", (-0.55, -1.0, 4.10), (-0.55, 1.0, 4.10), 4, s)

    # Lower Bakery-biscuit annex with glowing skylight
    box("annex_body", (1.45, 2.2, 1.55), (1.42, 0.1, 1.02), s["bakery"], bevel=0.035)
    box("annex_roof", (1.65, 2.45, 0.12), (1.45, 0.1, 1.98), s["sh_green"], bevel=0.025, rot=(0, 0.32, 0))
    box("annex_snow", (1.50, 2.35, 0.07), (1.40, 0.1, 2.08), s["icing"], bevel=0.02, rot=(0, 0.32, 0))
    add_fairy_lights_line("ws_fl", (0.75, -1.08, 1.65), (2.15, -1.08, 1.65), 6, s)

    box("skylight_fr", (0.72, 0.85, 0.16), (1.42, 0.1, 2.08), s["icing"], bevel=0.02, rot=(0, 0.32, 0))
    box("skylight_gl", (0.58, 0.70, 0.18), (1.42, 0.1, 2.09), s["window"], bevel=0.0, rot=(0, 0.32, 0))

    add_door("door", (-0.55, -1.31, 0.98), 0.0, s["candy_green"], s)
    add_window("wMainL", (-1.86, 0, 1.38), 0.66, 0.72, -math.pi / 2, s, True, s["candy_red"])
    add_window("wAnnexF", (1.42, -1.01, 1.08), 0.72, 0.58, 0.0, s)
    add_window("wAttic", (-0.55, -1.29, 2.95), 0.44, 0.48, 0.0, s)

    box("chimney", (0.46, 0.46, 1.35), (-1.15, 0.55, 3.65), s["candy_cane"], bevel=0.03)
    box("chimney_cap", (0.56, 0.56, 0.12), (-1.15, 0.55, 4.35), s["icing"], bevel=0.025)
    export_glb("cottage_workshop")


def render_contact_sheet():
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

    out_png = os.path.join(OUT_DIR, "village_gingerbread_preview.png")
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW: {out_png}")


if __name__ == "__main__":
    generate_all_textures()
    build_tower_chalet()
    build_lshape_cottage()
    build_wide_bakery()
    build_tiny_cottage()
    build_mansard_house()
    build_elf_workshop()
    render_contact_sheet()
