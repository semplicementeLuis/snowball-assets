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


def make_mat(name, srgb, roughness=0.40, metallic=0.0, emission=0.0):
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


def add_bevel(obj, w=0.03, segs=2):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = w
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(30)


def box(name, size, loc, mat, bevel=0.025, rot=(0, 0, 0), uv_size=1.8):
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


def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0), bevel=0.0, uv_size=1.1):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        if abs(face.normal.z) > 0.7:
            for loop in face.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co.x / (r * 2.0) + 0.5, co.y / (r * 2.0) + 0.5)
        else:
            for loop in face.loops:
                co = loop.vert.co
                ang = math.atan2(co.y, co.x)
                u = ang / (2.0 * math.pi) + 0.5
                v = (co.z + d * 0.5) / uv_size
                loop[uv_layer].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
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


# 1. CARTOON CHALET BENCH (Refined park bench, zero z-fighting, natural snow placement)
def build_bench():
    clear_scene()
    m_iron = make_mat("bench_iron", (0.16, 0.12, 0.14), 0.42, metallic=0.65)
    m_wood = make_mat("bench_wood", (0.48, 0.26, 0.12), 0.62)
    m_wood_hi = make_mat("bench_wood_hi", (0.62, 0.36, 0.16), 0.58)
    m_icing = make_mat("icing", (0.99, 0.98, 1.0), 0.40)
    m_gold = make_mat("gold", (1.0, 0.80, 0.22), 0.22, metallic=0.78)
    m_red = make_mat("red", (0.88, 0.16, 0.20), 0.28)
    m_holly = make_mat("holly", (0.12, 0.52, 0.20), 0.45)

    # Sturdy decorative cast-iron side frames at x = ±0.78 (planks span -0.70..+0.70 or sit cleanly proud!)
    for sx in (-0.82, 0.82):
        # Front & back legs + curved bottom runner
        box(f"b_legF_{sx}", (0.10, 0.10, 0.56), (sx, -0.22, 0.28), m_iron, bevel=0.02)
        box(f"b_legB_{sx}", (0.10, 0.10, 1.04), (sx, 0.24, 0.52), m_iron, bevel=0.02)
        box(f"b_bar_{sx}", (0.09, 0.52, 0.08), (sx, 0.01, 0.36), m_iron, bevel=0.015)
        # Rounded armrest on top of side frame
        box(f"b_arm_{sx}", (0.12, 0.56, 0.08), (sx, 0.01, 0.64), m_wood, bevel=0.025)
        # Soft snow puff resting cleanly ON top of each armrest
        sphere(f"b_armsn_{sx}", 0.075, (sx, -0.02, 0.70), m_icing, segs=8, rings=6, scale=(0.85, 2.4, 0.55))
        sphere(f"b_fin_{sx}", 0.075, (sx, 0.24, 1.08), m_gold, segs=8, rings=6)

    # 3 Warm curved seat slats spanning strictly BETWEEN side frames (-0.76..+0.76 -> zero overlap!)
    for i, sy in enumerate((-0.18, 0.00, 0.18)):
        box(f"b_seat_{i}", (1.54, 0.15, 0.065), (0, sy, 0.45), m_wood_hi if i % 2 == 0 else m_wood, bevel=0.02)

    # 2 Backrest slats mounted strictly IN FRONT of back posts (y = 0.16, posts at y = 0.24 -> zero overlap!)
    box("b_back_top", (1.62, 0.065, 0.20), (0, 0.16, 0.90), m_wood_hi, bevel=0.02)
    box("b_back_bot", (1.62, 0.065, 0.16), (0, 0.16, 0.68), m_wood, bevel=0.02)

    # Natural puffy snow drift resting cleanly ON top of the backrest (z = 1.04)
    for i in range(6):
        px = -0.68 + (i / 5.0) * 1.36
        sphere(f"b_sn_{i}", 0.11 + (i % 2) * 0.02, (px, 0.16, 1.03), m_icing, segs=8, rings=6, scale=(1.4, 0.85, 0.65))

    # Small festive holly bow centered on top backrest slat
    sphere("b_hollyL", 0.06, (-0.07, 0.11, 0.90), m_holly, segs=7, rings=5, scale=(1.3, 0.6, 0.8))
    sphere("b_hollyR", 0.06, (0.07, 0.11, 0.90), m_holly, segs=7, rings=5, scale=(1.3, 0.6, 0.8))
    sphere("b_berry", 0.045, (0, 0.10, 0.90), m_red, segs=7, rings=5)

    export_glb("bench")


