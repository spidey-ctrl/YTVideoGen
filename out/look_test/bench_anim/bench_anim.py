import pathlib
import bpy, time
t0 = time.time()
scene = bpy.context.scene
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 8
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.compression = 0
scene.frame_start = 1
scene.frame_end = 10
scene.render.filepath = str(pathlib.Path(r'c:\Users\Pavan\Documents\anti meth\YTVideoGen\out\look_test\bench_anim') / 'frame_')
bpy.ops.mesh.primitive_cube_add(location=(0,0,1))
cube = bpy.context.active_object
cube.keyframe_insert(data_path='rotation_euler', frame=1)
cube.rotation_euler.z = 1.57
cube.keyframe_insert(data_path='rotation_euler', frame=10)
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,0))
bpy.ops.object.light_add(type='SUN', location=(4,-4,6))
cam = bpy.data.objects.get('Camera')
cam.location = (4,-5,2.5)
t1 = time.time()
bpy.ops.render.render(animation=True)
print('Anim 10 frames seconds:', round(time.time() - t1, 3), 'Total:', round(time.time() - t0, 3))
