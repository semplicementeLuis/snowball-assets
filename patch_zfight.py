with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "r") as f:
    src = f.read()

helper_arch = '''def create_arch_extrusion(name, width, rect_h, depth, loc, rot_z, mat, arched=True, uv_size=1.5):
    """Single clean extruded mesh (rectangle + optional semicircle arch) with ZERO coplanar overlaps."""
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    hw = width * 0.5
    hh = rect_h * 0.5
    hd = depth * 0.5

    # 2D profile in XZ plane (extruded along Y from -hd to +hd)
    pts = [(-hw, -hh), (hw, -hh), (hw, hh)]
    if arched:
        segs = 10
        for i in range(1, segs):
            ang = (i / segs) * math.pi
            pts.append((math.cos(ang) * hw, hh + math.sin(ang) * hw))
    pts.append((-hw, hh))

    front_v = [bm.verts.new((px, -hd, pz)) for (px, pz) in pts]
    back_v = [bm.verts.new((px, hd, pz)) for (px, pz) in pts]

    bm.faces.new(front_v)
    bm.faces.new(list(reversed(back_v)))
    n = len(pts)
    for i in range(n):
        ni = (i + 1) % n
        bm.faces.new((front_v[i], back_v[i], back_v[ni], front_v[ni]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.location = loc
    obj.rotation_euler = (0, 0, rot_z)
    apply_cube_uv(obj, cube_size=uv_size)
    obj.data.materials.append(mat)
    return obj


def add_arched_cookie_door(name, loc, rot_z, m_door, p):
    """Chunky storybook arched gingerbread door with ZERO z-fighting overlaps."""
    dx, dy, dz = loc
    fx = math.sin(rot_z)
    fy = -math.cos(rot_z)
    rx = math.cos(rot_z)
    ry = math.sin(rot_z)

    # Push entire door cleanly past flared wall surface
    bx, by = dx + fx * 0.09, dy + fy * 0.09

    # Single extruded arch frame (depth 0.14)
    create_arch_extrusion(f"{name}_frame", 1.06, 1.04, 0.14, (bx, by, dz - 0.16), rot_z, p["icing"], arched=True)
    # Single extruded arch door leaf, strictly proud of frame (+0.045)
    create_arch_extrusion(f"{name}_leaf", 0.78, 0.96, 0.10, (bx + fx * 0.045, by + fy * 0.045, dz - 0.18), rot_z, m_door, arched=True)

    # Oversized golden candy doorknob
    sphere(f"{name}_knob", 0.075, (bx + fx * 0.14 + rx * 0.22, by + fy * 0.14 + ry * 0.22, dz - 0.08), p["gold"], segs=8, rings=6)

    # Plump festive holly wreath with 3 red berries (proud of door leaf)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.21,
        minor_radius=0.065,
        location=(bx + fx * 0.15, by + fy * 0.15, dz + 0.26),
        rotation=(math.pi / 2, 0, rot_z),
    )
    w = bpy.context.active_object
    w.name = f"{name}_wreath"
    w.data.materials.append(p["holly"])
    for b_off in (-0.06, 0.0, 0.06):
        sphere(f"{name}_ber_{b_off}", 0.05, (bx + fx * 0.21 + rx * b_off, by + fy * 0.21 + ry * b_off, dz + 0.07), p["gum_red"], segs=7, rings=5)


def add_cartoon_window(name, loc, w, h, rot_z, p, arched=True, shutters=False, m_shut=None):
    """Storybook cartoon window with strict depth layering (ZERO z-fighting)."""
    wx, wy, wz = loc
    fx = math.sin(rot_z)
    fy = -math.cos(rot_z)
    rx = math.cos(rot_z)
    ry = math.sin(rot_z)

    # Push entire window cleanly past flared/bulged wall surface
    bx, by = wx + fx * 0.10, wy + fy * 0.10

    # Layer 1: Single extruded icing frame (front at +0.06)
    create_arch_extrusion(f"{name}_fr", w + 0.20, h + 0.14, 0.12, (bx, by, wz), rot_z, p["icing"], arched=arched)
    # Layer 2: Single extruded glowing glass (front at +0.095, strictly proud of frame)
    create_arch_extrusion(f"{name}_gl", w, h, 0.07, (bx + fx * 0.06, by + fy * 0.06, wz), rot_z, p["window"], arched=arched, uv_size=max(w, h))
    # Layer 3: Vertical mullion (front at +0.118)
    mull_h = h + (w * 0.48 if arched else 0.0)
    mull_z = wz + (w * 0.24 if arched else 0.0)
    box(f"{name}_mv", (0.06, 0.036, mull_h), (bx + fx * 0.10, by + fy * 0.10, mull_z), p["icing"], bevel=0.01, rot=(0, 0, rot_z))
    # Layer 4: Horizontal mullion (front at +0.132, strictly proud of vertical mullion)
    box(f"{name}_mh", (w, 0.032, 0.06), (bx + fx * 0.116, by + fy * 0.116, wz), p["icing"], bevel=0.01, rot=(0, 0, rot_z))

    # Pillowy snow sill below window
    box(
        f"{name}_sill",
        (w + 0.30, 0.24, 0.12),
        (bx + fx * 0.09, by + fy * 0.09, wz - h * 0.5 - 0.09),
        p["icing"],
        bevel=0.04,
        rot=(0, 0, rot_z),
    )
    if shutters and m_shut:
        off = w * 0.5 + 0.25
        box(f"{name}_shL", (0.24, 0.08, h + 0.06), (bx + fx * 0.02 - rx * off, by + fy * 0.02 - ry * off, wz), m_shut, bevel=0.025, rot=(0, 0, rot_z))
        box(f"{name}_shR", (0.24, 0.08, h + 0.06), (bx + fx * 0.02 + rx * off, by + fy * 0.02 + ry * off, wz), m_shut, bevel=0.025, rot=(0, 0, rot_z))'''

