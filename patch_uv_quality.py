with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "r") as f:
    src = f.read()

# 1. Replace build_curved_slab inside swooping_storybook_roof with clean parametric surface UVs (ZERO cube-projection distortion!)
old_slab = '''        obj.location = (cx, cy, 0)
        obj.rotation_euler = (0, 0, rot_z)
        add_bevel(obj, width=0.04, segments=2)
        apply_cube_uv(obj, cube_size=uv_size)
        obj.data.materials.append(mat)
        return obj'''

new_slab = '''        # Clean parametric UVs along roof slope (U along ridge Y, V from eave to peak)
        uv_layer = bm.loops.layers.uv.verify()
        slope_half = math.hypot(hhw, rise)
        for face in bm.faces:
            for loop in face.loops:
                co = loop.vert.co
                u = (co.y + hhd) / uv_size
                v = (1.0 - abs(co.x) / max(0.01, hhw)) * (slope_half / uv_size)
                loop[uv_layer].uv = (u, v)
        bm.to_mesh(mesh)
        bm.free()

        obj.location = (cx, cy, 0)
        obj.rotation_euler = (0, 0, rot_z)
        obj.data.materials.append(mat)
        return obj'''

# Note: old code called bm.to_mesh(mesh); bm.free() right before obj.location
old_slab_full = '''        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()

        obj.location = (cx, cy, 0)
        obj.rotation_euler = (0, 0, rot_z)
        add_bevel(obj, width=0.04, segments=2)
        apply_cube_uv(obj, cube_size=uv_size)
        obj.data.materials.append(mat)
        return obj'''

new_slab_full = '''        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        uv_layer = bm.loops.layers.uv.verify()
        slope_half = math.hypot(hhw, rise)
        for face in bm.faces:
            for loop in face.loops:
                co = loop.vert.co
                u = (co.y + hhd) / uv_size
                v = (1.0 - abs(co.x) / max(0.01, hhw)) * (slope_half / uv_size)
                loop[uv_layer].uv = (u, v)
        bm.to_mesh(mesh)
        bm.free()

        obj.location = (cx, cy, 0)
        obj.rotation_euler = (0, 0, rot_z)
        obj.data.materials.append(mat)
        return obj'''

assert old_slab_full in src, "old_slab_full not found"
src = src.replace(old_slab_full, new_slab_full)

# 2. Replace cyl() to use clean cylindrical UVs (NO broken cube_project seams on candy cane cylinders!)
old_cyl = '''def cyl(name, radius, depth, loc, mat, verts=14, rot=(0, 0, 0), bevel=0.0, uv_size=1.4):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    apply_cube_uv(obj, cube_size=uv_size)
    obj.data.materials.append(mat)
    return obj'''

new_cyl = '''def cyl(name, radius, depth, loc, mat, verts=14, rot=(0, 0, 0), bevel=0.0, uv_size=1.4):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot
    )
    obj = bpy.context.active_object
    obj.name = name
    bpy.ops.object.shade_smooth()
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    # Clean cylindrical UV mapping (u around circumference, v along height)
    me = obj.data
    bm = bmesh.new()
    bm.from_mesh(me)
    uv_layer = bm.loops.layers.uv.verify()
    circum = max(0.2, 2.0 * math.pi * radius)
    for face in bm.faces:
        if abs(face.normal.z) > 0.7:
            for loop in face.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co.x / (radius * 2.0) + 0.5, co.y / (radius * 2.0) + 0.5)
        else:
            for loop in face.loops:
                co = loop.vert.co
                ang = math.atan2(co.y, co.x)
                u = (ang / (2.0 * math.pi) + 0.5) * max(1.0, round(circum / uv_size))
                v = (co.z + depth * 0.5) / uv_size
                loop[uv_layer].uv = (u, v)
    bm.to_mesh(me)
    bm.free()
    obj.data.materials.append(mat)
    return obj'''

assert old_cyl in src, "old_cyl not found"
src = src.replace(old_cyl, new_cyl)

# 3. Replace add_hooked_candy_cane with ONE smooth continuous swept tube mesh + continuous cylindrical UVs!
old_cc = '''def add_hooked_candy_cane(name, loc, height, rot_z, p, scale=1.0):
    """Chunky curved J-hooked cartoon candy cane!"""
    r = 0.085 * scale
    h = height * scale
    hook_r = 0.22 * scale
    cx, cy, cz = loc
    # Straight shaft
    cyl(f"{name}_shaft", r, h, (cx, cy, cz + h * 0.5), p["candy_cane"], verts=12, uv_size=0.9)
    # Curved J-hook top built from smooth spheres/segments
    cos_z = math.cos(rot_z)
    sin_z = math.sin(rot_z)
    for k in range(7):
        ang = (k / 6.0) * math.pi
        lx = hook_r * (1.0 - math.cos(ang))
        lz = hook_r * math.sin(ang)
        wx = cx + lx * cos_z
        wy = cy + lx * sin_z
        sphere(f"{name}_hk_{k}", r * 1.04, (wx, wy, cz + h + lz), p["candy_cane"], segs=8, rings=6)'''

