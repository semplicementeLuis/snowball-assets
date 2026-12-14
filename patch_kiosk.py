with open("/home/luis/snowball-assets/build_props.py", "r") as f:
    src = f.read()

old_kiosk = src[src.index("def build_cocoa_kiosk():"):src.index("# =====================================================================\n# 4. CARTOON SNOWMEN")]

new_kiosk = '''def build_cocoa_kiosk():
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


'''

src = src.replace(old_kiosk, new_kiosk)
with open("/home/luis/snowball-assets/build_props.py", "w") as f:
    f.write(src)
print("PATCH_KIOSK_OK")
