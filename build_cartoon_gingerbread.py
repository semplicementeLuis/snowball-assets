import math
import os
import numpy as np
import bpy
import bmesh
from mathutils import Vector, Matrix

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TEX_DIR, exist_ok=True)


def save_png(name, rgba_srgb, is_data=False):
    """Save (H, W, 4) float32 array in 0..1 to PNG."""
    h, w, _ = rgba_srgb.shape
    img = bpy.data.images.new(name, width=w, height=h, alpha=True, is_data=is_data)
    img.pixels.foreach_set(np.clip(rgba_srgb, 0.0, 1.0).ravel())
    path = os.path.join(TEX_DIR, f"{name}.png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return path


def height_to_normal(height_2d, strength=2.2):
    """Convert a 2D float32 heightmap (0..1) into an OpenGL tangent-space Normal Map RGBA."""
    dy = np.roll(height_2d, -1, axis=0) - np.roll(height_2d, 1, axis=0)
    dx = np.roll(height_2d, -1, axis=1) - np.roll(height_2d, 1, axis=1)
    nx = -dx * strength
    ny = -dy * strength
    nz = np.ones_like(height_2d)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    out = np.zeros((*height_2d.shape, 4), dtype=np.float32)
    out[..., 0] = (nx / norm) * 0.5 + 0.5
    out[..., 1] = (ny / norm) * 0.5 + 0.5
    out[..., 2] = (nz / norm) * 0.5 + 0.5
    out[..., 3] = 1.0
    return out


def generate_cartoon_textures():
    """Generate bright, stylized, hand-painted-look 512x512 cartoon gingerbread & candy textures."""
    rng = np.random.default_rng(2026)
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S

    def smooth_noise(scale):
        grid = rng.random((scale, scale)).astype(np.float32)
        gy = (yy * scale) % scale
        gx = (xx * scale) % scale
        y0 = np.floor(gy).astype(np.int32) % scale
        x0 = np.floor(gx).astype(np.int32) % scale
        y1 = (y0 + 1) % scale
        x1 = (x0 + 1) % scale
        fy = gy - np.floor(gy)
        fx = gx - np.floor(gx)
        fy = fy * fy * (3 - 2 * fy)
        fx = fx * fx * (3 - 2 * fx)
        return (
            (grid[y0, x0] * (1 - fx) + grid[y0, x1] * fx) * (1 - fy)
            + (grid[y1, x0] * (1 - fx) + grid[y1, x1] * fx) * fy
        )

    n8 = smooth_noise(8)
    n24 = smooth_noise(24)
    n64 = smooth_noise(64)
    cookie_h = 0.5 * n8 + 0.32 * n24 + 0.18 * n64

    # 1. WARM GOLDEN BAKED GINGERBREAD COOKIE (bright cartoon amber-caramel!)
    gb = np.zeros((S, S, 4), dtype=np.float32)
    # Soft toasted edge gradient (slightly richer caramel near bottom/top)
    toast = 0.88 + 0.16 * np.sin(yy * math.pi)
    crumb = 0.90 + 0.14 * n24 + 0.08 * n64
    # Vibrant sRGB gingerbread: ~#D98332
    gb[..., 0] = np.clip(0.84 * toast * crumb, 0, 1)
    gb[..., 1] = np.clip(0.49 * toast * crumb, 0, 1)
    gb[..., 2] = np.clip(0.20 * toast * crumb, 0, 1)
    # Soft cartoon cookie dimples (baked air pockets)
    dimples = n64 < 0.18
    gb[dimples, 0] *= 0.86
    gb[dimples, 1] *= 0.82
    gb[dimples, 2] *= 0.78
    # Delicate white royal-icing piped diamond lattice (subtle cartoon cookie decoration)
    d1 = np.abs(((xx * 3.0 + yy * 3.0) % 1.0) - 0.5)
    d2 = np.abs(((xx * 3.0 - yy * 3.0) % 1.0) - 0.5)
    pipe_mask = (d1 < 0.022) | (d2 < 0.022)
    # Softly blend piped sugar dots at intersections
    dot_mask = (d1 < 0.042) & (d2 < 0.042)
    gb[pipe_mask, 0] = gb[pipe_mask, 0] * 0.25 + 0.75 * 0.99
    gb[pipe_mask, 1] = gb[pipe_mask, 1] * 0.25 + 0.75 * 0.96
    gb[pipe_mask, 2] = gb[pipe_mask, 2] * 0.25 + 0.75 * 0.92
    gb[dot_mask, :3] = (1.0, 0.97, 0.93)
    gb[..., 3] = 1.0
    save_png("gb_cookie_albedo", gb)
    save_png("gb_cookie_normal", height_to_normal(cookie_h + pipe_mask.astype(np.float32) * 0.45, 2.5), is_data=True)

    # 2. WARM HONEY-BUTTER SHORTBREAD BISCUIT (for 2nd stories / bakery)
    hb = np.zeros((S, S, 4), dtype=np.float32)
    hb[..., 0] = np.clip(0.92 * toast * crumb, 0, 1)
    hb[..., 1] = np.clip(0.67 * toast * crumb, 0, 1)
    hb[..., 2] = np.clip(0.35 * toast * crumb, 0, 1)
    # Subtle piped scalloped horizontal icing trim band
    wave = np.abs(yy - (0.14 + 0.03 * np.sin(xx * math.pi * 12.0))) < 0.022
    hb[wave, :3] = (1.0, 0.98, 0.95)
    hb[..., 3] = 1.0
    save_png("gb_honey_albedo", hb)

    # 3. MILK CHOCOLATE WAFER BISCUIT (warm, appetizing cartoon chocolate — NOT black!)
    ch = np.zeros((S, S, 4), dtype=np.float32)
    wu = np.abs(np.sin(xx * math.pi * 6.0))
    wv = np.abs(np.sin(yy * math.pi * 6.0))
    ridge = np.minimum(wu, wv)
    bevel_h = np.clip((ridge - 0.12) / 0.18, 0.0, 1.0)
    ch_shade = (0.76 + 0.26 * bevel_h) * (0.94 + 0.08 * n24)
    # Warm milk chocolate #7B4226
    ch[..., 0] = np.clip(0.54 * ch_shade, 0, 1)
    ch[..., 1] = np.clip(0.28 * ch_shade, 0, 1)
    ch[..., 2] = np.clip(0.15 * ch_shade, 0, 1)
    # Cream frosting piped into wafer grooves
    cream_seam = ridge < 0.10
    ch[cream_seam, 0] = 0.96
    ch[cream_seam, 1] = 0.91
    ch[cream_seam, 2] = 0.84
    ch[..., 3] = 1.0
    save_png("gb_choco_albedo", ch)
    save_png("gb_choco_normal", height_to_normal(bevel_h, 3.2), is_data=True)

    # 4. CHUNKY SCALLOPED COOKIE ROOF SHINGLES (with thick royal icing edges & colorful sprinkles!)
    def make_shingle_set(prefix, base_rgb, edge_highlight_rgb):
        rows, cols = 5.0, 6.0
        ry = yy * rows
        row_i = np.floor(ry)
        fy = ry - row_i
        rx = (xx * cols + (row_i % 2) * 0.5) % 1.0
        # Plump semicircular cookie scallop
        arch = 0.72 + 0.22 * np.sin(rx * math.pi)
        icing_band = (fy > arch - 0.14) & (fy < arch + 0.05)
        shadow_band = fy >= arch + 0.05
        # Soft top-to-bottom cartoon gradient per shingle
        tile_grad = 0.88 + 0.20 * (1.0 - fy)
        tex = np.zeros((S, S, 4), dtype=np.float32)
        for c in range(3):
            tex[..., c] = np.clip(base_rgb[c] * tile_grad * (0.94 + 0.08 * n24), 0, 1)
        # Highlight rim just above icing
        hi_band = (fy > arch - 0.22) & (fy <= arch - 0.14)
        for c in range(3):
            tex[hi_band, c] = np.clip(tex[hi_band, c] * 0.5 + edge_highlight_rgb[c] * 0.5, 0, 1)
        # Deep cozy shadow under each tile
        tex[shadow_band, :3] *= 0.62
        # Thick creamy white royal icing border
        tex[icing_band, 0] = 0.99
        tex[icing_band, 1] = 0.97
        tex[icing_band, 2] = 0.95
        # Glossy cartoon candy sprinkles scattered on tiles
        sprinkle_colors = [
            (0.95, 0.22, 0.26),  # cherry red
            (0.18, 0.76, 0.48),  # mint green
            (1.00, 0.80, 0.16),  # lemon gold
            (0.28, 0.72, 0.98),  # sky blue
        ]
        for k in range(36):
            cx = rng.uniform(0.05, 0.95)
            cy = rng.uniform(0.05, 0.95)
            dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
            mask = (dist < 0.014) & (~icing_band) & (~shadow_band)
            col = sprinkle_colors[k % 4]
            tex[mask, 0] = col[0]
            tex[mask, 1] = col[1]
            tex[mask, 2] = col[2]
        tex[..., 3] = 1.0
        save_png(f"{prefix}_albedo", tex)

        sh_h = np.clip(1.0 - fy * 0.5, 0.0, 1.0)
        sh_h[icing_band] = 1.0
        sh_h[shadow_band] = 0.1
        save_png(f"{prefix}_normal", height_to_normal(sh_h, 3.0), is_data=True)

    # Berry-Red Glazed Cookie Roof
    make_shingle_set("roof_red", (0.86, 0.20, 0.22), (1.0, 0.55, 0.52))
    # Mint-Holly Sugar Cookie Roof
    make_shingle_set("roof_mint", (0.16, 0.64, 0.44), (0.55, 0.92, 0.74))
    # Caramel-Wafer Gingerbread Roof
    make_shingle_set("roof_caramel", (0.76, 0.40, 0.16), (0.98, 0.72, 0.42))
    # Berry-Plum Frosting Roof (for Mansard Villa)
    make_shingle_set("roof_plum", (0.48, 0.24, 0.62), (0.80, 0.58, 0.92))

    # 5. GLOSSY CANDY CANE STRIPES (vibrant cherry red + crisp white + mint accent)
    cc = np.zeros((S, S, 4), dtype=np.float32)
    diag = (xx * 3.0 + yy * 3.0) % 1.0
    cc[..., :3] = (0.99, 0.98, 0.98)
    red_m = diag < 0.44
    mint_m = (diag > 0.50) & (diag < 0.56)
    cc[red_m, :3] = (0.94, 0.12, 0.18)
    cc[mint_m, :3] = (0.16, 0.72, 0.46)
    cc[..., 3] = 1.0
    save_png("candy_cane_albedo", cc)

    # 6. PEPPERMINT SWIRL (bold cartoon pinwheel)
    pm = np.zeros((S, S, 4), dtype=np.float32)
    dx = xx - 0.5
    dy = yy - 0.5
    rad = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)
    swirl = np.sin(ang * 5.0 + rad * 15.0) > 0.0
    pm[..., :3] = (0.99, 0.98, 0.99)
    pm[swirl, :3] = (0.94, 0.13, 0.19)
    # Glossy white highlight dot
    hi = np.sqrt((xx - 0.36) ** 2 + (yy - 0.64) ** 2) < 0.09
    pm[hi, :3] = 1.0
    pm[..., 3] = 1.0
    save_png("peppermint_albedo", pm)

    # 7. WARM CARTOON GLOWING WINDOW (honey-amber gradient + frosty blue-white corners)
    win = np.zeros((S, S, 4), dtype=np.float32)
    r_center = np.sqrt((xx - 0.5) ** 2 + (yy - 0.5) ** 2) * 1.4
    glow = np.clip(1.0 - r_center * 0.45, 0.55, 1.0)
    win[..., 0] = 1.0 * glow
    win[..., 1] = 0.84 * glow
    win[..., 2] = 0.38 * glow
    # Frosted icy corners
    frost = np.clip((r_center - 0.72) * 3.5, 0.0, 0.65)
    win[..., 0] = win[..., 0] * (1 - frost) + 0.95 * frost
    win[..., 1] = win[..., 1] * (1 - frost) + 0.97 * frost
    win[..., 2] = win[..., 2] * (1 - frost) + 1.00 * frost
    win[..., 3] = 1.0
    save_png("window_glow_albedo", win)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_pbr_tex_mat(name, albedo_name, normal_name=None, roughness=0.58, uv_scale=1.0, emissive_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = roughness

    tex_node = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(os.path.join(TEX_DIR, f"{albedo_name}.png"), check_existing=True)
    tex_node.image = img

    if uv_scale != 1.0:
        uv_node = nt.nodes.new("ShaderNodeTexCoord")
        map_node = nt.nodes.new("ShaderNodeMapping")
        map_node.inputs["Scale"].default_value = (uv_scale, uv_scale, 1.0)
        nt.links.new(uv_node.outputs["UV"], map_node.inputs["Vector"])
        nt.links.new(map_node.outputs["Vector"], tex_node.inputs["Vector"])
    else:
        map_node = None

    nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])

    if emissive_strength > 0:
        nt.links.new(tex_node.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emissive_strength

    if normal_name:
        norm_tex = nt.nodes.new("ShaderNodeTexImage")
        n_img = bpy.data.images.load(os.path.join(TEX_DIR, f"{normal_name}.png"), check_existing=True)
        n_img.colorspace_settings.name = "Non-Color"
        norm_tex.image = n_img
        if map_node:
            nt.links.new(map_node.outputs["Vector"], norm_tex.inputs["Vector"])
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = 0.65
        nt.links.new(norm_tex.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def make_cartoon_mat(name, srgb_hex_tuple, roughness=0.38, metallic=0.0, emission_strength=0.0):
    """Accepts sRGB (0..1) and converts to Blender linear for vibrant cartoon look!"""
    def to_lin(c):
        return c ** 2.2

    lin = tuple(to_lin(c) for c in srgb_hex_tuple)
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*lin, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_strength > 0:
        bsdf.inputs["Emission Color"].default_value = (*lin, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def palette():
    return {
        "gb": make_pbr_tex_mat("gingerbread", "gb_cookie_albedo", "gb_cookie_normal", roughness=0.68),
        "honey": make_pbr_tex_mat("honey_biscuit", "gb_honey_albedo", "gb_cookie_normal", roughness=0.62),
        "choco": make_pbr_tex_mat("choco_wafer", "gb_choco_albedo", "gb_choco_normal", roughness=0.42),
        "roof_red": make_pbr_tex_mat("roof_red", "roof_red_albedo", "roof_red_normal", roughness=0.40),
        "roof_mint": make_pbr_tex_mat("roof_mint", "roof_mint_albedo", "roof_mint_normal", roughness=0.40),
        "roof_caramel": make_pbr_tex_mat("roof_caramel", "roof_caramel_albedo", "roof_caramel_normal", roughness=0.42),
        "roof_plum": make_pbr_tex_mat("roof_plum", "roof_plum_albedo", "roof_plum_normal", roughness=0.38),
        "candy_cane": make_pbr_tex_mat("candy_cane", "candy_cane_albedo", roughness=0.22),
        "peppermint": make_pbr_tex_mat("peppermint", "peppermint_albedo", roughness=0.24),
        "window": make_pbr_tex_mat("window_glow", "window_glow_albedo", roughness=0.18, emissive_strength=2.2),
        "icing": make_cartoon_mat("royal_icing", (0.99, 0.97, 0.95), roughness=0.32),
        "icing_pink": make_cartoon_mat("pink_icing", (1.00, 0.72, 0.80), roughness=0.30),
        "door_red": make_cartoon_mat("cherry_door", (0.86, 0.18, 0.22), roughness=0.32),
        "door_mint": make_cartoon_mat("mint_door", (0.16, 0.68, 0.48), roughness=0.32),
        "door_choco": make_cartoon_mat("choco_door", (0.48, 0.22, 0.11), roughness=0.38),
        "gold": make_cartoon_mat("candy_gold", (1.00, 0.80, 0.22), roughness=0.22, metallic=0.65),
        "gum_red": make_cartoon_mat("gum_red", (0.94, 0.16, 0.22), roughness=0.22),
        "gum_mint": make_cartoon_mat("gum_mint", (0.16, 0.78, 0.50), roughness=0.22),
        "gum_gold": make_cartoon_mat("gum_gold", (1.00, 0.82, 0.16), roughness=0.22),
        "gum_sky": make_cartoon_mat("gum_sky", (0.24, 0.72, 0.98), roughness=0.22),
        "holly": make_cartoon_mat("holly_green", (0.14, 0.58, 0.24), roughness=0.45),
        "bulb_red": make_cartoon_mat("bulb_red", (1.0, 0.24, 0.24), emission_strength=3.2),
        "bulb_gold": make_cartoon_mat("bulb_gold", (1.0, 0.85, 0.25), emission_strength=3.2),
        "bulb_mint": make_cartoon_mat("bulb_mint", (0.28, 1.0, 0.56), emission_strength=3.2),
    }


def apply_cube_uv(obj, cube_size=2.2):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.cube_project(cube_size=cube_size)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.select_set(False)


def add_bevel(obj, width=0.05, segments=2):
    mod = obj.modifiers.new("Bevel", "BEVEL")
    mod.width = width
    mod.segments = segments
    mod.limit_method = "ANGLE"
    mod.angle_limit = math.radians(30)


def flared_cookie_body(name, w_bot, d_bot, h, loc, mat, flare=1.08, bulge=1.04, bevel=0.08):
    """
    Creates a charming cartoon gingerbread wall block that flares slightly outward
    toward the eaves (like baked dough / chibi storybook cottages — NOT a rigid box!).
    """
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bm = bmesh.new()

    rings = [
        (0.0, 1.0),
        (0.5, (1.0 + flare) * 0.5 * bulge),
        (1.0, flare),
    ]
    ring_verts = []
    for z_frac, sc in rings:
        hw = (w_bot * 0.5) * sc
        hd = (d_bot * 0.5) * sc
        z = z_frac * h
        rv = [
            bm.verts.new((-hw, -hd, z)),
            bm.verts.new((hw, -hd, z)),
            bm.verts.new((hw, hd, z)),
            bm.verts.new((-hw, hd, z)),
        ]
        ring_verts.append(rv)

    # Bottom & top caps
    bm.faces.new(list(reversed(ring_verts[0])))
    bm.faces.new(ring_verts[-1])
    for r in range(len(ring_verts) - 1):
        a = ring_verts[r]
        b = ring_verts[r + 1]
        for i in range(4):
            ni = (i + 1) % 4
            bm.faces.new((a[i], a[ni], b[ni], b[i]))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    obj.location = loc
    add_bevel(obj, width=bevel, segments=2)
    apply_cube_uv(obj, cube_size=2.4)
    obj.data.materials.append(mat)
    return obj


def swooping_storybook_roof(prefix, width, depth, base_z, peak_z, m_roof, m_icing, center=(0, 0), rot_z=0.0, overhang=0.52):
    """
    Builds a chunky, slightly concave SWOOPING fairytale roof (the eaves kick softly outward!)
    with a thick puffy snow/frosting blanket on top and plump piped icing ridge.
    """
    cx, cy = center
    hw = width * 0.5 + overhang
    hd = depth * 0.5 + overhang * 0.85
    rise = peak_z - base_z

    def build_curved_slab(name, thick, z_offset, w_scale, d_scale, mat, uv_size=1.8):
        mesh = bpy.data.meshes.new(name)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        bm = bmesh.new()

        steps = 6  # smooth curve from left eave -> ridge -> right eave
        top_front = []
        top_back = []
        bot_front = []
        bot_back = []
        hhw = hw * w_scale
        hhd = hd * d_scale

        for i in range(-steps, steps + 1):
            u = i / steps  # -1..+1
            au = abs(u)
            # Concave fairytale swoop: steeper near peak, flaring gently outward at eaves!
            z_curve = base_z + rise * ((1.0 - au) ** 1.32) + z_offset
            x = u * hhw
            top_front.append(bm.verts.new((x, -hhd, z_curve + thick * 0.5)))
            top_back.append(bm.verts.new((x, hhd, z_curve + thick * 0.5)))
            bot_front.append(bm.verts.new((x, -hhd, z_curve - thick * 0.5)))
            bot_back.append(bm.verts.new((x, hhd, z_curve - thick * 0.5)))

        n = len(top_front)
        for i in range(n - 1):
            bm.faces.new((top_front[i], top_front[i + 1], top_back[i + 1], top_back[i]))
            bm.faces.new((bot_back[i], bot_back[i + 1], bot_front[i + 1], bot_front[i]))
            bm.faces.new((bot_front[i], bot_front[i + 1], top_front[i + 1], top_front[i]))
            bm.faces.new((top_back[i], top_back[i + 1], bot_back[i + 1], bot_back[i]))
        # Left & right eave end caps
        bm.faces.new((bot_back[0], bot_front[0], top_front[0], top_back[0]))
        bm.faces.new((bot_front[-1], bot_back[-1], top_back[-1], top_front[-1]))

        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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
        return obj

    # Chunky glazed cookie roof + thick puffy royal-icing snow blanket
    build_curved_slab(f"{prefix}_roof_tile", 0.22, 0.0, 1.0, 1.0, m_roof, uv_size=1.8)
    build_curved_slab(f"{prefix}_roof_icing", 0.13, 0.14, 0.90, 0.94, m_icing, uv_size=2.0)

    # Plump piped-icing bead chain along the ridge (toothpaste-like!)
    cos_z = math.cos(rot_z)
    sin_z = math.sin(rot_z)
    bead_count = max(5, int(depth * 2.4))
    for i in range(bead_count):
        t = (i / max(1, bead_count - 1)) * 2.0 - 1.0
        ly = t * (hd - 0.1)
        wx = cx - ly * sin_z
        wy = cy + ly * cos_z
        sphere(f"{prefix}_ridge_{i}", 0.16, (wx, wy, peak_z + 0.26), m_icing, segs=10, rings=7, scale=(1.1, 1.25, 0.95))

    # Pillowy rounded frosting drips along BOTH side eaves!
    drip_count = max(6, int(depth * 2.5))
    for side in (-1, 1):
        for i in range(drip_count):
            t = (i / max(1, drip_count - 1)) * 2.0 - 1.0
            lx = side * (hw - 0.04)
            ly = t * (hd - 0.12)
            wx = cx + lx * cos_z - ly * sin_z
            wy = cy + lx * sin_z + ly * cos_z
            r = 0.12 + (i % 2) * 0.035
            drop_z = 1.15 + (i % 3) * 0.45
            sphere(
                f"{prefix}_drip_{side}_{i}",
                r,
                (wx, wy, base_z - r * (drop_z - 0.65)),
                m_icing,
                segs=8,
                rings=6,
                scale=(1.0, 1.0, drop_z),
            )


def box(name, size, loc, mat, bevel=0.03, rot=(0, 0, 0), uv_size=2.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    apply_cube_uv(obj, cube_size=uv_size)
    obj.data.materials.append(mat)
    return obj


def cyl(name, radius, depth, loc, mat, verts=14, rot=(0, 0, 0), bevel=0.0, uv_size=1.4):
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
    return obj


def sphere(name, radius, loc, mat, segs=10, rings=7, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=segs, ring_count=rings, radius=radius, location=loc
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def gable_fill(name, width, depth, base_z, peak_z, mat, center=(0, 0), rot_z=0.0):
    mesh = bpy.data.meshes.new(name)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    hw = width * 0.5
    hd = depth * 0.5
    bm = bmesh.new()
    v0 = bm.verts.new((-hw, -hd, base_z))
    v1 = bm.verts.new((hw, -hd, base_z))
    v2 = bm.verts.new((0, -hd, peak_z))
    v3 = bm.verts.new((-hw, hd, base_z))
    v4 = bm.verts.new((hw, hd, base_z))
    v5 = bm.verts.new((0, hd, peak_z))
    bm.faces.new((v0, v1, v2))
    bm.faces.new((v4, v3, v5))
    bm.faces.new((v0, v3, v4, v1))
    bm.faces.new((v1, v4, v5, v2))
    bm.faces.new((v3, v0, v2, v5))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    obj.location = (center[0], center[1], 0)
    obj.rotation_euler = (0, 0, rot_z)
    apply_cube_uv(obj, cube_size=2.4)
    obj.data.materials.append(mat)
    return obj


def add_hooked_candy_cane(name, loc, height, rot_z, p, scale=1.0):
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
    return obj


def add_lollipop(name, loc, height, p, color_key="peppermint", radius=0.30):
    cx, cy, cz = loc
    cyl(f"{name}_stick", 0.045, height, (cx, cy, cz + height * 0.5), p["icing"], verts=8)
    cyl(f"{name}_disc", radius, 0.11, (cx, cy, cz + height + radius * 0.65), p[color_key], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.025, uv_size=radius * 2.1)


def add_gumdrop_bush(name, loc, p, scale=1.0):
    """Plump frosted gumdrop cluster tucked against the cottage base."""
    cx, cy, cz = loc
    cols = [p["gum_red"], p["gum_mint"], p["gum_gold"], p["gum_sky"]]
    offsets = [(0, 0, 0.24, 0.28), (-0.26, 0.10, 0.18, 0.21), (0.25, -0.08, 0.19, 0.22)]
    for i, (ox, oy, oz, rad) in enumerate(offsets):
        sphere(
            f"{name}_g_{i}",
            rad * scale,
            (cx + ox * scale, cy + oy * scale, cz + oz * scale),
            cols[(hash(name) + i) % 4],
            segs=10,
            rings=7,
            scale=(1.0, 1.0, 1.25),
        )
    sphere(f"{name}_snow", 0.22 * scale, (cx, cy, cz + 0.44 * scale), p["icing"], segs=8, rings=6, scale=(1.1, 1.1, 0.45))


def add_whipped_rosette(name, loc, p, scale=1.0):
    """Plump piped whipped-cream rosette with a cherry/gumdrop on top!"""
    cx, cy, cz = loc
    sphere(f"{name}_r1", 0.22 * scale, (cx, cy, cz), p["icing"], segs=10, rings=6, scale=(1.1, 1.1, 0.55))
    sphere(f"{name}_r2", 0.15 * scale, (cx, cy, cz + 0.12 * scale), p["icing"], segs=10, rings=6, scale=(1.0, 1.0, 0.65))
    sphere(f"{name}_cherry", 0.09 * scale, (cx, cy, cz + 0.24 * scale), p["gum_red"], segs=8, rings=6)


def create_arch_extrusion(name, width, rect_h, depth, loc, rot_z, mat, arched=True, uv_size=1.5):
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
        off = w * 0.5 + 0.21
        box(f"{name}_shL", (0.18, 0.08, h + 0.06), (bx + fx * 0.02 - rx * off, by + fy * 0.02 - ry * off, wz), m_shut, bevel=0.025, rot=(0, 0, rot_z))
        box(f"{name}_shR", (0.18, 0.08, h + 0.06), (bx + fx * 0.02 + rx * off, by + fy * 0.02 + ry * off, wz), m_shut, bevel=0.025, rot=(0, 0, rot_z))
def add_fairy_lights(prefix, start_pt, end_pt, count, p):
    bulbs = [p["bulb_red"], p["bulb_gold"], p["bulb_mint"]]
    sx, sy, sz = start_pt
    ex, ey, ez = end_pt
    for i in range(count):
        t = i / max(1, count - 1)
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        pz = sz + (ez - sz) * t - math.sin(t * math.pi) * 0.10
        sphere(f"{prefix}_blb_{i}", 0.075, (px, py, pz), bulbs[i % 3], segs=8, rings=6)


def add_gumdrop_line(prefix, start_pt, end_pt, count, p, radius=0.11):
    cols = [p["gum_red"], p["gum_mint"], p["gum_gold"], p["gum_sky"]]
    sx, sy, sz = start_pt
    ex, ey, ez = end_pt
    for i in range(count):
        t = i / max(1, count - 1)
        px = sx + (ex - sx) * t
        py = sy + (ey - sy) * t
        pz = sz + (ez - sz) * t
        sphere(f"{prefix}_gd_{i}", radius, (px, py, pz), cols[i % 4], segs=8, rings=6, scale=(1, 1, 1.15))


def add_entrance_steps(prefix, door_x, front_y, base_top_z, rot_z, p):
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


# =====================================================================
# 1. GRAND 2-STORY GINGERBREAD CLOCK-TOWER CHALET
# =====================================================================
def build_tower_chalet():
    clear_scene()
    p = palette()

    # Thick frosted cookie base
    box("main_base", (5.45, 3.85, 0.32), (0.52, -0.08, 0.16), p["choco"], bevel=0.09)
    box("base_frost", (5.30, 3.70, 0.10), (0.52, -0.08, 0.34), p["icing"], bevel=0.04)

    # Flared 1st floor (golden gingerbread) + Jettied 2nd floor (honey biscuit)
    flared_cookie_body("main_body_1", 3.1, 2.7, 1.95, (-0.2, 0, 0.34), p["gb"], flare=1.08)
    flared_cookie_body("main_body_2", 3.35, 2.95, 1.75, (-0.2, 0, 2.28), p["honey"], flare=1.06)

    # Plump piped royal-icing frosting belt between floors
    box("floor_icing", (3.72, 3.30, 0.18), (-0.2, 0, 2.28), p["icing"], bevel=0.07)
    add_fairy_lights("tw_fl", (-1.95, -1.72, 2.16), (1.55, -1.72, 2.16), 9, p)

    # Huge swooping berry-red cookie roof
    gable_fill("gable", 3.55, 3.12, 4.02, 5.75, p["honey"], center=(-0.2, 0))
    swooping_storybook_roof("main_roof", 3.55, 3.12, 4.02, 5.75, p["roof_red"], p["icing"], center=(-0.2, 0), overhang=0.58)
    add_gumdrop_line("tw_rgd", (-0.2, -1.3, 6.08), (-0.2, 1.3, 6.08), 5, p, 0.13)
    # Giant peppermint medallion in gable
    cyl("tw_pm", 0.36, 0.10, (-0.2, -1.62, 4.72), p["peppermint"], verts=18, rot=(math.pi / 2, 0, 0), uv_size=0.75)

    # Cute balcony with candy-cane rail
    box("bal_deck", (2.2, 0.72, 0.15), (-0.2, -1.92, 2.30), p["choco"], bevel=0.05)
    box("bal_rail", (2.2, 0.10, 0.12), (-0.2, -2.22, 2.82), p["candy_cane"], bevel=0.03)
    for bx in (-1.15, -0.52, 0.12, 0.75):
        cyl(f"bal_p_{bx}", 0.05, 0.46, (bx, -2.22, 2.58), p["icing"], verts=8)

    # Whimsical Flared Clock Tower (shifted right & taller so main roof NEVER overlaps clock!)
    flared_cookie_body("tower_body", 1.40, 1.40, 5.45, (2.15, -0.45, 0.34), p["gb"], flare=1.08)
    bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=1.26, radius2=0.08, depth=2.10, location=(2.15, -0.45, 6.80))
    sp = bpy.context.active_object
    sp.name = "tower_spire"
    apply_cube_uv(sp, 1.6)
    sp.data.materials.append(p["roof_mint"])
    add_whipped_rosette("tower_top", (2.15, -0.45, 7.86), p, 1.1)
    # Glowing golden clock face high & clear above the roof eave
    cyl("clock_rim", 0.48, 0.12, (2.15, -1.24, 4.95), p["icing"], verts=18, rot=(math.pi / 2, 0, 0), bevel=0.03)
    cyl("clock_face", 0.36, 0.08, (2.15, -1.30, 4.95), p["window"], verts=18, rot=(math.pi / 2, 0, 0))

    add_arched_cookie_door("door", (-0.2, -1.52, 1.06), 0.0, p["door_red"], p)
    add_entrance_steps("tw", -0.2, -1.92, 0.34, 0.0, p)
    add_hooked_candy_cane("cc_L", (-0.82, -1.76, 0.34), 1.45, math.pi, p, 0.95)
    add_hooked_candy_cane("cc_R", (0.42, -1.76, 0.34), 1.45, 0.0, p, 0.95)
    add_gumdrop_bush("gbush_L", (-1.85, -1.74, 0.34), p, 1.0)

    add_cartoon_window("w1L", (-1.34, -1.48, 1.34), 0.48, 0.56, 0.0, p, True, False)
    add_cartoon_window("w2L", (-0.95, -1.60, 3.12), 0.58, 0.62, 0.0, p, True)
    add_cartoon_window("w2R", (0.55, -1.60, 3.12), 0.58, 0.62, 0.0, p, True)
    add_cartoon_window("wSL", (-1.86, -0.4, 1.34), 0.58, 0.62, -math.pi / 2, p, True)

    # Chunky candy-cane chimney
    box("chimney", (0.54, 0.54, 1.45), (-1.1, 0.65, 5.10), p["candy_cane"], bevel=0.06)
    box("chim_cap", (0.68, 0.68, 0.18), (-1.1, 0.65, 5.86), p["icing"], bevel=0.06)
    export_glb("cottage_tower")


# =====================================================================
# 2. L-SHAPED CHOCOLATE WAFER COURTYARD COTTAGE
# =====================================================================
def build_lshape_cottage():
    clear_scene()
    p = palette()

    box("base_main", (3.8, 2.5, 0.28), (0.0, 0.55, 0.14), p["gb"], bevel=0.06)
    box("base_wing", (2.3, 1.80, 0.28), (-0.75, -1.60, 0.14), p["gb"], bevel=0.06)
    box("patio_slab", (1.50, 1.60, 0.16), (1.15, -1.50, 0.08), p["icing"], bevel=0.04)

    flared_cookie_body("main_body_A", 3.25, 1.95, 2.02, (0.0, 0.55, 0.28), p["choco"], flare=1.07)
    gable_fill("gable_A", 2.1, 3.45, 2.28, 3.72, p["choco"], center=(0.0, 0.55), rot_z=math.pi / 2)
    swooping_storybook_roof("roof_A", 2.1, 3.45, 2.28, 3.72, p["roof_caramel"], p["icing"], center=(0.0, 0.55), rot_z=math.pi / 2, overhang=0.48)

    flared_cookie_body("main_body_B", 1.85, 1.72, 1.98, (-0.75, -1.38, 0.28), p["choco"], flare=1.05)
    gable_fill("gable_B", 1.98, 2.12, 2.28, 3.62, p["choco"], center=(-0.75, -1.25), rot_z=0.0)
    swooping_storybook_roof("roof_B", 1.98, 2.12, 2.28, 3.62, p["roof_caramel"], p["icing"], center=(-0.75, -1.25), rot_z=0.0, overhang=0.46)

    cyl("ls_pm", 0.30, 0.10, (-0.75, -2.36, 2.95), p["peppermint"], verts=18, rot=(math.pi / 2, 0, 0), uv_size=0.65)
    add_fairy_lights("ls_fl", (0.20, -0.58, 2.18), (1.65, -0.58, 2.18), 6, p)
    add_gumdrop_line("ls_gd", (-1.5, -2.38, 2.34), (0.0, -2.38, 2.34), 5, p, 0.10)

    add_arched_cookie_door("door", (0.75, -0.52, 1.02), 0.0, p["door_mint"], p)
    add_entrance_steps("ls", 0.75, -1.88, 0.22, 0.0, p)
    add_hooked_candy_cane("ls_cc", (1.42, -0.95, 0.16), 1.65, 0.0, p, 1.1)
    add_lollipop("ls_lol", (1.62, -1.65, 0.16), 1.15, p, "peppermint", 0.32)
    add_gumdrop_bush("ls_bush", (-1.72, -2.18, 0.28), p, 1.0)

    add_cartoon_window("wFB", (-0.75, -2.32, 1.32), 0.60, 0.62, 0.0, p, True, True, p["door_red"])
    add_cartoon_window("wWR", (0.24, -1.25, 1.32), 0.54, 0.58, math.pi / 2, p, True)
    add_cartoon_window("wBk", (-0.4, 1.62, 1.32), 0.72, 0.64, math.pi, p, True)

    box("chimney", (0.52, 0.52, 1.55), (-0.75, 0.55, 3.85), p["candy_cane"], bevel=0.05)
    box("chim_cap", (0.66, 0.66, 0.16), (-0.75, 0.55, 4.66), p["icing"], bevel=0.05)
    export_glb("cottage_lshape")


# =====================================================================
# 3. WIDE GOLDEN GINGERBREAD BAKERY
# =====================================================================
def build_wide_bakery():
    clear_scene()
    p = palette()

    box("foundation_base", (5.0, 2.9, 0.28), (0, 0, 0.14), p["choco"], bevel=0.08)
    flared_cookie_body("main_body", 4.45, 2.35, 2.02, (0, 0, 0.28), p["honey"], flare=1.06)
    gable_fill("gable", 2.5, 4.70, 2.28, 3.92, p["honey"], center=(0, 0), rot_z=math.pi / 2)
    swooping_storybook_roof("roof", 2.5, 4.70, 2.28, 3.92, p["roof_red"], p["icing"], center=(0, 0), rot_z=math.pi / 2, overhang=0.52)

    add_fairy_lights("bk_fl", (-2.35, -1.45, 2.20), (2.35, -1.45, 2.20), 11, p)
    add_gumdrop_line("bk_rgd", (-2.1, 0, 4.24), (2.1, 0, 4.24), 7, p, 0.13)

    # Two chunky gingerbread dormer windows
    for dx in (-1.15, 1.15):
        box(f"dorm_b_{dx}", (0.88, 0.72, 0.76), (dx, -0.82, 3.05), p["gb"], bevel=0.05)
        swooping_storybook_roof(f"dorm_r_{dx}", 0.88, 0.72, 3.42, 3.92, p["roof_mint"], p["icing"], center=(dx, -0.82), overhang=0.20)
        add_cartoon_window(f"dorm_w_{dx}", (dx, -1.20, 3.02), 0.44, 0.44, 0.0, p, False)

    # Big glowing bakery display window + scalloped candy-cane awning
    add_cartoon_window("bakery_disp", (-0.95, -1.28, 1.28), 1.52, 0.86, 0.0, p, False)
    box("awning", (1.96, 0.76, 0.14), (-0.95, -1.62, 1.98), p["candy_cane"], bevel=0.04, rot=(0.28, 0, 0))
    box("awning_snow", (2.00, 0.78, 0.09), (-0.95, -1.62, 2.06), p["icing"], bevel=0.04, rot=(0.28, 0, 0))

    add_arched_cookie_door("door", (1.15, -1.28, 1.02), 0.0, p["door_mint"], p)
    add_entrance_steps("bk", 1.15, -1.45, 0.28, 0.0, p)
    add_lollipop("bk_lol1", (2.08, -1.55, 0.28), 1.35, p, "peppermint", 0.36)
    add_gumdrop_bush("bk_bush", (-2.15, -1.52, 0.28), p, 1.1)

    box("chimney", (0.54, 0.54, 1.45), (-1.55, 0.45, 3.72), p["candy_cane"], bevel=0.05)
    box("chim_cap", (0.68, 0.68, 0.16), (-1.55, 0.45, 4.48), p["icing"], bevel=0.05)
    export_glb("cottage_wide")


# =====================================================================
# 4. TINY WHIMSICAL ELF GINGERBREAD COTTAGE (Chibi Top-Heavy Fairytale!)
# =====================================================================
def build_tiny_cottage():
    clear_scene()
    p = palette()

    cyl("base_round", 1.72, 0.28, (0, 0, 0.14), p["choco"], verts=20, bevel=0.06)
    flared_cookie_body("main_body", 2.25, 2.15, 1.62, (0, 0, 0.28), p["gb"], flare=1.12, bulge=1.06)
    gable_fill("gable", 2.50, 2.40, 1.88, 3.98, p["gb"])
    swooping_storybook_roof("roof", 2.50, 2.40, 1.88, 3.98, p["roof_mint"], p["icing"], overhang=0.56)

    add_gumdrop_line("tn_rgd", (0, -1.0, 4.30), (0, 1.0, 4.30), 4, p, 0.13)
    add_whipped_rosette("tn_peak", (0, -1.35, 4.18), p, 0.9)

    # Oversized round hobbit cookie door with thick icing ring
    cyl("door_fr", 0.64, 0.16, (0, -1.28, 0.96), p["icing"], verts=20, rot=(math.pi / 2, 0, 0), bevel=0.04)
    cyl("door_lf", 0.50, 0.12, (0, -1.34, 0.96), p["door_red"], verts=20, rot=(math.pi / 2, 0, 0))
    sphere("door_kn", 0.07, (0.22, -1.32, 0.94), p["gold"], segs=8, rings=6)
    add_entrance_steps("tn", 0.0, -1.66, 0.28, 0.0, p)

    cyl("attic_fr", 0.34, 0.14, (0, -1.24, 2.62), p["icing"], verts=16, rot=(math.pi / 2, 0, 0), bevel=0.03)
    cyl("attic_gl", 0.25, 0.10, (0, -1.29, 2.62), p["window"], verts=16, rot=(math.pi / 2, 0, 0))

    add_cartoon_window("wL", (-1.26, 0, 1.12), 0.56, 0.56, -math.pi / 2, p, True)
    add_cartoon_window("wR", (1.26, 0, 1.12), 0.56, 0.56, math.pi / 2, p, True)

    add_hooked_candy_cane("tn_ccL", (-0.95, -1.38, 0.28), 1.25, math.pi, p, 0.95)
    add_gumdrop_bush("tn_bushR", (1.05, -1.32, 0.28), p, 1.05)

    # Crooked whimsical chimney
    box("chimney", (0.46, 0.46, 1.50), (0.64, 0.45, 3.45), p["candy_cane"], bevel=0.05, rot=(0, 0.10, 0))
    box("chim_cap", (0.58, 0.58, 0.15), (0.71, 0.45, 4.22), p["icing"], bevel=0.05, rot=(0, 0.10, 0))
    export_glb("cottage_tiny")


# =====================================================================
# 5. 2-STORY FROSTED MANSARD CANDY VILLA
# =====================================================================
def build_mansard_house():
    clear_scene()
    p = palette()

    box("foundation_base", (4.70, 3.70, 0.30), (-0.25, -0.05, 0.15), p["choco"], bevel=0.08)
    box("foundation_frost", (4.55, 3.55, 0.08), (-0.25, -0.05, 0.32), p["icing"], bevel=0.03)
    flared_cookie_body("main_body", 3.35, 2.65, 2.02, (0, 0.22, 0.30), p["gb"], flare=1.06)

    # Full-width veranda with hooked candy-cane pillars & fairy lights
    box("ver_deck", (3.65, 1.02, 0.18), (0, -1.52, 0.30), p["honey"], bevel=0.05)
    box("ver_roof", (3.85, 1.26, 0.16), (0, -1.52, 2.30), p["roof_red"], bevel=0.05, rot=(0.22, 0, 0))
    box("ver_snow", (3.90, 1.28, 0.11), (0, -1.52, 2.40), p["icing"], bevel=0.05, rot=(0.22, 0, 0))
    add_fairy_lights("ms_fl", (-1.8, -2.14, 2.12), (1.8, -2.14, 2.12), 9, p)
    for px in (-1.62, -0.62, 0.62, 1.62):
        cyl(f"ver_p_{px}", 0.075, 1.92, (px, -1.92, 1.28), p["candy_cane"], verts=12)

    # Plump curved plum-frosted Mansard 2nd story + massive whipped-cream cap
    flared_cookie_body("mansard_body", 3.72, 3.00, 1.42, (0, 0.22, 2.30), p["roof_plum"], flare=0.86, bulge=1.05, bevel=0.14)
    box("mansard_cap", (3.25, 2.55, 0.24), (0, 0.22, 3.76), p["icing"], bevel=0.10)
    # 4 Whipped-cream rosettes on the corners of the mansard cap!
    for rx in (-1.35, 1.35):
        for ry in (-0.90, 1.30):
            add_whipped_rosette(f"ms_ros_{rx}_{ry}", (rx, ry, 3.92), p, 0.95)
    add_gumdrop_line("ms_gd", (-1.0, -0.92, 3.92), (1.0, -0.92, 3.92), 5, p, 0.11)

    for dx in (-0.85, 0.85):
        box(f"mdorm_{dx}", (0.84, 0.62, 0.78), (dx, -1.10, 3.06), p["honey"], bevel=0.04)
        add_cartoon_window(f"mdorm_w_{dx}", (dx, -1.43, 3.06), 0.48, 0.48, 0.0, p, False)

    add_arched_cookie_door("door", (0, -1.16, 1.06), 0.0, p["door_red"], p)
    add_entrance_steps("ms", 0.0, -1.96, 0.32, 0.0, p)
    add_cartoon_window("w1L", (-1.22, -1.16, 1.34), 0.46, 0.60, 0.0, p, True, True, p["door_mint"])
    add_cartoon_window("w1R", (1.22, -1.16, 1.34), 0.46, 0.60, 0.0, p, True, True, p["door_mint"])
    add_cartoon_window("wSL", (-1.78, 0.22, 1.34), 0.60, 0.64, -math.pi / 2, p, True)
    add_cartoon_window("wSR", (1.78, 0.22, 1.34), 0.60, 0.64, math.pi / 2, p, True)

    box("chim_ext", (0.60, 0.68, 4.55), (-1.92, 0.35, 2.28), p["choco"], bevel=0.07)
    box("chim_cap", (0.74, 0.82, 0.18), (-1.92, 0.35, 4.60), p["icing"], bevel=0.06)
    export_glb("cottage_mansard")


# =====================================================================
# 6. ASYMMETRIC ELF GINGERBREAD WORKSHOP
# =====================================================================
def build_elf_workshop():
    clear_scene()
    p = palette()

    box("foundation_base", (4.4, 3.2, 0.28), (0.15, 0, 0.14), p["choco"], bevel=0.08)
    flared_cookie_body("main_body", 2.55, 2.55, 2.22, (-0.55, 0, 0.28), p["gb"], flare=1.08)
    gable_fill("gable", 2.75, 2.75, 2.48, 4.18, p["gb"], center=(-0.55, 0))
    swooping_storybook_roof("roof", 2.75, 2.75, 2.48, 4.18, p["roof_red"], p["icing"], center=(-0.55, 0), overhang=0.52)

    cyl("ws_pm", 0.32, 0.10, (-0.55, -1.42, 3.55), p["peppermint"], verts=18, rot=(math.pi / 2, 0, 0), uv_size=0.68)
    add_gumdrop_line("ws_rgd", (-0.55, -1.0, 4.48), (-0.55, 1.0, 4.48), 4, p, 0.12)

    # Cozy honey-biscuit side annex with glowing skylight
    flared_cookie_body("annex_body", 1.50, 2.20, 1.55, (1.42, 0.1, 0.28), p["honey"], flare=1.06)
    box("annex_roof", (1.85, 2.65, 0.18), (1.48, 0.1, 2.02), p["roof_mint"], bevel=0.05, rot=(0, 0.34, 0))
    box("annex_snow", (1.68, 2.52, 0.11), (1.42, 0.1, 2.14), p["icing"], bevel=0.04, rot=(0, 0.34, 0))
    add_fairy_lights("ws_fl", (0.75, -1.18, 1.68), (2.25, -1.18, 1.68), 6, p)

    box("sky_fr", (0.76, 0.90, 0.14), (1.44, 0.1, 2.14), p["icing"], bevel=0.03, rot=(0, 0.34, 0))
    box("sky_gl", (0.60, 0.72, 0.10), (1.47, 0.1, 2.20), p["window"], bevel=0.0, rot=(0, 0.34, 0))

    add_arched_cookie_door("door", (-0.55, -1.36, 1.02), 0.0, p["door_mint"], p)
    add_entrance_steps("ws", -0.55, -1.60, 0.28, 0.0, p)
    add_hooked_candy_cane("ws_cc", (-1.35, -1.62, 0.28), 1.45, math.pi, p, 1.0)
    add_lollipop("ws_lol", (2.18, -1.25, 0.28), 1.15, p, "peppermint", 0.30)
    add_gumdrop_bush("ws_bush", (0.55, -1.45, 0.28), p, 0.95)

    add_cartoon_window("wML", (-1.94, 0, 1.38), 0.64, 0.66, -math.pi / 2, p, True, True, p["door_red"])
    add_cartoon_window("wAF", (1.42, -1.08, 1.12), 0.72, 0.56, 0.0, p, False)
    add_cartoon_window("wAt", (-0.55, -1.40, 2.95), 0.44, 0.44, 0.0, p, False)

    box("chimney", (0.50, 0.50, 1.40), (-1.15, 0.55, 3.82), p["candy_cane"], bevel=0.05)
    box("chim_cap", (0.64, 0.64, 0.16), (-1.15, 0.55, 4.56), p["icing"], bevel=0.05)
    export_glb("cottage_workshop")


def render_previews():
    # 1. Contact sheet of all 6 houses
    clear_scene()
    models = [
        ("cottage_tower", (-6.2, 3.8, 0)),
        ("cottage_lshape", (0.0, 3.8, 0)),
        ("cottage_wide", (6.4, 3.8, 0)),
        ("cottage_tiny", (-5.6, -3.5, 0)),
        ("cottage_mansard", (0.0, -3.5, 0)),
        ("cottage_workshop", (6.0, -3.5, 0)),
    ]
    for name, loc in models:
        bpy.ops.import_scene.gltf(filepath=os.path.join(OUT_DIR, f"{name}.glb"))
        for obj in bpy.context.selected_objects:
            if obj.parent is None:
                obj.location.x += loc[0]
                obj.location.y += loc[1]
                obj.location.z += loc[2]

    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.samples = 20
    bpy.context.scene.cycles.use_denoising = True
    bpy.context.scene.render.resolution_x = 1024
    bpy.context.scene.render.resolution_y = 576

    bpy.ops.object.camera_add(location=(0, -18.5, 10.5))
    cam = bpy.context.active_object
    cam.rotation_euler = (Vector((0, 0.5, 1.8)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam

    bpy.ops.object.light_add(type="SUN", location=(8, -10, 16))
    bpy.context.active_object.data.energy = 3.8

    world = bpy.data.worlds.new("PreviewWorld")
    bpy.context.scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.08, 0.14, 0.28, 1.0)
    bg.inputs["Strength"].default_value = 1.1

    out_png = os.path.join(OUT_DIR, "cartoon_village_preview.png")
    bpy.context.scene.render.filepath = out_png
    bpy.ops.render.render(write_still=True)
    print(f"PREVIEW: {out_png}")

    # 2. Close-up hero shot of Tower Chalet + Tiny Cottage
    cam.location = (-6.2, -9.8, 3.4)
    cam.rotation_euler = (Vector((-5.8, -3.2, 2.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    hero_png = os.path.join(OUT_DIR, "cartoon_hero_closeup.png")
    bpy.context.scene.render.filepath = hero_png
    bpy.ops.render.render(write_still=True)
    print(f"HERO: {hero_png}")


if __name__ == "__main__":
    generate_cartoon_textures()
    build_tower_chalet()
    build_lshape_cottage()
    build_wide_bakery()
    build_tiny_cottage()
    build_mansard_house()
    build_elf_workshop()
    render_previews()
