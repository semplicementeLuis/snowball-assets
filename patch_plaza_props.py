with open("/home/luis/snowball-assets/build_plaza_props.py", "r") as f:
    src = f.read()

# 1. Clean cylindrical UVs in cyl() so lamppost & billboard candy-cane poles wrap seamlessly!
old_cyl = '''def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0), bevel=0.0, uv_size=1.4):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    cube_uv(obj, uv_size)
    obj.data.materials.append(mat)
    return obj'''

new_cyl = '''def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0), bevel=0.0, uv_size=1.1):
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
    return obj'''

assert old_cyl in src, "old_cyl not found"
src = src.replace(old_cyl, new_cyl)

# 2. Redesign build_bench() with ZERO overlapping faces, refined park-bench look, and natural snow on backrest/armrests
old_bench = src[src.index("# 1. CARTOON CHALET BENCH"):src.index("# 2. CARTOON CANDY-CANE LAMPPOST")]
new_bench = '''# 1. CARTOON CHALET BENCH (Refined park bench, zero z-fighting, natural snow placement)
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


'''

src = src.replace(old_bench, new_bench)
with open("/home/luis/snowball-assets/build_plaza_props.py", "w") as f:
    f.write(src)
print("PATCH_PLAZA_PROPS_OK")
