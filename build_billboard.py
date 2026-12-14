import math
import os
import sys
import numpy as np
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from patch_btc_crest import build_iconic_btc_b

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def save_png(name, rgba):
    h, w, _ = rgba.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True)
    img.pixels.foreach_set(np.clip(rgba, 0.0, 1.0).ravel())
    path = os.path.join(TEX_DIR, f"{name}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return path


def generate_alpine_wood_textures():
    """Generate warm stylized Alpine timber planks & dark cedar woodgrain PNGs."""
    rng = np.random.default_rng(314)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S

    def make_wood(name, base_rgb, dark_rgb, plank_count=8):
        # Horizontal planks with subtle woodgrain waves
        plank_id = np.floor(yy * plank_count).astype(np.int32)
        plank_y = (yy * plank_count) % 1.0
        seam = (plank_y < 0.035) | (plank_y > 0.965)
        plank_var = (0.92 + 0.14 * ((plank_id * 37 % 11) / 10.0)).astype(np.float32)

        grain = np.sin((yy * 42.0 + np.sin(xx * 6.28 + plank_id * 1.7) * 0.45) * math.pi)
        grain = 0.5 + 0.5 * grain
        fine = rng.uniform(0.96, 1.04, (S, S)).astype(np.float32)

        rgba = np.zeros((S, S, 4), dtype=np.float32)
        for c in range(3):
            col = (base_rgb[c] * (0.86 + 0.18 * grain) * plank_var) * fine
            col = np.where(seam, dark_rgb[c] * 0.65, col)
            rgba[..., c] = np.clip(col, 0.0, 1.0)
        rgba[..., 3] = 1.0
        return save_png(name, rgba)

    make_wood("alpine_wood_warm", (0.56, 0.36, 0.20), (0.34, 0.20, 0.10), plank_count=8)
    make_wood("alpine_wood_dark", (0.30, 0.18, 0.11), (0.18, 0.10, 0.06), plank_count=6)


def make_tex_mat(name, png_name, roughness=0.62):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(TEX_DIR, f"{png_name}.png"), check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


def make_mat(name, srgb, roughness=0.45, metallic=0.0, emission=None, emission_strength=0.0):
    lin = tuple(c ** 2.2 for c in srgb)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission is not None and emission_strength > 0:
        elin = tuple(c ** 2.2 for c in emission)
        bsdf.inputs["Emission Color"].default_value = (*elin, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def cube_uv(obj, size=2.4):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=size)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def add_bevel(obj, w=0.035, segs=2):
    m = obj.modifiers.new("Bevel", "BEVEL")
    m.width = w
    m.segments = segs
    m.limit_method = "ANGLE"
    m.angle_limit = math.radians(30)


def box(name, size, loc, mat, bevel=0.03, rot=(0, 0, 0), uv_size=2.4):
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


def cyl(name, r, d, loc, mat, verts=20, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    if bevel > 0:
        add_bevel(obj, bevel, 2)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def build_hanging_lantern(prefix, loc, m_iron, m_gold, m_glow, m_snow):
    """Elegant Alpine wrought-iron & warm-glow hanging lantern."""
    lx, ly, lz = loc
    # Chain & top hook
    cyl(f"{prefix}_chain", 0.022, 0.36, (lx, ly, lz + 0.42), m_iron, verts=8)
    # Lantern cap (pyramidal roof)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.26, radius2=0.04, depth=0.20, location=(lx, ly, lz + 0.18))
    cap = bpy.context.active_object
    cap.name = f"{prefix}_cap"
    cap.data.materials.append(m_iron)
    # Snow puff on cap
    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.16, location=(lx, ly, lz + 0.26))
    sn = bpy.context.active_object
    sn.scale = (1.1, 1.1, 0.35)
    bpy.ops.object.transform_apply(scale=True)
    bpy.ops.object.shade_smooth()
    sn.data.materials.append(m_snow)
    # Warm glowing glass core
    cyl(f"{prefix}_glass", 0.14, 0.34, (lx, ly, lz - 0.06), m_glow, verts=6)
    # Gold bottom finial + iron base ring
    cyl(f"{prefix}_bot", 0.17, 0.06, (lx, ly, lz - 0.25), m_iron, verts=6)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=0.055, location=(lx, ly, lz - 0.31))
    fin = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    fin.data.materials.append(m_gold)


