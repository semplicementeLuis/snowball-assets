with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "r") as f:
    src = f.read()

# 1. Fix Tower Chalet: move tower out & taller so roof NEVER covers clock, add steps, fix cc_L/w1L spacing
src = src.replace(
    '    box("main_base", (4.95, 3.65, 0.32), (0.32, 0, 0.16), p["choco"], bevel=0.09)\n'
    '    box("base_frost", (4.80, 3.50, 0.10), (0.32, 0, 0.34), p["icing"], bevel=0.04)',
    '    box("main_base", (5.45, 3.85, 0.32), (0.52, -0.08, 0.16), p["choco"], bevel=0.09)\n'
    '    box("base_frost", (5.30, 3.70, 0.10), (0.52, -0.08, 0.34), p["icing"], bevel=0.04)'
)

old_tower_block = '''    # Whimsical Flared Clock Tower + Curvy Spire + Whipped Cream Top
    flared_cookie_body("tower_body", 1.35, 1.35, 4.85, (1.72, -0.35, 0.34), p["gb"], flare=1.08)
    # Curved pagoda spire
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.22, radius2=0.08, depth=2.05, location=(1.72, -0.35, 6.18))
    sp = bpy.context.active_object
    sp.name = "tower_spire"
    apply_cube_uv(sp, 1.6)
    sp.data.materials.append(p["roof_mint"])
    add_whipped_rosette("tower_top", (1.72, -0.35, 7.22), p, 1.1)
    # Glowing golden clock face
    cyl("clock_rim", 0.48, 0.12, (1.72, -1.12, 4.35), p["icing"], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.03)
    cyl("clock_face", 0.36, 0.08, (1.72, -1.18, 4.35), p["window"], verts=18, rot=(math.pi / 2, 0, 0))'''

new_tower_block = '''    # Whimsical Flared Clock Tower (shifted right & taller so main roof NEVER overlaps clock!)
    flared_cookie_body("tower_body", 1.40, 1.40, 5.45, (2.15, -0.45, 0.34), p["gb"], flare=1.08)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.26, radius2=0.08, depth=2.10, location=(2.15, -0.45, 6.80))
    sp = bpy.context.active_object
    sp.name = "tower_spire"
    apply_cube_uv(sp, 1.6)
    sp.data.materials.append(p["roof_mint"])
    add_whipped_rosette("tower_top", (2.15, -0.45, 7.86), p, 1.1)
    # Glowing golden clock face high & clear above the roof eave
    cyl("clock_rim", 0.48, 0.12, (2.15, -1.24, 4.95), p["icing"], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.03)
    cyl("clock_face", 0.36, 0.08, (2.15, -1.30, 4.95), p["window"], verts=18, rot=(math.pi / 2, 0, 0))'''

assert old_tower_block in src, "old_tower_block not found"
src = src.replace(old_tower_block, new_tower_block)

# Replace tower door/steps/windows block cleanly
old_tower_door = '''    add_arched_cookie_door("door", (-0.2, -1.52, 1.06), 0.0, p["door_red"], p)
    add_hooked_candy_cane("cc_L", (-0.92, -1.78, 0.34), 1.45, math.pi, p, 1.05)
    add_hooked_candy_cane("cc_R", (0.52, -1.78, 0.34), 1.45, 0.0, p, 1.05)
    add_gumdrop_bush("gbush_L", (-1.65, -1.72, 0.34), p, 1.0)

    add_cartoon_window("w1L", (-1.18, -1.48, 1.34), 0.56, 0.58, 0.0, p, True, True, p["door_mint"])'''

new_tower_door = '''    add_arched_cookie_door("door", (-0.2, -1.52, 1.06), 0.0, p["door_red"], p)
    add_entrance_steps("tw", -0.2, -1.92, 0.34, 0.0, p)
    add_hooked_candy_cane("cc_L", (-0.82, -1.76, 0.34), 1.45, math.pi, p, 0.95)
    add_hooked_candy_cane("cc_R", (0.42, -1.76, 0.34), 1.45, 0.0, p, 0.95)
    add_gumdrop_bush("gbush_L", (-1.85, -1.74, 0.34), p, 1.0)

    add_cartoon_window("w1L", (-1.34, -1.48, 1.34), 0.48, 0.56, 0.0, p, True, False)'''

assert old_tower_door in src, "old_tower_door not found"
src = src.replace(old_tower_door, new_tower_door)

# 2. Fix Mansard House: separate windows & shutters cleanly from door frame, align veranda pillars
old_mansard_wins = '''    for px in (-1.58, -0.68, 0.68, 1.58):
        cyl(f"ver_p_{px}", 0.075, 1.92, (px, -1.92, 1.28), p["candy_cane"], verts=12)'''
new_mansard_wins = '''    for px in (-1.62, -0.62, 0.62, 1.62):
        cyl(f"ver_p_{px}", 0.075, 1.92, (px, -1.92, 1.28), p["candy_cane"], verts=12)'''
assert old_mansard_wins in src, "old_mansard_wins not found"
src = src.replace(old_mansard_wins, new_mansard_wins)

old_ms_w1 = '''    add_cartoon_window("w1L", (-1.05, -1.16, 1.34), 0.56, 0.62, 0.0, p, True, True, p["door_mint"])
    add_cartoon_window("w1R", (1.05, -1.16, 1.34), 0.56, 0.62, 0.0, p, True, True, p["door_mint"])'''
new_ms_w1 = '''    add_cartoon_window("w1L", (-1.22, -1.16, 1.34), 0.46, 0.60, 0.0, p, True, True, p["door_mint"])
    add_cartoon_window("w1R", (1.22, -1.16, 1.34), 0.46, 0.60, 0.0, p, True, True, p["door_mint"])'''
assert old_ms_w1 in src, "old_ms_w1 not found"
src = src.replace(old_ms_w1, new_ms_w1)

# Make shutters slightly narrower so they never touch door frames
src = src.replace(
    'off = w * 0.5 + 0.25\n        box(f"{name}_shL", (0.24, 0.08, h + 0.06),',
    'off = w * 0.5 + 0.21\n        box(f"{name}_shL", (0.18, 0.08, h + 0.06),'
)
src = src.replace(
    'box(f"{name}_shR", (0.24, 0.08, h + 0.06),',
    'box(f"{name}_shR", (0.18, 0.08, h + 0.06),'
)

with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "w") as f:
    f.write(src)
print("PATCHED_FIXES2_OK")
