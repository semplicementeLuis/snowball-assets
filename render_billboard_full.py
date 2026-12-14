import math
import os
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/snowball-assets/out/btc_billboard.glb"))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 960
scene.render.resolution_y = 640

world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.08, 0.18, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.85

ldata = bpy.data.lights.new("Sun", type="SUN")
ldata.energy = 3.2
lobj = bpy.data.objects.new("Sun", ldata)
bpy.context.collection.objects.link(lobj)
lobj.rotation_euler = (math.radians(52), 0, math.radians(-22))

cdata = bpy.data.cameras.new("Cam")
cdata.lens = 38
cobj = bpy.data.objects.new("Cam", cdata)
bpy.context.collection.objects.link(cobj)
cobj.location = (0.0, -14.5, 4.8)
cobj.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cobj

scene.render.filepath = os.path.expanduser("~/snowball-assets/out/billboard_full_preview.png")
bpy.ops.render.render(write_still=True)
print("FULL_PREVIEW_RENDERED")
