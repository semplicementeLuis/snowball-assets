with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "r") as f:
    src = f.read()

steps_helper = '''def add_entrance_steps(prefix, door_x, front_y, base_top_z, rot_z, p):
    """Two chunky frosted cookie/stone steps leading from ground (z=0) up to base_top_z."""
    fx = math.sin(rot_z)
    fy = -math.cos(rot_z)
    # Upper step (flush with foundation front)
    h1 = base_top_z * 0.68
    box(
        f"{prefix}_step_top",
        (1.24, 0.42, h1),
        (door_x + fx * 0.21, front_y + fy * 0.21, h1 * 0.5),
        p["choco"],
        bevel=0.04,
        rot=(0, 0, rot_z),
    )
    box(
        f"{prefix}_step_top_ic",
        (1.18, 0.36, 0.06),
        (door_x + fx * 0.21, front_y + fy * 0.21, h1 + 0.02),
        p["icing"],
        bevel=0.025,
        rot=(0, 0, rot_z),
    )
    # Lower step (on ground)
    h2 = base_top_z * 0.36
    box(
        f"{prefix}_step_bot",
        (1.42, 0.42, h2),
        (door_x + fx * 0.56, front_y + fy * 0.56, h2 * 0.5),
        p["choco"],
        bevel=0.04,
        rot=(0, 0, rot_z),
    )
    box(
        f"{prefix}_step_bot_ic",
        (1.36, 0.36, 0.05),
        (door_x + fx * 0.56, front_y + fy * 0.56, h2 + 0.02),
        p["icing"],
        bevel=0.02,
        rot=(0, 0, rot_z),
    )


def export_glb(name):'''

assert "def export_glb(name):" in src
src = src.replace("def export_glb(name):", steps_helper)

# 1. Tower Chalet: widen base to cover the clock tower (+X up to +2.65) and replace single step with 2-tier steps
src = src.replace(
    '    box("main_base", (4.0, 3.6, 0.32), (-0.2, 0, 0.16), p["choco"], bevel=0.09)\n'
    '    box("base_frost", (3.85, 3.45, 0.10), (-0.2, 0, 0.34), p["icing"], bevel=0.04)',
    '    box("main_base", (4.95, 3.65, 0.32), (0.32, 0, 0.16), p["choco"], bevel=0.09)\n'
    '    box("base_frost", (4.80, 3.50, 0.10), (0.32, 0, 0.34), p["icing"], bevel=0.04)'
)
src = src.replace(
    '    box("step", (1.2, 0.45, 0.14), (-0.2, -1.78, 0.07), p["icing"], bevel=0.025)',
    '    add_entrance_steps("tw", -0.2, -1.82, 0.34, 0.0, p)'
)

# 2. L-Shape Cottage: steps from ground up to courtyard patio_slab / door
src = src.replace(
    '    add_arched_cookie_door("door", (0.75, -0.52, 1.02), 0.0, p["door_mint"], p)',
    '    add_arched_cookie_door("door", (0.75, -0.52, 1.02), 0.0, p["door_mint"], p)\n'
    '    add_entrance_steps("ls", 0.75, -1.88, 0.22, 0.0, p)'
)

# 3. Wide Bakery: steps in front of door (x=1.15, front_y=-1.45)
src = src.replace(
    '    add_arched_cookie_door("door", (1.15, -1.28, 1.02), 0.0, p["door_mint"], p)',
    '    add_arched_cookie_door("door", (1.15, -1.28, 1.02), 0.0, p["door_mint"], p)\n'
    '    add_entrance_steps("bk", 1.15, -1.45, 0.28, 0.0, p)'
)

# 4. Tiny Cottage: steps in front of round door (x=0, front_y=-1.68)
src = src.replace(
    '    sphere("door_kn", 0.07, (0.22, -1.32, 0.94), p["gold"], segs=8, rings=6)',
    '    sphere("door_kn", 0.07, (0.22, -1.32, 0.94), p["gold"], segs=8, rings=6)\n'
    '    add_entrance_steps("tn", 0.0, -1.66, 0.28, 0.0, p)'
)

# 5. Mansard 2-Story House: widen base to cover external chimney (-2.22) and add steps in front of veranda (-2.04)
src = src.replace(
    '    box("foundation_base", (4.0, 3.6, 0.30), (0, 0, 0.15), p["choco"], bevel=0.08)',
    '    box("foundation_base", (4.70, 3.70, 0.30), (-0.25, -0.05, 0.15), p["choco"], bevel=0.08)\n'
    '    box("foundation_frost", (4.55, 3.55, 0.08), (-0.25, -0.05, 0.32), p["icing"], bevel=0.03)'
)
src = src.replace(
    '    add_arched_cookie_door("door", (0, -1.16, 1.06), 0.0, p["door_red"], p)',
    '    add_arched_cookie_door("door", (0, -1.16, 1.06), 0.0, p["door_red"], p)\n'
    '    add_entrance_steps("ms", 0.0, -1.96, 0.32, 0.0, p)'
)

# 6. Elf Workshop: steps in front of door (x=-0.55, front_y=-1.60)
src = src.replace(
    '    add_arched_cookie_door("door", (-0.55, -1.36, 1.02), 0.0, p["door_mint"], p)',
    '    add_arched_cookie_door("door", (-0.55, -1.36, 1.02), 0.0, p["door_mint"], p)\n'
    '    add_entrance_steps("ws", -0.55, -1.60, 0.28, 0.0, p)'
)

with open("/home/luis/snowball-assets/build_cartoon_gingerbread.py", "w") as f:
    f.write(src)
print("PATCHED_BASES_STEPS_OK")
