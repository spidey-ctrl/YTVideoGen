import pathlib
import bpy, time
t0 = time.time()
scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 16
prefs = bpy.context.preferences
print('Display/GPU prefs:', getattr(prefs.system, 'gpu_backend', 'N/A'))
bpy.ops.mesh.primitive_cube_add(location=(0,0,1))
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,0))
bpy.ops.object.light_add(type='SUN', location=(4,-4,6))
cam = bpy.data.objects.get('Camera')
cam.location = (4,-5,2.5)
for i in range(5):
    t1 = time.time()
    cam.location.x = 4 - i * 0.2
    scene.render.filepath = str(pathlib.Path(r'c:\Users\Pavan\Documents\anti meth\YTVideoGen\out\look_test\bench') / f'f_{i:02d}.png')
    bpy.ops.render.render(write_still=True)
    print(f'Frame {i} seconds:', round(time.time() - t1, 3))
print('Total 5 frames seconds:', round(time.time() - t0, 3))
