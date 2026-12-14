with open("/home/luis/snowball-assets/build_cottages.py", "r") as f:
    src = f.read()

old_icicles = """    # Hanging snow icicles along front & back eaves
    for side_y in (-1.68, 1.68):
        for sx in (-1.65, -1.1, -0.55, 0.0, 0.55, 1.1, 1.65):
            drop_len = 0.22 + (abs(int(sx * 10)) % 3) * 0.07
            create_cone(
                f"icicle_{side_y}_{sx}",
                0.065,
                0.005,
                drop_len,
                (sx, side_y, 2.36 - drop_len * 0.5),
                m_icing,
                vertices=8,
                rot=(math.pi, 0, 0),
            )"""

new_icicles = """    # Hanging snow icicles along left & right roof eaves
    for side_x in (-1.82, 1.82):
        for idx, sy in enumerate((-1.45, -0.95, -0.45, 0.0, 0.45, 0.95, 1.45)):
            drop_len = 0.22 + (idx % 3) * 0.08
            create_cone(
                f"icicle_{side_x}_{idx}",
                0.06,
                0.005,
                drop_len,
                (side_x, sy, 2.36 - drop_len * 0.5),
                m_icing,
                vertices=8,
                rot=(math.pi, 0, 0),
            )

    # Half-timbering decorative beams on gable & side walls
    for sy in (-1.51, 1.51):
        create_box(f"gable_beam_v_{sy}", (0.12, 0.08, 1.48), (0, sy, 3.22), m_trim, bevel=0.015)
        for side_x in (-0.82, 0.82):
            create_box(
                f"gable_diag_{sy}_{side_x}",
                (0.10, 0.08, 1.18),
                (side_x, sy, 3.02),
                m_trim,
                bevel=0.015,
                rot=(0, side_x * 0.68, 0),
            )

    # Raised wooden shingle strips on roof slopes for rich silhouette
    for side in (-1, 1):
        rot_y = side * roof_pitch
        for r_idx, frac in enumerate((0.25, 0.52, 0.78)):
            rx = side * (1.88 * (1.0 - frac))
            rz = 2.46 + 1.66 * frac + 0.14
            create_box(
                f"shingle_strip_{side}_{r_idx}",
                (0.32, 3.38, 0.06),
                (rx, 0, rz),
                m_roof,
                bevel=0.02,
                rot=(0, rot_y, 0),
            )"""

assert old_icicles in src, "old_icicles not found"
src = src.replace(old_icicles, new_icicles)
with open("/home/luis/snowball-assets/build_cottages.py", "w") as f:
    f.write(src)
print("UPDATED_OK")
