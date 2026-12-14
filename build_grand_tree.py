import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def save_png(name, rgba, is_data=False):
    h, w, _ = rgba.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True, is_data=is_data)
    img.pixels.foreach_set(np.clip(rgba, 0.0, 1.0).ravel())
    path = os.path.join(TEX_DIR, f"{name}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return path


def generate_tree_textures():
    rng = np.random.default_rng(77)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S

    # 1. Seamless Stylized Cartoon Pine Foliage (rich emerald gradient + soft needle tufts + frost)
    pine = np.zeros((S, S, 4), dtype=np.float32)
    wave = 0.5 + 0.5 * np.sin(xx * math.pi * 8.0) * np.cos(yy * math.pi * 8.0)
    fine = rng.normal(0.0, 0.03, (S, S)).astype(np.float32)
    grad = 0.86 + 0.18 * wave + fine
    pine[..., 0] = np.clip(0.10 * grad, 0, 1)
    pine[..., 1] = np.clip(0.52 * grad, 0, 1)
    pine[..., 2] = np.clip(0.28 * grad, 0, 1)
    frost = rng.random((S, S)) > 0.985
    pine[frost, :3] = (0.88, 0.96, 0.98)
    pine[..., 3] = 1.0
    save_png("tree_pine_albedo", pine)

    # 2. Gift Wrap Polka Dots (Cherry Red + Gold Dots)
    gw1 = np.zeros((S, S, 4), dtype=np.float32)
    gw1[..., :3] = (0.88, 0.16, 0.22)
    du = ((xx * 6.0) % 1.0) - 0.5
    dv = ((yy * 6.0) % 1.0) - 0.5
    dots = np.sqrt(du * du + dv * dv) < 0.18
    gw1[dots, :3] = (1.0, 0.84, 0.24)
    gw1[..., 3] = 1.0
    save_png("gift_dots_albedo", gw1)

    # 3. Gift Wrap Candy Stripes (Mint + Snow White + Gold)
    gw2 = np.zeros((S, S, 4), dtype=np.float32)
    gw2[..., :3] = (0.14, 0.66, 0.46)
    st = ((xx * 5.0 + yy * 5.0) % 1.0)
    gw2[st < 0.32, :3] = (0.98, 0.97, 0.96)
    gw2[(st > 0.36) & (st < 0.44), :3] = (1.0, 0.82, 0.22)
    gw2[..., 3] = 1.0
    save_png("gift_stripes_albedo", gw2)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_tex_mat(name, png_name, roughness=0.52):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, f"{png_name}.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_mat(name, srgb, roughness=0.35, metallic=0.0, emission=0.0):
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


def sphere(name, r, loc, mat, segs=10, rings=7, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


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


def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0), uv_size=1.4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    cube_uv(obj, uv_size)
    obj.data.materials.append(mat)
    return obj


def create_lobed_bough_tier(name, base_z, height, radius, lobes, mat, twist=0.0):
    """Creates a lush, scalloped, drooping cartoon pine tier (NOT a flat cone!)."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    segs = lobes * 4
    rings = [
        (0.00, 1.00, 0.14),   # outer skirt edge with scallop wave
        (0.38, 0.72, 0.08),
        (0.75, 0.36, 0.03),
    ]

    ring_verts = []
    for z_f, r_f, wave_amp in rings:
        rv = []
        for i in range(segs):
            ang = (i / segs) * math.pi * 2 + twist
            # Scalloped bough lobes
            lobe_wave = math.cos(ang * lobes)
            r = radius * r_f * (1.0 + wave_amp * lobe_wave)
            # Outer tips droop slightly for cozy heavy-snow look
            droop = -0.14 * (1.0 - z_f) * (0.5 + 0.5 * lobe_wave)
            z = base_z + z_f * height + droop
            rv.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, z)))
        ring_verts.append(rv)

    apex = bm.verts.new((0, 0, base_z + height))
    bottom_center = bm.verts.new((0, 0, base_z + 0.12))

    # Bottom cap
    r0 = ring_verts[0]
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((bottom_center, r0[ni], r0[i]))

    # Side rings
    for k in range(len(ring_verts) - 1):
        a = ring_verts[k]
        b = ring_verts[k + 1]
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((a[i], a[ni], b[ni], b[i]))

    # Top cap to apex
    top_r = ring_verts[-1]
    for i in range(segs):
        ni = (i + 1) % segs
        bm.faces.new((top_r[i], top_r[ni], apex))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)
    cube_uv(obj, size=2.4)
    obj.data.materials.append(mat)
    return obj


def build_grand_tree():
    clear_scene()

    m_pine = make_tex_mat("pine_foliage", "tree_pine_albedo", roughness=0.62)
    m_candy_cane = make_tex_mat("candy_cane", "candy_cane_albedo", roughness=0.25)
    m_gift1 = make_tex_mat("gift_dots", "gift_dots_albedo", roughness=0.35)
    m_gift2 = make_tex_mat("gift_stripes", "gift_stripes_albedo", roughness=0.35)
    m_gift3 = make_mat("gift_blue", (0.20, 0.56, 0.94), roughness=0.35)

    m_trunk = make_mat("tree_trunk", (0.34, 0.17, 0.08), roughness=0.82)
    m_snow = make_mat("snow_icing", (0.98, 0.97, 0.99), roughness=0.40)
    m_gold = make_mat("gold_orn", (1.0, 0.80, 0.22), roughness=0.22, metallic=0.78)
    m_red = make_mat("red_orn", (0.92, 0.15, 0.20), roughness=0.20, metallic=0.25)
    m_mint = make_mat("mint_orn", (0.16, 0.78, 0.52), roughness=0.20, metallic=0.25)
    m_blue = make_mat("blue_orn", (0.24, 0.68, 0.98), roughness=0.20, metallic=0.25)

    m_bulb_gold = make_mat("bulb_gold", (1.0, 0.86, 0.30), emission=3.4)
    m_bulb_red = make_mat("bulb_red", (1.0, 0.26, 0.26), emission=3.4)
    m_bulb_mint = make_mat("bulb_mint", (0.32, 1.0, 0.58), emission=3.4)

    # 1. Snowy base mound + flared wooden trunk + root collars
    sphere("snow_skirt", 2.35, (0, 0, 0.08), m_snow, segs=20, rings=8, scale=(1.0, 1.0, 0.20))
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.78, radius2=0.46, depth=1.65, location=(0, 0, 0.82))
    trunk = bpy.context.active_object
    trunk.name = "tree_trunk"
    bpy.ops.object.shade_smooth()
    trunk.data.materials.append(m_trunk)

    # 5 Lush Lobed Bough Tiers (from bottom up to z=7.0)
    tiers = [
        (1.05, 2.05, 2.75, 9, 0.0),
        (2.30, 1.85, 2.25, 8, 0.35),
        (3.45, 1.65, 1.75, 7, 0.18),
        (4.50, 1.45, 1.25, 6, 0.45),
        (5.45, 1.35, 0.78, 5, 0.12),
    ]

    def tier_surface(bz, h, rad, lobes, twist, z_f, ang):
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
        sp = cd.splines.new("NURBS")
        sp.order_u = 3
        cd.resolution_u = 10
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

    # 2. Pile of Chunky Cartoon Gift Boxes with Bows around the base!
    gifts = [
        ((-1.65, -0.85, 0.08), (0.88, 0.88, 0.78), 0.35, m_gift1, m_gold),
        ((1.55, -0.95, 0.08), (0.94, 0.84, 0.82), -0.40, m_gift2, m_red),
        ((-0.65, -1.75, 0.08), (0.74, 0.74, 0.64), 0.15, m_gift3, m_gold),
        ((0.75, -1.65, 0.08), (0.78, 0.72, 0.68), -0.25, m_gift1, m_mint),
        ((-1.75, 1.05, 0.08), (0.84, 0.84, 0.72), 0.65, m_gift2, m_gold),
        ((1.65, 1.10, 0.08), (0.82, 0.82, 0.76), -0.55, m_gift3, m_red),
        ((0.05, 1.85, 0.08), (0.86, 0.78, 0.70), 0.20, m_gift1, m_gold),
        ((-1.65, -0.85, 0.86), (0.50, 0.50, 0.44), 0.75, m_gift3, m_red),
        ((1.55, -0.95, 0.90), (0.48, 0.48, 0.42), 0.10, m_gift1, m_gold),
    ]
    for idx, (pos, sz, rz, g_mat, r_mat) in enumerate(gifts):
        gx, gy, gz = pos
        w, d, h = sz
        box(f"gift_{idx}", sz, (gx, gy, gz + h * 0.5), g_mat, bevel=0.04, rot=(0, 0, rz), uv_size=max(w, h))
        # Ribbon cross + bow
        box(f"g_rib1_{idx}", (w + 0.05, d * 0.18, h + 0.04), (gx, gy, gz + h * 0.5), r_mat, bevel=0.015, rot=(0, 0, rz))
        box(f"g_rib2_{idx}", (w * 0.18, d + 0.05, h + 0.04), (gx, gy, gz + h * 0.5), r_mat, bevel=0.015, rot=(0, 0, rz))
        sphere(f"g_bowL_{idx}", 0.13, (gx - math.cos(rz) * 0.10, gy - math.sin(rz) * 0.10, gz + h + 0.08), r_mat, segs=8, rings=6, scale=(1.3, 0.7, 0.7))
        sphere(f"g_bowR_{idx}", 0.13, (gx + math.cos(rz) * 0.10, gy + math.sin(rz) * 0.10, gz + h + 0.08), r_mat, segs=8, rings=6, scale=(1.3, 0.7, 0.7))

    # 3. Candy-cane bollards framing the front of the tree
    for side in (-1, 1):
        cyl(f"tree_post_{side}", 0.09, 0.85, (side * 2.15, -1.65, 0.42), m_candy_cane, verts=10)
        sphere(f"tree_post_top_{side}", 0.13, (side * 2.15, -1.65, 0.88), m_snow, segs=8, rings=6)

    glb_path = os.path.join(OUT_DIR, "grand_tree.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED: {glb_path} ({os.path.getsize(glb_path)} bytes)")

    # Render preview
    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.samples = 20
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.render.resolution_x = 768
    bpy.context.scene.render.resolution_y = 768

    bpy.ops.object.camera_add(location=(0, -9.8, 4.4))
    cam = bpy.context.active_object
    cam.rotation_euler = (Vector((0, 0, 3.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type="SUN", location=(6, -8, 12))
    bpy.context.active_object.data.energy = 3.5

    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.07, 0.12, 0.25, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    prev_path = os.path.join(OUT_DIR, "grand_tree_preview.png")
    bpy.context.scene.render.filepath = prev_path
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW: {prev_path}")


if __name__ == "__main__":
    generate_tree_textures()
    build_grand_tree()