def build_alpine_bitcoin_crest(loc, m_wood_dark, m_gold, m_gold_bright):
    """Refined Alpine chalet gold-on-walnut 3D Bitcoin medallion."""
    cx, cy, cz = loc

    # Thick chamfered dark-walnut backing medallion
    cyl("bb_btc_backing", 0.80, 0.14, (cx, cy, cz), m_wood_dark, verts=48, rot=(math.pi / 2, 0, 0), bevel=0.025)

    # Brushed gold outer bezel ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.76, minor_radius=0.055, major_segments=48, minor_segments=12,
        location=(cx, cy - 0.065, cz), rotation=(math.pi / 2, 0, 0)
    )
    rim = bpy.context.active_object
    rim.name = "bb_btc_gold_rim"
    bpy.ops.object.shade_smooth()
    rim.data.materials.append(m_gold)

    # Subtle inner gold ring
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.63, minor_radius=0.020, major_segments=48, minor_segments=8,
        location=(cx, cy - 0.072, cz), rotation=(math.pi / 2, 0, 0)
    )
    irim = bpy.context.active_object
    irim.name = "bb_btc_inner_rim"
    bpy.ops.object.shade_smooth()
    irim.data.materials.append(m_gold)

    # Sculpted 3D warm-gold Bitcoin ₿ logo (our razor-sharp manifold curve!)
    build_iconic_btc_b("bb_btc_symbol", (cx, cy - 0.100, cz), 0.78, m_gold_bright)


