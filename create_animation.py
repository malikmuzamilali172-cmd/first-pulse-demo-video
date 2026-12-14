"""Create a 10-second cinematic product animation in Blender.

Run with Blender 4.2+ / 5.x:
    blender --background --python create_animation.py

Writes product_reveal.blend and product_reveal.mp4 beside this script.
"""
import bpy
import math
from mathutils import Vector
from pathlib import Path

OUT = Path(__file__).resolve().parent
# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.cameras, bpy.data.lights):
    pass
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 240
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'HIGH'
scene.render.filepath = str(OUT / 'product_reveal.mp4')
scene.world.color = (0.025, 0.035, 0.06)
scene.view_settings.view_transform = 'AgX'

# helpers
def principled(name, color, metallic=0.0, roughness=0.3, transmission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value = (*color, 1)
    bs.inputs['Metallic'].default_value = metallic
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Transmission'].default_value = transmission
    return m

def smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons: p.use_smooth = True
    return obj

def bevel(obj, width, segments=4):
    mod = obj.modifiers.new('Soft machined edges', 'BEVEL')
    mod.width, mod.segments = width, segments
    obj.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    return obj

# Dark seamless studio ground and round plinth
floor_mat = principled('Midnight blue lacquer', (0.012, 0.022, 0.042), 0.48, 0.24)
gold = principled('Brushed champagne titanium', (0.72, 0.39, 0.12), 0.82, 0.22)
black = principled('Obsidian ceramic', (0.012, 0.018, 0.024), 0.62, 0.19)
cream = principled('Warm ivory enamel', (0.83, 0.72, 0.53), 0.28, 0.22)

bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.08))
floor = bpy.context.object; floor.name='Infinite dark studio'; floor.data.materials.append(floor_mat)
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=2.2, depth=0.22, location=(0,0,0.05))
plinth = smooth(bpy.context.object); plinth.name='Rotating display plinth'; plinth.data.materials.append(black); bevel(plinth,0.07,6)
# Inlay ring
bpy.ops.mesh.primitive_torus_add(major_radius=1.95, minor_radius=0.018, major_segments=128, minor_segments=12, location=(0,0,0.17))
ring=smooth(bpy.context.object); ring.name='Fine gold inlay'; ring.data.materials.append(gold)

# Hero object: sculptural luxury fragrance bottle
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,1.32))
bottle=bpy.context.object; bottle.name='Sculpted obsidian fragrance bottle'; bottle.dimensions=(1.48,0.72,1.95)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
bottle.data.materials.append(black); bevel(bottle,0.23,10); smooth(bottle)
# Gold shoulder band
bpy.ops.mesh.primitive_cube_add(size=1, location=(0,0,2.18))
band=bpy.context.object; band.name='Precision gold neck band'; band.dimensions=(0.89,0.76,0.16)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); band.data.materials.append(gold); bevel(band,0.055,5)
# Cap
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.39, depth=0.5, location=(0,0,2.49))
cap=smooth(bpy.context.object); cap.name='Faceted metal stopper'; cap.data.materials.append(gold); bevel(cap,0.07,6)
# Cap crown
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.32, depth=0.07, location=(0,0,2.775))
crown=smooth(bpy.context.object); crown.data.materials.append(cream); bevel(crown,0.025,4)
# Front inset label plate, facing camera at y=-
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -0.369, 1.28))
label=bpy.context.object; label.name='Ivory inset label'; label.dimensions=(0.92,0.035,0.74)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); label.data.materials.append(cream); bevel(label,0.045,5)
# Text label
text=bpy.data.curves.new('AUREL · parfum', 'FONT'); text.body='A U R E L'; text.align_x='CENTER'; text.align_y='CENTER'; text.size=0.19; text.extrude=0.0015
text_obj=bpy.data.objects.new('AUREL wordmark',text); bpy.context.collection.objects.link(text_obj); text_obj.location=(0,-0.394,1.35); text_obj.rotation_euler=(math.pi/2,0,0); text_obj.data.materials.append(black)
sub=bpy.data.curves.new('EAU DE PARFUM', 'FONT'); sub.body='EAU  DE  PARFUM'; sub.align_x='CENTER'; sub.align_y='CENTER'; sub.size=0.065; sub.extrude=0.001
sub_obj=bpy.data.objects.new('Small label typography',sub); bpy.context.collection.objects.link(sub_obj); sub_obj.location=(0,-0.395,1.12); sub_obj.rotation_euler=(math.pi/2,0,0); sub_obj.data.materials.append(black)

