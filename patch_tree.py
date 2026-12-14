with open("/home/luis/snowball-assets/build_grand_tree.py", "r") as f:
    src = f.read()

# Replace ornament & bulb & garland section inside build_grand_tree
old_loop = '''    orn_mats = [m_red, m_gold, m_mint, m_blue]
    bulb_mats = [m_bulb_gold, m_bulb_red, m_bulb_mint]

    for t_idx, (bz, h, rad, lobes, twist) in enumerate(tiers):
        create_lobed_bough_tier(f"tree_tier_{t_idx}", bz, h, rad, lobes, m_pine, twist=twist)

        # Pillowy snow puffs nestled on the bough tips!
        for l_idx in range(lobes):
            ang = (l_idx / lobes) * math.pi * 2 + twist
            tip_r = rad * 0.96
            px = math.cos(ang) * tip_r
            py = math.sin(ang) * tip_r
            sphere(
                f"bough_snow_{t_idx}_{l_idx}",
                0.22 - t_idx * 0.025,
                (px, py, bz + 0.08),
                m_snow,
                segs=8,
                rings=6,
                scale=(1.2, 1.2, 0.55),
            )

            # Glossy Christmas bauble hanging under every lobe
            orn_ang = ang + math.pi / lobes
            orn_r = rad * 0.88
            ox = math.cos(orn_ang) * orn_r
            oy = math.sin(orn_ang) * orn_r
            oz = bz + 0.24
            o_mat = orn_mats[(t_idx + l_idx) % 4]
            o_rad = 0.17 - t_idx * 0.015
            sphere(f"orn_{t_idx}_{l_idx}", o_rad, (ox, oy, oz), o_mat, segs=10, rings=8)
            cyl(f"orn_cap_{t_idx}_{l_idx}", o_rad * 0.35, 0.06, (ox, oy, oz + o_rad), m_gold, verts=8)

        # Warm glowing fairy lights spiraling around each tier
        n_bulbs = lobes * 2
        for b_idx in range(n_bulbs):
            frac = b_idx / n_bulbs
            ang = frac * math.pi * 2 + t_idx * 0.4
            bh = bz + 0.35 + ((b_idx % 2) * 0.42)
            br = rad * (1.0 - (bh - bz) / h * 0.65) + 0.08
            sphere(
                f"bulb_{t_idx}_{b_idx}",
                0.08,
                (math.cos(ang) * br, math.sin(ang) * br, bh),
                bulb_mats[(t_idx + b_idx) % 3],
                segs=7,
                rings=5,
            )

        # Golden garland swag draping around tier
        if t_idx < 4:
            swag_pts = lobes * 3
            for s_idx in range(swag_pts):
                ang = (s_idx / swag_pts) * math.pi * 2
                swag_dip = abs(math.sin((s_idx / swag_pts) * math.pi * lobes)) * 0.22
                sr = rad * 0.72 + 0.10
                sz = bz + 0.62 - swag_dip
                sphere(f"garland_{t_idx}_{s_idx}", 0.075, (math.cos(ang) * sr, math.sin(ang) * sr, sz), m_gold, segs=7, rings=5)'''

new_loop = '''    m_magenta = make_mat("magenta_orn", (0.90, 0.22, 0.62), roughness=0.18, metallic=0.25)
    orn_mats = [m_red, m_gold, m_mint, m_blue, m_magenta]

    for t_idx, (bz, h, rad, lobes, twist) in enumerate(tiers):
        create_lobed_bough_tier(f"tree_tier_{t_idx}", bz, h, rad, lobes, m_pine, twist=twist)

        for l_idx in range(lobes):
            ang = (l_idx / lobes) * math.pi * 2 + twist
            tip_r = rad * 0.96
            px = math.cos(ang) * tip_r
            py = math.sin(ang) * tip_r
            sphere(
                f"bough_snow_{t_idx}_{l_idx}",
                0.22 - t_idx * 0.025,
                (px, py, bz + 0.08),
                m_snow,
                segs=8,
                rings=6,
                scale=(1.2, 1.2, 0.55),
            )

            # Colorful glossy Christmas baubles (2 rows per tier, no ugly yellow dots!)
            orn_ang = ang + math.pi / lobes
            orn_r = rad * 0.90
            ox = math.cos(orn_ang) * orn_r
            oy = math.sin(orn_ang) * orn_r
            oz = bz + 0.22
            o_mat = orn_mats[(t_idx * 2 + l_idx) % 5]
            o_rad = 0.20 - t_idx * 0.016
            sphere(f"orn_{t_idx}_{l_idx}", o_rad, (ox, oy, oz), o_mat, segs=12, rings=8)
            cyl(f"orn_cap_{t_idx}_{l_idx}", o_rad * 0.32, 0.07, (ox, oy, oz + o_rad), m_gold, verts=8)

            if t_idx < 4 and l_idx % 2 == 0:
                mid_ang = ang + 0.18
                mid_r = rad * 0.64 + 0.08
                mx = math.cos(mid_ang) * mid_r
                my = math.sin(mid_ang) * mid_r
                mz = bz + h * 0.48
                m_mat = orn_mats[(t_idx + l_idx + 2) % 5]
                sphere(f"orn_hi_{t_idx}_{l_idx}", o_rad * 0.85, (mx, my, mz), m_mat, segs=10, rings=7)
                cyl(f"orn_hicap_{t_idx}_{l_idx}", o_rad * 0.26, 0.05, (mx, my, mz + o_rad * 0.85), m_gold, verts=8)

    # 3D Faceted Diamond Star Topper (sculpted bmesh star with glowing core)
    star_mesh = bpy.data.meshes.new("tree_star_topper")
    star_obj = bpy.data.objects.new("tree_star_topper", star_mesh)
    bpy.context.collection.objects.link(star_obj)
    bm = bmesh.new()
    v_front = bm.verts.new((0, -0.26, 0))
    v_back = bm.verts.new((0, 0.26, 0))
    ring = []
    for i in range(10):
        ang = (i / 10.0) * math.pi * 2 + math.pi / 2
        r = 0.74 if i % 2 == 0 else 0.34
        ring.append(bm.verts.new((math.cos(ang) * r, 0, math.sin(ang) * r)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((v_front, ring[i], ring[ni]))
        bm.faces.new((v_back, ring[ni], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(star_mesh)
    bm.free()
    star_obj.location = (0, 0, 7.22)
    m_star = make_mat("star_gold_glow", (1.0, 0.82, 0.20), roughness=0.18, metallic=0.55, emission=1.4)
    star_obj.data.materials.append(m_star)
    cyl("star_mount", 0.14, 0.36, (0, 0, 6.72), m_gold, verts=10)'''

assert old_loop in src, "old_loop not found"
src = src.replace(old_loop, new_loop)
with open("/home/luis/snowball-assets/build_grand_tree.py", "w") as f:
    f.write(src)
print("PATCH_TREE_OK")