def build_billboard():
    clear_scene()
    generate_alpine_wood_textures()

    m_wood = make_tex_mat("alpine_wood", "alpine_wood_warm", roughness=0.62)
    m_wood_dark = make_tex_mat("alpine_wood_dark", "alpine_wood_dark", roughness=0.58)
    m_stone = make_mat("alpine_stone", (0.62, 0.54, 0.47), roughness=0.78)
    m_stone_dark = make_mat("alpine_stone_dark", (0.48, 0.42, 0.37), roughness=0.80)
    m_slate = make_mat("roof_slate", (0.24, 0.25, 0.29), roughness=0.64)
    m_snow = make_mat("snow_thick", (0.95, 0.97, 1.0), roughness=0.55)
    m_gold = make_mat("brushed_gold", (0.94, 0.74, 0.28), roughness=0.28, metallic=0.68)
    m_gold_bright = make_mat("bright_gold", (1.0, 0.83, 0.34), roughness=0.22, metallic=0.72)
    m_iron = make_mat("wrought_iron", (0.18, 0.17, 0.19), roughness=0.45, metallic=0.60)
    m_glow = make_mat("lantern_glow", (1.0, 0.90, 0.65), roughness=0.2, emission=(1.0, 0.82, 0.42), emission_strength=2.2)

    # ------------------------------------------------------------------
    # 1. SOLID ALPINE STONE TERRACE + WIDE FRONT STEPS + SNOW LEDGES
    # ------------------------------------------------------------------
    box("bb_base_bot", (10.4, 2.0, 0.24), (0, 0, 0.12), m_stone_dark, bevel=0.05)
    box("bb_base_top", (9.8, 1.55, 0.22), (0, 0, 0.34), m_stone, bevel=0.04)
    box("bb_base_snow", (9.65, 1.42, 0.08), (0, 0, 0.48), m_snow, bevel=0.03)
    # Wide stone front steps
    box("bb_step_1", (4.2, 0.60, 0.16), (0, -1.22, 0.08), m_stone_dark, bevel=0.035)
    box("bb_step_2", (3.8, 0.42, 0.14), (0, -1.04, 0.22), m_stone, bevel=0.03)

    # ------------------------------------------------------------------
    # 2. CARVED STONE PLINTHS + STURDY CHAMFERED ALPINE TIMBER COLUMNS
    #    + KNEE BRACES + HANGING ALPINE LANTERNS
    # ------------------------------------------------------------------
    for sx in (-4.60, 4.60):
        side = 1.0 if sx > 0 else -1.0
        # Carved stone base plinth with snow cap
        box(f"bb_plinth_{sx}", (1.05, 1.05, 1.10), (sx, 0, 0.95), m_stone, bevel=0.045)
        box(f"bb_plinth_cap_{sx}", (1.14, 1.14, 0.12), (sx, 0, 1.54), m_stone_dark, bevel=0.035)
        box(f"bb_plinth_snow_{sx}", (1.08, 1.08, 0.06), (sx, 0, 1.62), m_snow, bevel=0.025)

        # Heavy chamfered dark-timber chalet column
        box(f"bb_col_{sx}", (0.46, 0.46, 5.40), (sx, 0, 4.25), m_wood_dark, bevel=0.05)
        # Brushed-gold architectural collar bands on column
        box(f"bb_col_band_b_{sx}", (0.52, 0.52, 0.10), (sx, 0, 2.05), m_gold, bevel=0.02)
        box(f"bb_col_band_t_{sx}", (0.52, 0.52, 0.10), (sx, 0, 6.65), m_gold, bevel=0.02)

        # Outer timber bracket arm + hanging warm Alpine lantern!
        arm_x = sx + side * 0.58
        box(f"bb_arm_{sx}", (0.85, 0.14, 0.14), (sx + side * 0.48, -0.05, 6.18), m_wood_dark, bevel=0.025)
        box(f"bb_arm_brace_{sx}", (0.52, 0.10, 0.10), (sx + side * 0.34, -0.05, 5.96), m_wood_dark, bevel=0.02, rot=(0, side * math.radians(42), 0))
        build_hanging_lantern(f"bb_lant_{sx}", (sx + side * 0.80, -0.05, 5.56), m_iron, m_gold, m_glow, m_snow)

    # Sturdy timber under-supports & chalet knee-braces supporting the screen deck
    for bx in (-2.6, 0.0, 2.6):
        box(f"bb_support_{bx}", (0.34, 0.38, 1.55), (bx, 0.04, 1.22), m_wood_dark, bevel=0.035)
        box(f"bb_support_foot_{bx}", (0.46, 0.48, 0.18), (bx, 0.04, 0.52), m_stone_dark, bevel=0.03)
    # Angled chalet knee-braces under lower beam
    for bx, sign in ((-2.6, -1), (-2.6, 1), (2.6, -1), (2.6, 1)):
        box(f"bb_brace_{bx}_{sign}", (0.68, 0.18, 0.16), (bx + sign * 0.32, 0.04, 1.66), m_wood_dark, bevel=0.025, rot=(0, sign * math.radians(42), 0))

    # ------------------------------------------------------------------
    # 3. MAIN ALPINE TIMBER SCREEN FRAME + BRUSHED GOLD MOLDING
    #    Screen sits at [0, -0.31, 4.45] in Blender (8.4m x 4.2m)
    # ------------------------------------------------------------------
    box("bb_frame_main", (9.10, 0.54, 4.92), (0, 0.04, 4.45), m_wood, bevel=0.05, uv_size=2.8)
    # Dark-oak recessed shadowbox surround
    box("bb_frame_bezel", (8.72, 0.14, 4.52), (0, -0.22, 4.45), m_wood_dark, bevel=0.03)

    # Crisp brushed-gold mitered picture-frame molding around the screen
    box("bb_gold_top", (8.86, 0.10, 0.11), (0, -0.28, 6.66), m_gold, bevel=0.02)
    box("bb_gold_bot", (8.86, 0.10, 0.11), (0, -0.28, 2.24), m_gold, bevel=0.02)
    box("bb_gold_l", (0.11, 0.10, 4.52), (-4.38, -0.28, 4.45), m_gold, bevel=0.02)
    box("bb_gold_r", (0.11, 0.10, 4.52), (4.38, -0.28, 4.45), m_gold, bevel=0.02)

    # Heavy horizontal chalet cornice beams (top & bottom of screen)
    box("bb_beam_top", (9.90, 0.68, 0.30), (0, -0.02, 6.92), m_wood_dark, bevel=0.04)
    box("bb_beam_bot", (9.80, 0.62, 0.28), (0, -0.02, 1.98), m_wood_dark, bevel=0.04)
    # Subtle snow dusting on bottom beam front ledge
    box("bb_beam_bot_snow", (9.40, 0.18, 0.06), (0, -0.28, 2.13), m_snow, bevel=0.02)

    # ------------------------------------------------------------------
    # 4. ELEGANT ALPINE CHALET GABLE + EXPOSED TIMBER TRUSS + SNOWY ROOF
    # ------------------------------------------------------------------
    hw, hd, bz, pz = 4.95, 0.44, 7.04, 8.95
    mesh = bpy.data.meshes.new("bb_gable")
    g_obj = bpy.data.objects.new("bb_gable", mesh)
    bpy.context.collection.objects.link(g_obj)
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, -hd, bz))
    v1 = bm.verts.new((hw, -hd, bz))
    v2 = bm.verts.new((0, -hd, pz))
    v3 = bm.verts.new((-hw, hd, bz))
    v4 = bm.verts.new((hw, hd, bz))
    v5 = bm.verts.new((0, hd, pz))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v3, v0, v2, v5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    cube_uv(g_obj, 2.4)
    g_obj.data.materials.append(m_wood)

    # Exposed Alpine dark-timber truss struts on front of gable (clean architectural framing!)
    box("bb_truss_base", (9.60, 0.16, 0.16), (0, -0.46, bz + 0.06), m_wood_dark, bevel=0.025)
    for side in (-1, 1):
        # Diagonal chalet struts flanking the central Bitcoin medallion
        box(
            f"bb_truss_diag_{side}", (2.15, 0.14, 0.14),
            (side * 2.15, -0.46, bz + 0.46),
            m_wood_dark, bevel=0.02, rot=(0, side * math.radians(-22), 0)
        )
        # Decorative gold truss boss studs
        cyl(f"bb_truss_stud_{side}", 0.065, 0.06, (side * 2.85, -0.52, bz + 0.32), m_gold, verts=12, rot=(math.pi / 2, 0, 0))

    # Overhanging pitched Alpine roof (dark slate deck + carved timber rafters + thick sculpted snow!)
    overhang_x = 0.72
    pitch = math.atan2(pz - bz, hw + overhang_x)
    slope = math.hypot(hw + overhang_x, pz - bz)
    for side in (-1, 1):
        rx = side * (hw + overhang_x) * 0.50
        rz = (bz + pz) * 0.50 + 0.06
        # Dark slate roof deck
        box(
            f"bb_roof_deck_{side}", (slope + 0.18, 2.15, 0.18),
            (rx, 0, rz),
            m_slate, bevel=0.035, rot=(0, side * pitch, 0), uv_size=2.0
        )
        # Warm dark-timber bargeboard (front trim along roof slope)
        box(
            f"bb_roof_fascia_{side}", (slope + 0.22, 0.14, 0.22),
            (rx, -1.04, rz - 0.02),
            m_wood_dark, bevel=0.03, rot=(0, side * pitch, 0)
        )
        # Subtle gold accent strip along front fascia
        box(
            f"bb_roof_gold_{side}", (slope + 0.12, 0.05, 0.045),
            (rx, -1.11, rz - 0.02),
            m_gold, bevel=0.01, rot=(0, side * pitch, 0)
        )
        # Thick puffy Alpine snow blanket on roof
        box(
            f"bb_roof_snow_{side}", (slope + 0.26, 2.22, 0.22),
            (rx, 0, rz + 0.18),
            m_snow, bevel=0.09, rot=(0, side * pitch, 0)
        )

    # Rounded snow ridge cap + golden finial peak
    box("bb_ridge_snow", (0.48, 2.24, 0.26), (0, 0, pz + 0.26), m_snow, bevel=0.11)
    cyl("bb_peak_finial", 0.08, 0.26, (0, -1.08, pz + 0.22), m_gold, verts=16)

    # ------------------------------------------------------------------
    # 5. REFINED GOLD-ON-WALNUT 3D BITCOIN CREST AT GABLE CENTER
    # ------------------------------------------------------------------
    build_alpine_bitcoin_crest((0.0, -0.48, 7.90), m_wood_dark, m_gold, m_gold_bright)

    path = os.path.join(OUT_DIR, "btc_billboard.glb")
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", export_yup=True, export_apply=True,
        export_materials="EXPORT", export_image_format="AUTO"
    )
    print(f"EXPORTED: {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    build_billboard()