new_cc = '''def add_hooked_candy_cane(name, loc, height, rot_z, p, scale=1.0):
    """Single smooth continuous swept-tube J-hooked candy cane with seamless spiral UVs."""
    r = 0.085 * scale
    h = height * scale
    hook_r = 0.22 * scale
    cx, cy, cz = loc

    # Path points in local XZ plane
    path = []
    for k in range(5):
        path.append((0.0, (k / 4.0) * h))
    for k in range(1, 10):
        ang = (k / 9.0) * math.pi
        path.append((hook_r * (1.0 - math.cos(ang)), h + hook_r * math.sin(ang)))
    path.append((2.0 * hook_r, h - 0.14 * scale))

    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()
    segs = 12
    rings = []
    arc_lens = [0.0]
    for i in range(1, len(path)):
        arc_lens.append(arc_lens[-1] + math.hypot(path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]))

    for idx, (px, pz) in enumerate(path):
        if idx == 0:
            tx, tz = path[1][0] - px, path[1][1] - pz
        elif idx == len(path) - 1:
            tx, tz = px - path[idx - 1][0], pz - path[idx - 1][1]
        else:
            tx, tz = path[idx + 1][0] - path[idx - 1][0], path[idx + 1][1] - path[idx - 1][1]
        tl = math.hypot(tx, tz) + 1e-6
        tx, tz = tx / tl, tz / tl
        nx, nz = -tz, tx  # normal in XZ plane
        rv = []
        for s_i in range(segs):
            a = (s_i / segs) * math.pi * 2.0
            ca, sa = math.cos(a), math.sin(a)
            vx = px + nx * ca * r
            vy = sa * r
            vz = pz + nz * ca * r
            rv.append(bm.verts.new((vx, vy, vz)))
        rings.append(rv)

    uv_layer = bm.loops.layers.uv.verify()
    for i in range(len(rings) - 1):
        v0 = arc_lens[i] / (0.85 * scale)
        v1 = arc_lens[i + 1] / (0.85 * scale)
        for s_i in range(segs):
            ns = (s_i + 1) % segs
            f = bm.faces.new((rings[i][s_i], rings[i][ns], rings[i + 1][ns], rings[i + 1][s_i]))
            u0 = s_i / segs
            u1 = (s_i + 1) / segs
            f.loops[0][uv_layer].uv = (u0, v0)
            f.loops[1][uv_layer].uv = (u1, v0)
            f.loops[2][uv_layer].uv = (u1, v1)
            f.loops[3][uv_layer].uv = (u0, v1)

    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.location = (cx, cy, cz)
    obj.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.shade_smooth()
    obj.select_set(False)
    obj.data.materials.append(p["candy_cane"])
    return obj'''

assert old_cc in src, "old_cc not found"
src = src.replace(old_cc, new_cc)

# 4. Fix L-shaped brown cottage base & wall intersection (ZERO overlapping faces!)
src = src.replace(
    '    box("base_main", (3.8, 2.5, 0.28), (0.0, 0.55, 0.14), p["gb"], bevel=0.08)\n'
    '    box("base_wing", (2.3, 2.4, 0.26), (-0.75, -1.25, 0.13), p["gb"], bevel=0.08)\n'
    '    box("patio_slab", (1.75, 1.75, 0.16), (0.95, -1.05, 0.08), p["icing"], bevel=0.05)',
    '    box("base_main", (3.8, 2.5, 0.28), (0.0, 0.55, 0.14), p["gb"], bevel=0.06)\n'
    '    box("base_wing", (2.3, 1.80, 0.28), (-0.75, -1.60, 0.14), p["gb"], bevel=0.06)\n'
    '    box("patio_slab", (1.50, 1.60, 0.16), (1.15, -1.50, 0.08), p["icing"], bevel=0.04)'
)
src = src.replace(
    '    flared_cookie_body("main_body_B", 1.85, 2.0, 1.98, (-0.75, -1.25, 0.28), p["choco"], flare=1.07)',
    '    flared_cookie_body("main_body_B", 1.85, 1.72, 1.98, (-0.75, -1.38, 0.28), p["choco"], flare=1.05)'
)

with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "w") as f:
    f.write(src)
print("PATCH_UV_QUALITY_OK")
