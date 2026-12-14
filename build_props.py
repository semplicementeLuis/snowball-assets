import math
import os
import bpy
import bmesh

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_tex_mat(name, png_name, roughness=0.55):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, f"{png_name}.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_mat(name, srgb, roughness=0.38, metallic=0.0, emission=0.0):
    lin = tuple(c ** 2.2 for c in srgb)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission > 0:
        bsdf.inputs["Emission Color"].default_value = (*lin, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def cube_uv(obj, size=2.0):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=size)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def add_bevel(obj, w=0.04, segs=2):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = w
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(30)


def box(name, size, loc, mat, bevel=0.03, rot=(0, 0, 0), uv_size=1.8):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    cube_uv(obj, uv_size)
    obj.data.materials.append(mat)
    return obj


def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0), bevel=0.0, uv_size=1.4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    cube_uv(obj, uv_size)
    obj.data.materials.append(mat)
    return obj


def sphere(name, r, loc, mat, segs=10, rings=7, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def cone(name, r1, r2, d, loc, mat, verts=10, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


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


# =====================================================================
# 3. CARTOON GINGERBREAD HOT-COCOA KIOSK
# =====================================================================
def build_cocoa_kiosk():
    clear_scene()
    m_gb = make_tex_mat("gb", "gb_cookie_albedo", 0.68)
    m_honey = make_tex_mat("honey", "gb_honey_albedo", 0.62)
    m_choco = make_tex_mat("choco", "gb_choco_albedo", 0.42)
    m_roof = make_tex_mat("roof_red", "roof_red_albedo", 0.40)
    m_cc = make_tex_mat("candy_cane", "candy_cane_albedo", 0.22)
    m_pm = make_tex_mat("peppermint", "peppermint_albedo", 0.25)
    m_gift1 = make_tex_mat("g_dots", "gift_dots_albedo", 0.35)
    m_gift2 = make_tex_mat("g_str", "gift_stripes_albedo", 0.35)
    m_icing = make_mat("icing", (0.99, 0.97, 0.95), 0.32)
    m_red = make_mat("red", (0.88, 0.16, 0.20), 0.28)
    m_mint = make_mat("mint", (0.16, 0.68, 0.48), 0.28)
    m_gold = make_mat("gold", (1.0, 0.80, 0.22), 0.22, metallic=0.78)
    m_cocoa = make_mat("hot_cocoa", (0.28, 0.12, 0.05), 0.16)
    m_pink = make_mat("pink", (1.0, 0.68, 0.78), 0.30)
    m_holly = make_mat("holly", (0.12, 0.52, 0.20), 0.45)
    m_bulb_r = make_mat("b_r", (1.0, 0.24, 0.24), emission=3.0)
    m_bulb_g = make_mat("b_g", (1.0, 0.84, 0.24), emission=3.0)
    m_bulb_m = make_mat("b_m", (0.28, 1.0, 0.56), emission=3.0)

    # 1. Wafer chocolate base + snow trim
    box("kiosk_base", (3.5, 2.75, 0.24), (0, 0, 0.12), m_choco, bevel=0.06)
    box("kiosk_base_ic", (3.35, 2.60, 0.06), (0, 0, 0.25), m_icing, bevel=0.025)

    # 2. Front Gingerbread Service Counter + Side Wings + Dripping Icing Countertop
    box("kiosk_counter", (3.05, 0.82, 0.94), (0, -0.74, 0.70), m_gb, bevel=0.05)
    box("kiosk_wingL", (0.28, 1.75, 0.94), (-1.38, 0.12, 0.70), m_gb, bevel=0.04)
    box("kiosk_wingR", (0.28, 1.75, 0.94), (1.38, 0.12, 0.70), m_gb, bevel=0.04)
    box("kiosk_top", (3.24, 1.02, 0.16), (0, -0.74, 1.20), m_icing, bevel=0.05)
    for i in range(9):
        px = -1.36 + (i / 8.0) * 2.72
        sphere(f"cdrip_{i}", 0.085, (px, -1.24, 1.14), m_icing, segs=7, rings=5, scale=(1, 1, 1.35))

    # Front counter holly garland + peppermint medallions
    cyl("front_pm_L", 0.22, 0.07, (-1.02, -1.18, 0.72), m_pm, verts=16, rot=(math.pi / 2, 0, 0))
    cyl("front_pm_R", 0.22, 0.07, (1.02, -1.18, 0.72), m_pm, verts=16, rot=(math.pi / 2, 0, 0))
    bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.06, location=(0, -1.18, 0.72), rotation=(math.pi / 2, 0, 0))
    w = bpy.context.active_object
    w.name = "front_wreath"
    w.data.materials.append(m_holly)
    sphere("front_bow", 0.06, (0, -1.23, 0.52), m_red, segs=7, rings=5)

    # 3. Rich Countertop Props: Brass Cocoa Urn, Cupcake Stand, and Mugs with Handles!
    # Golden Hot-Cocoa Dispenser Urn on left
    cyl("urn_base", 0.24, 0.08, (-0.98, -0.74, 1.32), m_choco, verts=14)
    cyl("urn_body", 0.20, 0.44, (-0.98, -0.74, 1.58), m_gold, verts=14)
    sphere("urn_lid", 0.20, (-0.98, -0.74, 1.80), m_gold, segs=12, rings=8, scale=(1, 1, 0.55))
    sphere("urn_knob", 0.055, (-0.98, -0.74, 1.94), m_red, segs=8, rings=6)
    cyl("urn_tap", 0.03, 0.14, (-0.98, -0.94, 1.46), m_gold, verts=8, rot=(math.pi / 2, 0, 0))

    # 2-Tier Pastry & Cookie Stand in center
    cyl("stand_pole", 0.04, 0.44, (0.0, -0.74, 1.50), m_gold, verts=10)
    cyl("stand_p1", 0.28, 0.04, (0.0, -0.74, 1.42), m_icing, verts=14)
    cyl("stand_p2", 0.20, 0.04, (0.0, -0.74, 1.66), m_icing, verts=14)
    for cx, cy, cm in ((-0.12, -0.78, m_pink), (0.12, -0.70, m_mint), (0.0, -0.74, m_red)):
        sphere(f"cup_{cx}_{cy}", 0.075, (cx, cy, 1.48 if cy != -0.74 else 1.72), cm, segs=8, rings=6)
        sphere(f"cup_ic_{cx}_{cy}", 0.055, (cx, cy, 1.54 if cy != -0.74 else 1.78), m_icing, segs=7, rings=5)

    # Two Steaming Cocoa Mugs with Handles on right
    for mx, m_col in ((0.78, m_red), (1.12, m_mint)):
        cyl(f"mug_{mx}", 0.11, 0.19, (mx, -0.76, 1.38), m_col, verts=12)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.02, location=(mx + 0.11, -0.76, 1.38), rotation=(0, math.pi / 2, 0))
        bpy.context.active_object.data.materials.append(m_col)
        cyl(f"mug_cc_{mx}", 0.09, 0.02, (mx, -0.76, 1.47), m_cocoa, verts=10)
        sphere(f"mug_wh_{mx}", 0.08, (mx, -0.76, 1.51), m_icing, segs=8, rings=5, scale=(1, 1, 0.65))

    # 4. Back Wall + Double Shelves + Menu Board
    box("kiosk_back", (3.05, 0.26, 2.38), (0, 0.96, 1.40), m_gb, bevel=0.04)
    for sz in (1.35, 1.92):
        box(f"kiosk_sh_{sz}", (2.5, 0.34, 0.08), (0, 0.74, sz), m_choco, bevel=0.02)
    for jx, jc in ((-0.85, m_icing), (-0.30, m_red), (0.30, m_mint), (0.85, m_pink)):
        cyl(f"jar_{jx}", 0.12, 0.26, (jx, 0.74, 1.52), jc, verts=10)
        cyl(f"jar_l_{jx}", 0.13, 0.05, (jx, 0.74, 1.67), m_gold, verts=10)
    for jx, jc in ((-0.70, m_red), (0.0, m_gold), (0.70, m_mint)):
        cyl(f"jar2_{jx}", 0.10, 0.22, (jx, 0.74, 2.07), jc, verts=10)

    # 5. 4 Candy Cane Corner Pillars
    for sx in (-1.40, 1.40):
        for sy in (-1.04, 0.96):
            cyl(f"pillar_{sx}_{sy}", 0.10, 2.68, (sx, sy, 1.52), m_cc, verts=12)

    # 6. Pitched Alpine Chalet Gable Roof (NOT a flat slab!)
    mesh = bpy.data.meshes.new("kiosk_gable")
    g_obj = bpy.data.objects.new("kiosk_gable", mesh)
    bpy.context.collection.objects.link(g_obj)
    bm = bmesh.new()
    hw, hd, bz, pz = 1.65, 1.25, 2.75, 4.05
    v0 = bm.verts.new((-hw, -hd, bz))
    v1 = bm.verts.new((hw, -hd, bz))
    v2 = bm.verts.new((0, -hd, pz))
    v3 = bm.verts.new((-hw, hd, bz))
    v4 = bm.verts.new((hw, hd, bz))
    v5 = bm.verts.new((0, hd, pz))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v3, v0, v2, v5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    cube_uv(g_obj, 2.0)
    g_obj.data.materials.append(m_honey)

    pitch = math.atan2(pz - bz, hw + 0.35)
    slope = math.hypot(hw + 0.35, pz - bz)
    for side in (-1, 1):
        box(f"kiosk_roof_{side}", (slope, 2.95, 0.16), (side * (hw + 0.35) * 0.5, 0, (bz + pz) * 0.5), m_roof, bevel=0.04, rot=(0, side * pitch, 0), uv_size=1.6)
        box(f"kiosk_rsnow_{side}", (slope * 0.85, 2.82, 0.10), (side * (hw + 0.35) * 0.45, 0, (bz + pz) * 0.5 + 0.12), m_icing, bevel=0.04, rot=(0, side * pitch, 0))
    box("kiosk_ridge", (0.24, 3.05, 0.22), (0, 0, pz + 0.08), m_icing, bevel=0.06)

    # Eave icing drips & lights across front gable fascia
    for i in range(9):
        px = -1.55 + (i / 8.0) * 3.10
        sphere(f"rdrip_{i}", 0.10, (px, -1.32, 2.70), m_icing, segs=7, rings=5, scale=(1, 1, 1.3))
        bmat = [m_bulb_r, m_bulb_g, m_bulb_m][i % 3]
        sphere(f"kbulb_{i}", 0.075, (px, -1.34, 2.60), bmat, segs=7, rings=5)

    # Giant Steaming Cocoa Mug Sign mounted proudly in front of the gable!
    cyl("sign_mug", 0.36, 0.50, (0, -1.38, 3.35), m_red, verts=16)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.055, location=(0.35, -1.38, 3.35), rotation=(0, math.pi / 2, 0))
    bpy.context.active_object.data.materials.append(m_red)
    cyl("sign_cocoa", 0.30, 0.04, (0, -1.38, 3.59), m_cocoa, verts=14)
    sphere("sign_whip1", 0.28, (0, -1.38, 3.68), m_icing, segs=10, rings=7, scale=(1, 1, 0.6))
    sphere("sign_whip2", 0.18, (0, -1.38, 3.84), m_icing, segs=8, rings=6, scale=(1, 1, 0.7))
    sphere("sign_cherry", 0.08, (0, -1.38, 3.98), m_red, segs=8, rings=5)
    cyl("sign_cane", 0.045, 0.52, (-0.14, -1.38, 3.82), m_cc, verts=8, rot=(0, -0.35, 0))

    # 7. Gift Boxes stacked cleanly OUTSIDE the kiosk base (never overlapping!)
    ext_gifts = [
        ((-2.22, -0.45, 0.0), (0.68, 0.68, 0.62), 0.25, m_gift1, m_gold),
        ((-2.18, 0.35, 0.0), (0.58, 0.58, 0.52), -0.30, m_gift2, m_red),
        ((-2.22, -0.45, 0.62), (0.42, 0.42, 0.38), 0.55, m_gift2, m_mint),
        ((2.22, -0.35, 0.0), (0.66, 0.66, 0.58), -0.35, m_gift2, m_gold),
        ((2.16, 0.42, 0.0), (0.54, 0.54, 0.48), 0.40, m_gift1, m_red),
    ]
    for idx, (pos, sz, rz, gm, rm) in enumerate(ext_gifts):
        gx, gy, gz = pos
        w, d, h = sz
        box(f"kgift_{idx}", sz, (gx, gy, gz + h * 0.5), gm, bevel=0.035, rot=(0, 0, rz), uv_size=max(w, h))
        box(f"kg_r1_{idx}", (w + 0.04, d * 0.18, h + 0.03), (gx, gy, gz + h * 0.5), rm, bevel=0.01, rot=(0, 0, rz))
        box(f"kg_r2_{idx}", (w * 0.18, d + 0.04, h + 0.03), (gx, gy, gz + h * 0.5), rm, bevel=0.01, rot=(0, 0, rz))
        sphere(f"kg_bow_{idx}", 0.10, (gx, gy, gz + h + 0.06), rm, segs=7, rings=5, scale=(1.4, 0.7, 0.7))

    export_glb("cocoa_kiosk")