start_marker = "def add_arched_cookie_door("
end_marker = "\ndef add_fairy_lights("
s_idx = src.index(start_marker)
e_idx = src.index(end_marker)
src = src[:s_idx] + helper_arch + src[e_idx:]

# Also separate coplanar junctions in L-shape & tiny cottage round door/attic
src = src.replace(
    'box("base_wing", (2.3, 2.4, 0.28), (-0.75, -1.25, 0.14), p["gb"], bevel=0.08)',
    'box("base_wing", (2.3, 2.4, 0.26), (-0.75, -1.25, 0.13), p["gb"], bevel=0.08)'
)
src = src.replace(
    'flared_cookie_body("main_body_B", 1.85, 2.0, 2.02, (-0.75, -1.25, 0.28), p["choco"], flare=1.07)',
    'flared_cookie_body("main_body_B", 1.85, 2.0, 1.98, (-0.75, -1.25, 0.28), p["choco"], flare=1.07)'
)
src = src.replace(
    'cyl("door_fr", 0.64, 0.18, (0, -1.20, 0.96), p["icing"], verts=20, rot=(math.pi / 2, 0, 0), bevel=0.04)\n    cyl("door_lf", 0.50, 0.20, (0, -1.20, 0.96), p["door_red"], verts=20, rot=(math.pi / 2, 0, 0))',
    'cyl("door_fr", 0.64, 0.16, (0, -1.28, 0.96), p["icing"], verts=20, rot=(math.pi / 2, 0, 0), bevel=0.04)\n    cyl("door_lf", 0.50, 0.12, (0, -1.34, 0.96), p["door_red"], verts=20, rot=(math.pi / 2, 0, 0))'
)
src = src.replace(
    'cyl("attic_fr", 0.34, 0.14, (0, -1.22, 2.62), p["icing"], verts=16, rot=(math.pi / 2, 0, 0), bevel=0.03)\n    cyl("attic_gl", 0.25, 0.16, (0, -1.22, 2.62), p["window"], verts=16, rot=(math.pi / 2, 0, 0))',
    'cyl("attic_fr", 0.34, 0.14, (0, -1.24, 2.62), p["icing"], verts=16, rot=(math.pi / 2, 0, 0), bevel=0.03)\n    cyl("attic_gl", 0.25, 0.10, (0, -1.29, 2.62), p["window"], verts=16, rot=(math.pi / 2, 0, 0))'
)
src = src.replace(
    'cyl("clock_rim", 0.48, 0.12, (1.72, -1.12, 4.35), p["icing"], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.03)\n    cyl("clock_face", 0.36, 0.14, (1.72, -1.12, 4.35), p["window"], verts=18, rot=(math.pi / 2, 0, 0))',
    'cyl("clock_rim", 0.48, 0.12, (1.72, -1.12, 4.35), p["icing"], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.03)\n    cyl("clock_face", 0.36, 0.08, (1.72, -1.18, 4.35), p["window"], verts=18, rot=(math.pi / 2, 0, 0))'
)
src = src.replace(
    'box("sky_fr", (0.76, 0.90, 0.18), (1.44, 0.1, 2.14), p["icing"], bevel=0.04, rot=(0, 0.34, 0))\n    box("sky_gl", (0.60, 0.72, 0.20), (1.44, 0.1, 2.15), p["window"], bevel=0.0, rot=(0, 0.34, 0))',
    'box("sky_fr", (0.76, 0.90, 0.14), (1.44, 0.1, 2.14), p["icing"], bevel=0.03, rot=(0, 0.34, 0))\n    box("sky_gl", (0.60, 0.72, 0.10), (1.47, 0.1, 2.20), p["window"], bevel=0.0, rot=(0, 0.34, 0))'
)

with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "w") as f:
    f.write(src)
print("PATCHED_ZFIGHT_OK")
