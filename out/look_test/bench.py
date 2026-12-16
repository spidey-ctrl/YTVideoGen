import bpy, time
t0 = time.time()
scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.engine = 'BLENDER_EEVEE'
print('Engine:', scene.render.engine)
prefs = bpy.context.preferences.addons.get('cycles')
bpy.ops.mesh.primitive_cube_add(location=(0,0,1))
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,0))
bpy.ops.object.light_add(type='SUN', location=(4,-4,6))
cam = bpy.data.objects.get('Camera')
cam.location = (4,-5,2.5)
scene.render.filepath = r'out/look_test/blender_bench.png'
bpy.ops.render.render(write_still=True)
print('Render seconds:', round(time.time() - t0, 3))
