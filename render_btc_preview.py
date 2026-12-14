import math
import os
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.expanduser("~/snowball-assets/out/btc_billboard.glb"))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.resolution_x = 640
scene.render.resolution_y = 480

# World night-blue background
world = bpy.data.worlds.new("W")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.08, 0.18, 1.0)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.9

# Key light from front-top-left
ldata = bpy.data.lights.new("Sun", type="SUN")
ldata.energy = 3.5
lobj = bpy.data.objects.new("Sun", ldata)
bpy.context.collection.objects.link(lobj)
lobj.rotation_euler = (math.radians(55), 0, math.radians(-25))

# Camera looking right at the gable & BTC crest (in Blender coords after glTF import, Z is up, -Y is front)
cdata = bpy.data.cameras.new("Cam")
cobj = bpy.data.objects.new("Cam", cdata)
bpy.context.collection.objects.link(cobj)
cobj.location = (0.0, -4.5, 7.65)
cobj.rotation_euler = (math.radians(90), 0, 0)
scene.camera = cobj

scene.render.filepath = os.path.expanduser("~/snowball-assets/out/btc_crest_preview.png")
bpy.ops.render.render(write_still=True)
print("PREVIEW_RENDERED")