# 2. CARTOON CANDY-CANE LAMPPOST
def build_lamppost():
    clear_scene()
    m_iron = make_mat("iron", (0.18, 0.14, 0.16), 0.45, metallic=0.6)
    m_cc = make_tex_mat("cc", "candy_cane_albedo", 0.25)
    m_icing = make_mat("icing", (0.99, 0.97, 0.95), 0.36)
    m_gold = make_mat("gold", (1.0, 0.80, 0.22), 0.22, metallic=0.78)
    m_holly = make_mat("holly", (0.12, 0.52, 0.20), 0.45)
    m_red = make_mat("red", (0.90, 0.16, 0.20), 0.28)
    m_glow = make_mat("lamp_glow", (1.0, 0.86, 0.42), 0.15, emission=3.4)

    # Flared snow-dusted plinth + candy-cane pole
    cyl("lp_base", 0.30, 0.22, (0, 0, 0.11), m_iron, verts=12, bevel=0.02)
    sphere("lp_snowbase", 0.32, (0, 0, 0.20), m_icing, segs=10, rings=6, scale=(1, 1, 0.35))
    cyl("lp_pole", 0.10, 2.55, (0, 0, 1.45), m_cc, verts=12)
    cyl("lp_collar", 0.16, 0.12, (0, 0, 2.70), m_gold, verts=12)

    # Holly wreath around pole collar
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.05, location=(0, 0, 2.52))
    bpy.context.active_object.data.materials.append(m_holly)
    sphere("lp_bow", 0.06, (0, -0.20, 2.48), m_red, segs=7, rings=5)

    # Hexagonal glowing lantern + snowy cap
    cyl("lp_glass", 0.24, 0.44, (0, 0, 3.00), m_glow, verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.36, radius2=0.04, depth=0.28, location=(0, 0, 3.34))
    cap = bpy.context.active_object
    cap.name = "lp_cap"
    cap.data.materials.append(m_iron)
    sphere("lp_cap_snow", 0.26, (0, 0, 3.40), m_icing, segs=8, rings=6, scale=(1, 1, 0.5))
    sphere("lp_finial", 0.07, (0, 0, 3.55), m_gold, segs=8, rings=6)

    export_glb("lamppost")


