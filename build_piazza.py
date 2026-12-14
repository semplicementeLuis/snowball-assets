import math
import os
import bpy
import bmesh

OUT_DIR = os.path.expanduser("~/snowball-assets/out")
TEX_DIR = os.path.expanduser("~/snowball-assets/textures_cartoon")
os.makedirs(OUT_DIR, exist_ok=True)


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name, srgb, rough=0.55, metal=0.0):
    lin = tuple(c ** 2.2 for c in srgb)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = (*lin, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def add_faceted_star(bm, n_points, outer_r, inner_r, base_z, peak_z, rot_offset=0.0):
    v_center = bm.verts.new((0.0, 0.0, peak_z))
    ring = []
    total = n_points * 2
    for i in range(total):
        ang = rot_offset + (i / total) * math.pi * 2.0
        r = outer_r if i % 2 == 0 else inner_r
        ring.append(bm.verts.new((math.cos(ang) * r, math.sin(ang) * r, base_z)))
    for i in range(total):
        bm.faces.new((v_center, ring[i], ring[(i + 1) % total]))


def build_piazza():
    clear_scene()

    # Exact original warm alpine cobblestone PBR material (Voronoi albedo + normal map)
    m_cobble = bpy.data.materials.new("alpine_cobble")
    m_cobble.use_nodes = True
    nt = m_cobble.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value = 0.72

    uv_node = nt.nodes.new("ShaderNodeTexCoord")
    map_node = nt.nodes.new("ShaderNodeMapping")
    map_node.inputs["Scale"].default_value = (4.2, 4.2, 1.0)
    nt.links.new(uv_node.outputs["UV"], map_node.inputs["Vector"])

    t_alb = nt.nodes.new("ShaderNodeTexImage")
    t_alb.image = bpy.data.images.load(os.path.join(TEX_DIR, "alpine_cobble_albedo.png"), check_existing=True)
    nt.links.new(map_node.outputs["Vector"], t_alb.inputs["Vector"])
    nt.links.new(t_alb.outputs["Color"], bsdf.inputs["Base Color"])

    t_nrm = nt.nodes.new("ShaderNodeTexImage")
    n_img = bpy.data.images.load(os.path.join(TEX_DIR, "alpine_cobble_normal.png"), check_existing=True)
    n_img.colorspace_settings.name = "Non-Color"
    t_nrm.image = n_img
    nt.links.new(map_node.outputs["Vector"], t_nrm.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = 0.85
    nt.links.new(t_nrm.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    m_curb = make_mat("curb_warm_stone", (0.62, 0.50, 0.41), 0.74)
    m_snow = make_mat("snow_white", (0.95, 0.97, 1.0), 0.60)

    # Cohesive warm festive star medallion palette
    m_med_outer = make_mat("medallion_warm_biscuit", (0.64, 0.46, 0.31), 0.68)
    m_med_inner = make_mat("medallion_cinnamon", (0.52, 0.34, 0.21), 0.66)
    m_cream = make_mat("medallion_icing_cream", (0.97, 0.95, 0.90), 0.50)
    m_gold_warm = make_mat("star_warm_gold", (0.96, 0.78, 0.34), 0.36, 0.32)
    m_gold_soft = make_mat("star_soft_honey", (0.88, 0.64, 0.25), 0.42, 0.24)

    # ------------------------------------------------------------------
    # 1. SINGLE SEAMLESS CONTINUOUS PAVEMENT MESH:
    #    Circular Piazza (r = 6.22) + Flared South Entrance Road (y = -6.2 .. -15.85)
    #    Exact same height (z = 0.08) + continuous world-space UVs = ZERO seam!
    # ------------------------------------------------------------------
    piazza_r = 6.22
    road_half_w = 1.28
    road_y_end = -15.85
    slab_h = 0.08

    # Angle where road half-width (+flare) intersects the circle on the South (-Y) side
    join_half_w = road_half_w + 0.28
    join_ang_span = math.asin(join_half_w / piazza_r)
    ang_start = -math.pi * 0.5 + join_ang_span
    ang_end = math.pi * 1.5 - join_ang_span

    outline = []
    # Circular piazza arc (CCW from SE join around N to SW join)
    arc_steps = 56
    for i in range(arc_steps + 1):
        t = i / arc_steps
        ang = ang_start + (ang_end - ang_start) * t
        outline.append((math.cos(ang) * piazza_r, math.sin(ang) * piazza_r))

    # Left (West, x < 0) road flare + straight edge down to South end
    join_y = -math.sqrt(piazza_r * piazza_r - join_half_w * join_half_w)
    outline.append((-road_half_w - 0.14, join_y - 0.55))
    outline.append((-road_half_w - 0.04, join_y - 1.20))
    outline.append((-road_half_w, join_y - 2.00))
    outline.append((-road_half_w, road_y_end + 0.35))
    # Gently rounded South end of road
    outline.append((-road_half_w * 0.72, road_y_end + 0.06))
    outline.append((0.0, road_y_end))
    outline.append((road_half_w * 0.72, road_y_end + 0.06))
    outline.append((road_half_w, road_y_end + 0.35))
    # Right (East, x > 0) straight edge + flare back up to SE join
    outline.append((road_half_w, join_y - 2.00))
    outline.append((road_half_w + 0.04, join_y - 1.20))
    outline.append((road_half_w + 0.14, join_y - 0.55))

    bm = bmesh.new()
    bot_verts = [bm.verts.new((x, y, 0.0)) for (x, y) in outline]
    top_verts = [bm.verts.new((x, y, slab_h)) for (x, y) in outline]
    n_pts = len(outline)

    # Top face + side walls
    top_face = bm.faces.new(top_verts)
    for i in range(n_pts):
        ni = (i + 1) % n_pts
        bm.faces.new((bot_verts[i], bot_verts[ni], top_verts[ni], top_verts[i]))

    # Triangulate the concave top n-gon cleanly so Three.js renders zero artifacts
    bmesh.ops.triangulate(bm, faces=[top_face])

    # Continuous world-space UVs across both piazza and street!
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for l in f.loops:
            l[uv_layer].uv = (l.vert.co.x / 12.5 + 0.5, l.vert.co.y / 12.5 + 0.5)

    pave_mesh = bpy.data.meshes.new("piazza_and_road_pavement")
    bm.to_mesh(pave_mesh)
    bm.free()
    pave_obj = bpy.data.objects.new("piazza_and_road_pavement", pave_mesh)
    bpy.context.collection.objects.link(pave_obj)
    pave_obj.data.materials.append(m_cobble)

    # ------------------------------------------------------------------
    # 2. MATCHING 3D BEVELED STONE CURBS (PIAZZA + SOUTH ROAD, NO GAP)
    # ------------------------------------------------------------------
    n_curb = 36
    curb_r = 6.28
    for i in range(n_curb):
        ang = (i / n_curb) * math.pi * 2.0
        cx = math.cos(ang) * curb_r
        cy = math.sin(ang) * curb_r
        if cy < -5.2 and abs(cx) < join_half_w - 0.05:
            continue
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(cx, cy, 0.062), rotation=(0, 0, ang))
        blk = bpy.context.active_object
        blk.name = f"curb_{i}"
        blk.scale = (0.32, 0.98, 0.125)
        bpy.ops.object.transform_apply(scale=True)
        mod = blk.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.034
        mod.segments = 2
        blk.data.materials.append(m_curb)

        if i % 3 == 0:
            bpy.ops.mesh.primitive_uv_sphere_add(
                segments=8, ring_count=5, radius=0.28, location=(cx * 1.035, cy * 1.035, 0.055)
            )
            sn = bpy.context.active_object
            sn.scale = (1.1, 1.45, 0.34)
            sn.rotation_euler = (0, 0, ang)
            bpy.ops.object.transform_apply(scale=True)
            bpy.ops.object.shade_smooth()
            sn.data.materials.append(m_snow)

    curb_len = 0.86
    n_road_curbs = 11
    for side in (-1, 1):
        for i in range(n_road_curbs):
            y = join_y - 0.36 - i * (curb_len + 0.04)
            if y < road_y_end + 0.30:
                continue
            flare = 0.22 * max(0.0, 1.0 - (abs(y) - abs(join_y)) / 1.4)
            x = side * (road_half_w + 0.14 + flare)
            rot_z = side * (-0.18 * max(0.0, 1.0 - (abs(y) - abs(join_y)) / 1.4))
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(x, y, 0.062), rotation=(0, 0, rot_z))
            cb = bpy.context.active_object
            cb.name = f"road_curb_{side}_{i}"
            cb.scale = (0.26, curb_len, 0.125)
            bpy.ops.object.transform_apply(scale=True)
            mod = cb.modifiers.new("Bevel", "BEVEL")
            mod.width = 0.032
            mod.segments = 2
            cb.data.materials.append(m_curb)

            if i % 3 == 1:
                bpy.ops.mesh.primitive_uv_sphere_add(
                    segments=8, ring_count=5, radius=0.22, location=(x + side * 0.18, y, 0.050)
                )
                sn = bpy.context.active_object
                sn.scale = (0.85, 1.6, 0.34)
                bpy.ops.object.transform_apply(scale=True)
                bpy.ops.object.shade_smooth()
                sn.data.materials.append(m_snow)

    # ------------------------------------------------------------------
    # 3. COHESIVE FESTIVE STAR MEDALLION AT CENTER
    # ------------------------------------------------------------------
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=2.02, depth=0.026, location=(0, 0, 0.081))
    obj = bpy.context.active_object
    obj.name = "medallion_outer_stone"
    obj.data.materials.append(m_curb)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.90, depth=0.024, location=(0, 0, 0.086))
    obj = bpy.context.active_object
    obj.name = "medallion_cream_ring"
    obj.data.materials.append(m_cream)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.78, depth=0.024, location=(0, 0, 0.090))
    obj = bpy.context.active_object
    obj.name = "medallion_biscuit_field"
    obj.data.materials.append(m_med_outer)

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1.52, depth=0.020, location=(0, 0, 0.094))
    obj = bpy.context.active_object
    obj.name = "medallion_cinnamon_field"
    obj.data.materials.append(m_med_inner)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=1.90, minor_radius=0.036, major_segments=48, minor_segments=10, location=(0, 0, 0.098)
    )
    rim = bpy.context.active_object
    rim.name = "medallion_gold_rim"
    bpy.ops.object.shade_smooth()
    rim.data.materials.append(m_gold_warm)

    for i in range(8):
        ang = (i / 8.0) * math.pi * 2.0 + math.pi / 8.0
        r = 1.65
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=10, ring_count=6, radius=0.075, location=(math.cos(ang) * r, math.sin(ang) * r, 0.102)
        )
        dot = bpy.context.active_object
        dot.scale = (1.0, 1.0, 0.42)
        bpy.ops.object.transform_apply(scale=True)
        bpy.ops.object.shade_smooth()
        dot.data.materials.append(m_cream)

    bm_s2 = bmesh.new()
    add_faceted_star(bm_s2, 4, outer_r=1.36, inner_r=0.38, base_z=0.102, peak_z=0.132, rot_offset=math.pi / 4.0)
    m_s2 = bpy.data.meshes.new("star_diag_rays")
    bm_s2.to_mesh(m_s2)
    bm_s2.free()
    o_s2 = bpy.data.objects.new("star_diag_rays", m_s2)
    bpy.context.collection.objects.link(o_s2)
    o_s2.data.materials.append(m_gold_soft)

    bm_s1 = bmesh.new()
    add_faceted_star(bm_s1, 4, outer_r=1.68, inner_r=0.44, base_z=0.104, peak_z=0.146, rot_offset=0.0)
    m_s1 = bpy.data.meshes.new("star_main_rays")
    bm_s1.to_mesh(m_s1)
    bm_s1.free()
    o_s1 = bpy.data.objects.new("star_main_rays", m_s1)
    bpy.context.collection.objects.link(o_s1)
    o_s1.data.materials.append(m_gold_warm)

    bm_s3 = bmesh.new()
    add_faceted_star(bm_s3, 8, outer_r=0.82, inner_r=0.32, base_z=0.118, peak_z=0.156, rot_offset=0.0)
    m_s3 = bpy.data.meshes.new("star_inner_cream")
    bm_s3.to_mesh(m_s3)
    bm_s3.free()
    o_s3 = bpy.data.objects.new("star_inner_cream", m_s3)
    bpy.context.collection.objects.link(o_s3)
    o_s3.data.materials.append(m_cream)

    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.26, depth=0.026, location=(0, 0, 0.146))
    hub = bpy.context.active_object
    hub.name = "star_center_hub"
    bpy.ops.object.shade_smooth()
    hub.data.materials.append(m_gold_warm)

    path = os.path.join(OUT_DIR, "piazza_floor.glb")
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_materials="EXPORT",
        export_image_format="AUTO",
    )
    print(f"EXPORTED: {path} ({os.path.getsize(path)} bytes)")


if __name__ == "__main__":
    build_piazza()