# Gentle floating metallic dust motes in the lighting
for i in range(32):
    a=i*2.399
    r=1.45+0.48*math.sin(i*1.7)
    z=0.55+(i%8)*0.39
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.018+(i%3)*0.009, location=(r*math.cos(a),r*math.sin(a),z))
    mote=smooth(bpy.context.object); mote.name=f'Floating gold particle {i+1:02d}'; mote.data.materials.append(gold)
    mote.location.z += 0.045
    mote.keyframe_insert(data_path='location',frame=1)
    mote.location.z -= 0.09
    mote.keyframe_insert(data_path='location',frame=240)

# Camera: slow elegant orbit, subtly pushing in
bpy.ops.object.camera_add(location=(4.6,-8.2,3.35))
cam=bpy.context.object; cam.name='Cinematic orbit camera'; scene.camera=cam
cam.data.lens=55

def aim(obj, point): obj.rotation_euler=(Vector(point)-obj.location).to_track_quat('-Z','Y').to_euler()
aim(cam,(0,0,1.52))
cam.keyframe_insert(data_path='location',frame=1); cam.keyframe_insert(data_path='rotation_euler',frame=1)
cam.location=(3.05,-8.65,3.0); aim(cam,(0,0,1.5)); cam.keyframe_insert(data_path='location',frame=240); cam.keyframe_insert(data_path='rotation_euler',frame=240)
# plinth and hero rotate very slowly for product turntable
for obj in (plinth, ring, bottle, band, cap, crown, label, text_obj, sub_obj):
    # Keep all product pieces coordinated by parenting to a turntable empty
    pass
bpy.ops.object.empty_add(type='PLAIN_AXES', location=(0,0,0.16)); turn=bpy.context.object; turn.name='Product turntable motion'
for obj in (bottle,band,cap,crown,label,text_obj,sub_obj):
    obj.parent=turn
turn.rotation_euler.z=math.radians(-7); turn.keyframe_insert(data_path='rotation_euler',frame=1)
turn.rotation_euler.z=math.radians(7); turn.keyframe_insert(data_path='rotation_euler',frame=240)
# Animated softbox lights

def area(name, loc, power, color, size, target=(0,0,1.4), shape='DISK', size_y=None):
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape=shape; l.data.size=size
    if shape=='RECTANGLE' and size_y: l.data.size_y=size_y
    aim(l,target); return l
area('Warm vertical key softbox',(-3.8,-4.0,5.3),850,(1.0,0.78,0.52),3.4,'',) if False else None
area('Warm vertical key softbox',(-3.8,-4.0,5.3),850,(1.0,0.78,0.52),3.4)
area('Cool edge strip',(3.2,1.2,4.2),1100,(0.32,0.62,1.0),2.2)
area('Tall white reflection card',(2.5,-3.0,2.8),500,(0.78,0.88,1.0),1.2,shape='RECTANGLE',size_y=4.0)
area('Top halo',(0.0,1.2,6.0),1000,(1.0,0.53,0.22),3.0)
area('Front fill',(-0.5,-4.0,1.7),95,(1.0,0.86,0.68),2.0)
# Focus and depth of field
cam.data.dof.use_dof=True
focus=bpy.data.objects.new('Focus on bottle label',None); bpy.context.collection.objects.link(focus); focus.location=(0,0,1.35)
cam.data.dof.focus_object=focus; cam.data.dof.aperture_fstop=5.6
# Slight slow ease throughout
for obj in scene.objects:
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation='BEZIER'
# Render setup and save native project
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'product_reveal.blend'))
bpy.ops.render.render(animation=True)