# 3. CARTOON LOBED MINI PINE TREE
def build_mini_pine():
    clear_scene()
    m_pine = make_tex_mat("pine", "tree_pine_albedo", 0.62)
    m_trunk = make_mat("trunk", (0.34, 0.17, 0.08), 0.80)
    m_snow = make_mat("snow", (0.99, 0.98, 1.0), 0.40)

    cyl("mp_trunk", 0.24, 0.72, (0, 0, 0.36), m_trunk, verts=10)

    tiers = [
        (0.55, 1.15, 1.05, 7, 0.0),
        (1.25, 1.05, 0.80, 6, 0.4),
        (1.90, 0.95, 0.54, 5, 0.2),
    ]
    for idx, (bz, h, rad, lobes, twist) in enumerate(tiers):
        mesh = bpy.data.meshes.new(f"mp_tier_{idx}")
        obj = bpy.data.objects.new(f"mp_tier_{idx}", mesh)
        bpy.context.collection.objects.link(obj)
        bm = bmesh.new()
        segs = lobes * 4
        r0, r1 = [], []
        for i in range(segs):
            ang = (i / segs) * math.pi * 2 + twist
            w = math.cos(ang * lobes)
            rad0 = rad * (1.0 + 0.14 * w)
            rad1 = rad * 0.45 * (1.0 + 0.06 * w)
            r0.append(bm.verts.new((math.cos(ang) * rad0, math.sin(ang) * rad0, bz - 0.08 * (0.5 + 0.5 * w))))
            r1.append(bm.verts.new((math.cos(ang) * rad1, math.sin(ang) * rad1, bz + h * 0.65)))
        apex = bm.verts.new((0, 0, bz + h))
        bc = bm.verts.new((0, 0, bz + 0.08))
        for i in range(segs):
            ni = (i + 1) % segs
            bm.faces.new((bc, r0[ni], r0[i]))
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
            bm.faces.new((r1[i], r1[ni], apex))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        bpy.ops.object.shade_smooth()
        obj.select_set(False)
        cube_uv(obj, 1.8)
        obj.data.materials.append(m_pine)

        for l in range(lobes):
            ang = (l / lobes) * math.pi * 2 + twist
            sphere(f"mp_sn_{idx}_{l}", 0.14 - idx * 0.02, (math.cos(ang) * rad * 0.92, math.sin(ang) * rad * 0.92, bz + 0.04), m_snow, segs=7, rings=5, scale=(1.2, 1.2, 0.5))

    sphere("mp_top_snow", 0.22, (0, 0, 2.75), m_snow, segs=8, rings=6, scale=(1, 1, 0.85))
    export_glb("mini_pine")


# 4. CARTOON VILLAGE BILLBOARD FRAME
def build_village_billboard():
    clear_scene()
    m_gb = make_tex_mat("gb", "gb_cookie_albedo", 0.68)
    m_choco = make_tex_mat("choco", "gb_choco_albedo", 0.45)
    m_roof = make_tex_mat("roof_red", "roof_red_albedo", 0.40)
    m_cc = make_tex_mat("cc", "candy_cane_albedo", 0.22)
    m_icing = make_mat("icing", (0.99, 0.97, 0.95), 0.34)
    m_gold = make_mat("gold", (1.0, 0.80, 0.22), 0.22, metallic=0.75)

    # Note: screen plane sits at z=1.62, y=-0.04 in Blender (+Z=0.04 in Three.js), size 2.04 x 1.26
    box("vb_base", (2.55, 0.65, 0.16), (0, 0, 0.08), m_choco, bevel=0.04)
    for sx in (-1.02, 1.02):
        cyl(f"vb_post_{sx}", 0.09, 2.40, (sx, 0, 1.28), m_cc, verts=12)
        sphere(f"vb_fin_{sx}", 0.13, (sx, 0, 2.54), m_gold, segs=8, rings=6)

    box("vb_back", (2.28, 0.12, 1.48), (0, 0.04, 1.62), m_gb, bevel=0.04)
    box("vb_trim_top", (2.36, 0.18, 0.12), (0, -0.02, 2.36), m_icing, bevel=0.03)
    box("vb_trim_bot", (2.36, 0.18, 0.12), (0, -0.02, 0.88), m_icing, bevel=0.03)

    # Cute mini pitched candy roof on top
    for side in (-1, 1):
        box(f"vb_roof_{side}", (1.35, 0.58, 0.10), (side * 0.62, 0, 2.68), m_roof, bevel=0.025, rot=(0, side * 0.36, 0), uv_size=1.4)
        box(f"vb_rsnow_{side}", (1.28, 0.52, 0.06), (side * 0.60, 0, 2.74), m_icing, bevel=0.02, rot=(0, side * 0.36, 0))
    box("vb_ridge", (0.16, 0.62, 0.14), (0, 0, 2.94), m_icing, bevel=0.04)

    export_glb("village_billboard")


if __name__ == "__main__":
    build_bench()
    build_lamppost()
    build_mini_pine()
    build_village_billboard()
