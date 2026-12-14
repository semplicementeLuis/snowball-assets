import math
import os
import re

path = os.path.expanduser("~/snowball-assets/build_grand_tree.py")
with open(path, "r") as f:
    src = f.read()

# Replace everything from "    m_magenta = make_mat" up to "    # 2. Pile of Chunky Cartoon Gift Boxes"
new_block = '''    def tier_surface(bz, h, rad, lobes, twist, z_f, ang):
        rings = [
            (0.00, 1.00, 0.14),
            (0.38, 0.72, 0.08),
            (0.75, 0.36, 0.03),
            (1.00, 0.00, 0.00),
        ]
        for k in range(len(rings) - 1):
            z0, r0, w0 = rings[k]
            z1, r1, w1 = rings[k + 1]
            if z0 <= z_f <= z1:
                t = (z_f - z0) / max(z1 - z0, 1e-6)
                rf = r0 + (r1 - r0) * t
                wf = w0 + (w1 - w0) * t
                lw = math.cos(ang * lobes)
                r = rad * rf * (1.0 + wf * lw)
                droop = -0.14 * (1.0 - z_f) * (0.5 + 0.5 * lw)
                return r, bz + z_f * h + droop
        return 0.0, bz + h

    m_magenta = make_mat("magenta_orn", (0.90, 0.22, 0.62), roughness=0.18, metallic=0.25)
    m_garland_gold = make_mat("garland_gold", (0.98, 0.78, 0.24), roughness=0.26, metallic=0.72)
    orn_mats = [m_red, m_gold, m_mint, m_blue, m_magenta]

    for t_idx, (bz, h, rad, lobes, twist) in enumerate(tiers):
        create_lobed_bough_tier(f"tree_tier_{t_idx}", bz, h, rad, lobes, m_pine, twist=twist)

        # 1. Soft sculpted snow tufts hugging the outer lobe tips (low, natural, never pancake-like)
        for l_idx in range(lobes):
            ang = (l_idx / lobes) * math.pi * 2.0 + twist
            r_s, z_s = tier_surface(bz, h, rad, lobes, twist, 0.16, ang)
            tuft_r = 0.19 - t_idx * 0.022
            px = math.cos(ang) * (r_s + 0.02)
            py = math.sin(ang) * (r_s + 0.02)
            sn = sphere(f"bough_snow_{t_idx}_{l_idx}", tuft_r, (px, py, z_s + 0.02), m_snow, segs=8, rings=5, scale=(1.15, 0.95, 0.34))
            sn.rotation_euler = (0.0, 0.0, ang)

        # 2. Clean glossy baubles positioned strictly tangent/outside the exact bough surface (zero clipping, no ugly sticks!)
        o_rad = 0.175 - t_idx * 0.018
        # Lower ring of baubles nestled between lobe tips
        for l_idx in range(lobes):
            ang = ((l_idx + 0.5) / lobes) * math.pi * 2.0 + twist
            r_s, z_s = tier_surface(bz, h, rad, lobes, twist, 0.18, ang)
            br = r_s + o_rad * 0.78
            bx = math.cos(ang) * br
            by = math.sin(ang) * br
            b_mat = orn_mats[(t_idx * 2 + l_idx) % 5]
            sphere(f"orn_lo_{t_idx}_{l_idx}", o_rad, (bx, by, z_s - 0.04), b_mat, segs=12, rings=8)

        # Mid-tier accent baubles on lower 3 tiers (staggered cleanly outside surface)
        if t_idx < 3:
            mid_count = max(4, lobes - 2)
            for m_idx in range(mid_count):
                ang = (m_idx / mid_count) * math.pi * 2.0 + twist + 0.25
                r_s, z_s = tier_surface(bz, h, rad, lobes, twist, 0.50, ang)
                mr = r_s + o_rad * 0.72
                mx = math.cos(ang) * mr
                my = math.sin(ang) * mr
                m_mat = orn_mats[(t_idx + m_idx + 2) % 5]
                sphere(f"orn_hi_{t_idx}_{m_idx}", o_rad * 0.84, (mx, my, z_s - 0.02), m_mat, segs=12, rings=8)

        # 3. Draped golden beaded garland swag around each tier!
        swag_pts = []
        n_garland = lobes * 6
        for g_idx in range(n_garland):
            u = g_idx / n_garland
            ang = u * math.pi * 2.0 + twist
            # Gentle scalloped swag dip between lobes
            swag = 0.5 - 0.5 * math.cos(u * lobes * math.pi * 2.0)
            z_f = 0.34 - 0.12 * swag
            r_s, z_s = tier_surface(bz, h, rad, lobes, twist, z_f, ang)
            gr = r_s + 0.065
            swag_pts.append((math.cos(ang) * gr, math.sin(ang) * gr, z_s + 0.02))

        cd = bpy.data.curves.new(f"garland_curve_{t_idx}", type="CURVE")
        cd.dimensions = "3D"
        cd.bevel_depth = 0.036 - t_idx * 0.003
        cd.bevel_resolution = 2
        sp = cd.splines.new("POLY")
        sp.points.add(len(swag_pts) - 1)
        for i, (gx, gy, gz) in enumerate(swag_pts):
            sp.points[i].co = (gx, gy, gz, 1.0)
        sp.use_cyclic_u = True
        g_obj = bpy.data.objects.new(f"tree_garland_{t_idx}", cd)
        bpy.context.collection.objects.link(g_obj)
        bpy.ops.object.select_all(action="DESELECT")
        g_obj.select_set(True)
        bpy.context.view_layer.objects.active = g_obj
        bpy.ops.object.convert(target="MESH")
        g_obj.data.materials.append(m_garland_gold)

    # 3D Faceted Diamond Star Topper with sleek tapered gold collar (NO thick brown cylinder!)
    star_mesh = bpy.data.meshes.new("tree_star_topper")
    star_obj = bpy.data.objects.new("tree_star_topper", star_mesh)
    bpy.context.collection.objects.link(star_obj)
    bm = bmesh.new()
    v_front = bm.verts.new((0, -0.24, 0))
    v_back = bm.verts.new((0, 0.24, 0))
    ring = []
    for i in range(10):
        ang = (i / 10.0) * math.pi * 2.0 + math.pi / 2.0
        r = 0.72 if i % 2 == 0 else 0.32
        ring.append(bm.verts.new((math.cos(ang) * r, 0, math.sin(ang) * r)))
    for i in range(10):
        ni = (i + 1) % 10
        bm.faces.new((v_front, ring[i], ring[ni]))
        bm.faces.new((v_back, ring[ni], ring[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(star_mesh)
    bm.free()
    star_obj.location = (0, 0, 7.12)
    m_star = make_mat("star_gold_glow", (1.0, 0.84, 0.26), roughness=0.18, metallic=0.58, emission=1.35)
    star_obj.data.materials.append(m_star)

    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.15, radius2=0.06, depth=0.34, location=(0, 0, 6.70))
    mount = bpy.context.active_object
    mount.name = "star_mount"
    bpy.ops.object.shade_smooth()
    mount.data.materials.append(m_gold)
'''

new_src, count = re.subn(
    r"    m_magenta = make_mat\(.*?\n\n    # 2\. Pile of Chunky Cartoon Gift Boxes",
    new_block + "\n    # 2. Pile of Chunky Cartoon Gift Boxes",
    src,
    flags=re.S,
)
assert count == 1, f"Expected 1 replacement, got {count}"
with open(path, "w") as f:
    f.write(new_src)
print("PATCHED build_grand_tree.py OK")
