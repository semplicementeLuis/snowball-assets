import math
import os
import bpy

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_tex_mat(name, png_name, roughness=0.40):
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


def sphere(name, r, loc, mat, segs=10, rings=7, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(mat)
    return obj


def cyl(name, r, d, loc, mat, verts=12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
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


# 1. SNOWY HOLLY BUSH WITH RED BERRIES
def build_holly_bush():
    clear_scene()
    m_leaf1 = make_mat("holly_dark", (0.10, 0.44, 0.22), 0.52)
    m_leaf2 = make_mat("holly_light", (0.16, 0.58, 0.28), 0.48)
    m_snow = make_mat("snow", (0.98, 0.99, 1.0), 0.42)
    m_berry = make_mat("berry", (0.92, 0.14, 0.18), 0.22)

    puffs = [
        ((0.0, 0.0, 0.34), 0.44, m_leaf1, (1.15, 1.1, 0.90)),
        ((-0.34, 0.16, 0.26), 0.34, m_leaf2, (1.1, 1.0, 0.85)),
        ((0.36, 0.10, 0.28), 0.36, m_leaf1, (1.05, 1.1, 0.85)),
        ((0.05, -0.32, 0.25), 0.32, m_leaf2, (1.1, 1.0, 0.85)),
        ((-0.14, 0.28, 0.42), 0.28, m_leaf2, (1.0, 1.0, 0.85)),
    ]
    for i, (loc, r, mat, sc) in enumerate(puffs):
        sphere(f"hb_{i}", r, loc, mat, segs=10, rings=7, scale=sc)

    # Pillowy snow caps on top
    sphere("hb_sn1", 0.30, (0.0, 0.02, 0.66), m_snow, segs=9, rings=6, scale=(1.2, 1.1, 0.48))
    sphere("hb_sn2", 0.20, (0.34, 0.10, 0.52), m_snow, segs=8, rings=5, scale=(1.1, 1.0, 0.45))
    sphere("hb_sn3", 0.19, (-0.32, 0.15, 0.48), m_snow, segs=8, rings=5, scale=(1.1, 1.0, 0.45))

    # Bright glossy holly berries
    berries = [
        (0.24, -0.34, 0.38), (0.30, -0.30, 0.34), (0.19, -0.36, 0.33),
        (-0.28, -0.26, 0.35), (-0.22, -0.30, 0.38),
        (0.08, 0.38, 0.44), (-0.04, 0.40, 0.40),
    ]
    for i, bloc in enumerate(berries):
        sphere(f"hb_ber_{i}", 0.055, bloc, m_berry, segs=7, rings=5)

    export_glb("holly_bush")


# 2. CANDY LOLLIPOP & GUMDROP CLUSTER
def build_candy_cluster():
    clear_scene()
    m_pm = make_tex_mat("pm", "peppermint_albedo", 0.24)
    m_icing = make_mat("icing", (0.99, 0.98, 1.0), 0.35)
    m_red = make_mat("g_red", (0.94, 0.16, 0.22), 0.22)
    m_mint = make_mat("g_mint", (0.16, 0.78, 0.50), 0.22)
    m_gold = make_mat("g_gold", (1.0, 0.82, 0.18), 0.22)

    sphere("cc_snow", 0.52, (0, 0, 0.06), m_icing, segs=10, rings=6, scale=(1.1, 1.0, 0.28))
    sphere("cc_g1", 0.24, (-0.22, 0.10, 0.24), m_red, segs=9, rings=6, scale=(1, 1, 1.25))
    sphere("cc_g2", 0.20, (0.24, -0.08, 0.20), m_mint, segs=9, rings=6, scale=(1, 1, 1.25))
    sphere("cc_g3", 0.18, (0.04, 0.24, 0.18), m_gold, segs=9, rings=6, scale=(1, 1, 1.25))

    # Tall peppermint lollipop
    cyl("cc_st1", 0.035, 1.05, (0.0, -0.05, 0.52), m_icing, verts=8, rot=(0.08, -0.10, 0))
    cyl("cc_dc1", 0.28, 0.09, (-0.06, -0.09, 1.15), m_pm, verts=16, rot=(math.pi / 2, 0, 0.2))

    # Shorter lollipop tilted opposite
    cyl("cc_st2", 0.03, 0.72, (0.26, 0.12, 0.36), m_icing, verts=8, rot=(-0.06, 0.18, 0))
    cyl("cc_dc2", 0.20, 0.08, (0.34, 0.14, 0.80), m_pm, verts=14, rot=(math.pi / 2, 0, -0.4))

    export_glb("candy_cluster")


# 3. GROUND PATHWAY SNOW LANTERN
def build_snow_lantern():
    clear_scene()
    m_choco = make_mat("choco", (0.24, 0.12, 0.06), 0.60)
    m_icing = make_mat("icing", (0.99, 0.98, 1.0), 0.36)
    m_gold = make_mat("gold", (1.0, 0.80, 0.22), 0.24, metallic=0.75)
    m_glow = make_mat("glow", (1.0, 0.84, 0.36), 0.18, emission=3.2)

    cyl("sl_base", 0.24, 0.22, (0, 0, 0.11), m_choco, verts=8)
    cyl("sl_glass", 0.17, 0.34, (0, 0, 0.38), m_glow, verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.28, radius2=0.04, depth=0.22, location=(0, 0, 0.65))
    bpy.context.active_object.data.materials.append(m_choco)
    sphere("sl_snow", 0.20, (0, 0, 0.72), m_icing, segs=8, rings=5, scale=(1, 1, 0.5))
    sphere("sl_top", 0.055, (0, 0, 0.82), m_gold, segs=7, rings=5)

    export_glb("snow_lantern")


if __name__ == "__main__":
    build_holly_bush()
    build_candy_cluster()
    build_snow_lantern()
