import math
import bpy


def add_poly_spline(curve_data, pts):
    sp = curve_data.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for i, (x, y) in enumerate(pts):
        sp.points[i].co = (x, y, 0.0, 1.0)
    sp.use_cyclic_u = True


def arc_pts(cx, cy, rx, ry, a0, a1, steps=20):
    return [
        (cx + math.cos(a0 + (a1 - a0) * (i / steps)) * rx,
         cy + math.sin(a0 + (a1 - a0) * (i / steps)) * ry)
        for i in range(steps + 1)
    ]


def build_iconic_btc_b(name, loc, scale, m_white):
    """Build ONE single-contour manifold 3D iconic Bitcoin ₿ symbol (zero overlap, clockwise +14 deg tilt)."""
    cx, cy, cz = loc

    cd = bpy.data.curves.new(f"{name}_curve", type="CURVE")
    cd.dimensions = "2D"
    cd.fill_mode = "BOTH"
    cd.extrude = 0.042
    cd.bevel_depth = 0.012
    cd.bevel_resolution = 3

    # Twin bar X positions & half-width integrated seamlessly into the single outer contour!
    b1x, b2x, hw = -0.115, 0.045, 0.044

    outer = []
    # Bottom-left serif -> left spine -> top-left serif
    outer += [(-0.33, -0.45), (-0.33, -0.34), (-0.23, -0.34)]
    outer += [(-0.23, 0.34), (-0.33, 0.34), (-0.33, 0.45)]

    # Top edge integrating twin vertical bars seamlessly (NO overlap!)
    outer += [
        (b1x - hw, 0.45), (b1x - hw, 0.61), (b1x + hw, 0.61), (b1x + hw, 0.45),
        (b2x - hw, 0.45), (b2x - hw, 0.61), (b2x + hw, 0.61), (b2x + hw, 0.45),
    ]

    # Upper bowl outer curve (center (0.09, 0.235), rx=0.225, ry=0.215)
    outer += arc_pts(0.09, 0.235, 0.225, 0.215, math.pi * 0.5, -math.pi * 0.42, 22)
    # Crisp waist notch
    outer += [(0.17, 0.02)]
    # Lower bowl outer curve (wider! center (0.10, -0.215), rx=0.265, ry=0.235)
    outer += arc_pts(0.10, -0.215, 0.265, 0.235, math.pi * 0.42, -math.pi * 0.5, 24)

    # Bottom edge integrating twin vertical bars seamlessly (right to left)
    outer += [
        (b2x + hw, -0.45), (b2x + hw, -0.61), (b2x - hw, -0.61), (b2x - hw, -0.45),
        (b1x + hw, -0.45), (b1x + hw, -0.61), (b1x - hw, -0.61), (b1x - hw, -0.45),
    ]

    add_poly_spline(cd, outer)

    # Upper inner D-shaped cutout
    hole_top = [(-0.075, 0.33), (-0.075, 0.09), (0.04, 0.09)]
    hole_top += arc_pts(0.04, 0.21, 0.135, 0.12, -math.pi * 0.5, math.pi * 0.5, 18)
    add_poly_spline(cd, hole_top)

    # Lower inner D-shaped cutout
    hole_bot = [(-0.075, -0.065), (-0.075, -0.335), (0.06, -0.335)]
    hole_bot += arc_pts(0.06, -0.20, 0.165, 0.135, -math.pi * 0.5, math.pi * 0.5, 18)
    add_poly_spline(cd, hole_bot)

    b_obj = bpy.data.objects.new(name, cd)
    bpy.context.collection.objects.link(b_obj)
    b_obj.data.materials.append(m_white)

    bpy.ops.object.select_all(action="DESELECT")
    b_obj.select_set(True)
    bpy.context.view_layer.objects.active = b_obj
    bpy.ops.object.convert(target="MESH")

    b_obj.scale = (scale, scale, scale)
    # +14 deg around Y tilts the front (-Y facing) B clockwise (leaning right), matching official BTC logo!
    b_obj.rotation_euler = (math.pi * 0.5, math.radians(14.0), 0.0)
    b_obj.location = (cx, cy, cz)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    return b_obj