# =====================================================================
# 4. CARTOON SNOWMEN (3 HAT VARIANTS)
# =====================================================================
def build_snowman(hat_type):
    clear_scene()
    m_snow = make_mat("snow", (0.98, 0.98, 1.0), 0.55)
    m_coal = make_mat("coal", (0.12, 0.10, 0.12), 0.35)
    m_carrot = make_mat("carrot", (1.0, 0.48, 0.06), 0.40)
    m_wood = make_mat("twig", (0.28, 0.14, 0.06), 0.78)
    m_gold = make_mat("gold", (1.0, 0.80, 0.20), 0.22, metallic=0.7)
    m_red = make_mat("red", (0.90, 0.15, 0.20), 0.38)
    m_mint = make_mat("mint", (0.16, 0.68, 0.46), 0.38)
    m_blue = make_mat("blue", (0.20, 0.54, 0.90), 0.38)
    m_holly = make_mat("holly", (0.12, 0.52, 0.20), 0.45)
    m_eye_hi = make_mat("eye_hi", (1.0, 1.0, 1.0), 0.1, emission=0.8)

    scarf_mat = m_red if hat_type == "santa" else (m_blue if hat_type == "tophat" else m_mint)

    # Plump 3-tier body (squashed slightly for cute cartoon look)
    sphere("sm_bot", 0.62, (0, 0, 0.52), m_snow, segs=16, rings=12, scale=(1.04, 1.0, 0.90))
    sphere("sm_mid", 0.46, (0, 0, 1.18), m_snow, segs=14, rings=10, scale=(1.02, 1.0, 0.92))
    sphere("sm_head", 0.38, (0, 0, 1.72), m_snow, segs=14, rings=10, scale=(1.02, 1.0, 0.95))

    # Cozy scarf + trailing tails
    bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.10, location=(0, 0, 1.44))
    sc = bpy.context.active_object
    sc.name = "sm_scarf"
    bpy.ops.object.shade_smooth()
    sc.data.materials.append(scarf_mat)
    box("sm_tail1", (0.16, 0.07, 0.42), (0.26, -0.34, 1.24), scarf_mat, bevel=0.03, rot=(0.15, -0.25, 0.2))

    # Carrot nose, glossy eyes + white sparkle, coal smile & buttons
    cone("sm_nose", 0.075, 0.01, 0.34, (0, -0.50, 1.72), m_carrot, verts=10, rot=(math.pi / 2, 0, 0))
    for sx in (-0.13, 0.13):
        sphere(f"sm_eye_{sx}", 0.055, (sx, -0.34, 1.82), m_coal, segs=8, rings=6)
        sphere(f"sm_eyehi_{sx}", 0.018, (sx + 0.02, -0.385, 1.84), m_eye_hi, segs=6, rings=4)
    for i, (mx, mz) in enumerate(((-0.12, 1.62), (-0.05, 1.58), (0.05, 1.58), (0.12, 1.62))):
        sphere(f"sm_mouth_{i}", 0.026, (mx, -0.35, mz), m_coal, segs=6, rings=5)
    for by, bz in ((-0.45, 1.24), (-0.47, 1.08), (-0.58, 0.68)):
        sphere(f"sm_btn_{bz}", 0.048, (0, by, bz), m_coal, segs=8, rings=6)

    # Twig arms + colorful mittens
    for side in (-1, 1):
        cyl(f"sm_arm_{side}", 0.035, 0.62, (side * 0.66, -0.05, 1.28), m_wood, verts=8, rot=(0, side * 1.05, 0))
        sphere(f"sm_mit_{side}", 0.11, (side * 0.94, -0.06, 1.44), scarf_mat, segs=8, rings=6, scale=(1.1, 0.9, 0.9))

    # Hat variant
    if hat_type == "santa":
        bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.075, location=(0, 0, 1.98))
        bpy.context.active_object.data.materials.append(m_snow)
        cone("hat_cone", 0.33, 0.04, 0.56, (0.04, 0.04, 2.26), m_red, verts=14, rot=(0.15, -0.18, 0))
        sphere("hat_pom", 0.10, (0.12, 0.10, 2.52), m_snow, segs=8, rings=6)
    elif hat_type == "tophat":
        cyl("hat_brim", 0.46, 0.06, (0, 0, 1.98), m_coal, verts=16)
        cyl("hat_band", 0.31, 0.10, (0, 0, 2.06), m_red, verts=16)
        cyl("hat_crown", 0.29, 0.46, (0, 0, 2.28), m_coal, verts=16)
        sphere("hat_holly", 0.06, (0.26, -0.18, 2.08), m_holly, segs=6, rings=5)
        sphere("hat_berry", 0.04, (0.29, -0.21, 2.08), m_red, segs=6, rings=5)
    else:  # beanie
        bpy.ops.mesh.primitive_torus_add(major_radius=0.33, minor_radius=0.08, location=(0, 0, 1.96))
        bpy.context.active_object.data.materials.append(m_snow)
        sphere("hat_dome", 0.33, (0, 0, 2.02), m_mint, segs=14, rings=8, scale=(1, 1, 0.95))
        sphere("hat_pom", 0.11, (0, 0, 2.38), m_gold, segs=8, rings=6)

    export_glb(f"snowman_{hat_type}")


if __name__ == "__main__":
    build_cocoa_kiosk()
    for h in ("santa", "tophat", "beanie"):
        build_snowman(h)
