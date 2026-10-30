import os
import shutil
import subprocess
import asyncio
from pathlib import Path

import edge_tts

OUT = "kids_cartoon.mp4"
SILENT = "silent_video.mp4"
VOICE = "narration.mp3"
BLENDER = "scene.py"

STORY = (
    "Hello, little friends! Welcome to Rainbow Forest! "
    "Benny the Bear and Ruby the Bunny are best friends. "
    "Today they discover a magical golden star. "
    "They help each other and dance happily together. "
    "Remember, kindness and friendship make life magical!"
)

def run(cmd):
    subprocess.run(cmd, check=True)

def make_scene():
    code = r'''
import bpy, math, os
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = (
    "BLENDER_EEVEE_NEXT"
    if "BLENDER_EEVEE_NEXT" in
    bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items.keys()
    else "BLENDER_EEVEE"
)
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 120
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.abspath("frame_")

def material(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    return m

brown = material("Bear Brown", (0.48, 0.22, 0.08))
cream = material("Muzzle", (0.95, 0.72, 0.45))
white = material("Bunny White", (0.95, 0.94, 0.88))
pink = material("Pink Ears", (1.0, 0.25, 0.42))
black = material("Eyes", (0.015, 0.01, 0.02))
green = material("Grass", (0.08, 0.42, 0.12))
blue = material("Sky", (0.25, 0.62, 0.95))
yellow = material("Magic Gold", (1.0, 0.7, 0.02))
red = material("Rainbow Red", (0.9, 0.04, 0.08))
orange = material("Rainbow Orange", (1.0, 0.3, 0.02))
purple = material("Rainbow Purple", (0.4, 0.05, 0.8))

def sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=24, ring_count=16, location=loc
    )
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o

def cube(name, loc, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    o.data.materials.append(mat)
    return o

# Forest background
cube("Green Meadow", (0, 0, -0.4), (20, 15, 0.5), green)
cube("Blue Sky", (0, 4, 4), (20, 0.2, 10), blue)

# Puffy clouds
for x in (-4, 0, 4):
    for dx, dz, size in ((-0.4, 0, 0.5), (0, 0.2, 0.65),
                         (0.45, 0, 0.45)):
        sphere("Cloud", (x+dx, 2.5, 4+dz),
               (size, 0.15, size*0.6), white)

# Trees
trunk = material("Tree Trunk", (0.25, 0.09, 0.03))
leaves = material("Tree Leaves", (0.04, 0.32, 0.08))

for x in (-6, -4.8, 4.8, 6):
    cube("Tree Trunk", (x, 0, 0.6), (0.35, 0.4, 2), trunk)
    sphere("Tree Top", (x, 0, 1.9), (0.9, 0.7, 1), leaves)

# Rainbow
for radius, mat in ((2.0, red), (1.7, orange), (1.4, yellow),
                    (1.1, green), (0.8, purple)):
    for i in range(41):
        a = math.pi * i / 40
        sphere("Rainbow", (3 + radius*math.cos(a), 0.7,
                           0.8 + radius*math.sin(a)),
               (0.09, 0.09, 0.09), mat)

# Benny the bear
bear_body = sphere("Benny Body", (-2, 0, 0.8),
                   (0.6, 0.45, 0.7), brown)
bear_head = sphere("Benny Head", (-2, -0.05, 1.65),
                   (0.62, 0.5, 0.58), brown)

sphere("Bear Ear", (-2.45, 0, 2.12), (0.2, 0.18, 0.22), brown)
sphere("Bear Ear", (-1.55, 0, 2.12), (0.2, 0.18, 0.22), brown)
sphere("Bear Muzzle", (-2, -0.49, 1.48), (0.3, 0.13, 0.2), cream)
sphere("Bear Nose", (-2, -0.61, 1.57), (0.08, 0.05, 0.06), black)
sphere("Bear Eye", (-2.22, -0.48, 1.78), (0.05, 0.04, 0.07), black)
sphere("Bear Eye", (-1.78, -0.48, 1.78), (0.05, 0.04, 0.07), black)

for x in (-2.35, -1.65):
    sphere("Bear Foot", (x, 0, 0.18), (0.25, 0.3, 0.18), brown)

for x in (-2.65, -1.35):
    sphere("Bear Arm", (x, 0, 0.85), (0.2, 0.22, 0.4), brown)

# Ruby the bunny
bunny_body = sphere("Ruby Body", (0, 0, 0.75),
                    (0.45, 0.38, 0.55), white)
bunny_head = sphere("Ruby Head", (0, -0.05, 1.55),
                    (0.5, 0.42, 0.48), white)

sphere("Bunny Ear", (-0.2, 0, 2.15), (0.14, 0.13, 0.48), white)
sphere("Bunny Ear", (0.2, 0, 2.15), (0.14, 0.13, 0.48), white)
sphere("Inner Ear", (-0.2, -0.13, 2.15), (0.07, 0.04, 0.34), pink)
sphere("Inner Ear", (0.2, -0.13, 2.15), (0.07, 0.04, 0.34), pink)
sphere("Bunny Nose", (0, -0.45, 1.48), (0.06, 0.04, 0.06), pink)
sphere("Bunny Eye", (-0.18, -0.4, 1.7), (0.05, 0.04, 0.07), black)
sphere("Bunny Eye", (0.18, -0.4, 1.7), (0.05, 0.04, 0.07), black)

for x in (-0.25, 0.25):
    sphere("Bunny Foot", (x, 0, 0.18), (0.2, 0.27, 0.15), white)

# Magic star
star = sphere("Magic Star", (2, -0.2, 1.5),
              (0.25, 0.2, 0.25), yellow)

# Character animation
for obj, offset in ((bear_body, 0), (bear_head, 0),
                    (bunny_body, 8), (bunny_head, 8)):
    base = obj.location.z
    for frame in range(1, 121, 12):
        obj.location.z = base + (0.15 if (frame//12) % 2 else 0)
        obj.keyframe_insert(data_path="location", frame=frame)

for frame in range(1, 121, 4):
    star.location.z = 1.5 + 0.15*math.sin(frame*0.12)
    star.rotation_euler[1] = frame*0.025
    star.keyframe_insert(data_path="location", frame=frame)
    star.keyframe_insert(data_path="rotation_euler", frame=frame)

# Camera
bpy.ops.object.camera_add(location=(0, -12, 4))
camera = bpy.context.object
camera.rotation_euler = (
    Vector((0, 0, 1.5)) - camera.location
).to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 42
scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-3, -5, 8))
light = bpy.context.object
light.data.energy = 1500
light.data.shape = "DISK"
light.data.size = 7
light.rotation_euler = (
    Vector((0, 0, 1)) - light.location
).to_track_quat("-Z", "Y").to_euler()

scene.frame_set(1)
bpy.ops.render.render(animation=True)
'''

    code = "import os\n" + code
    Path(BLENDER).write_text(code)


async def main():
    if not shutil.which("blender") or not shutil.which("ffmpeg"):
        raise RuntimeError("Blender or FFmpeg is missing. Check upload.yml.")

    # Remove old frames
    for frame in Path(".").glob("frame_*.png"):
        frame.unlink()

    make_scene()

    # Render PNG frames using Blender
    run(["blender", "--background", "--python", BLENDER])

    # Convert PNG frames into silent MP4
    run([
        "ffmpeg", "-y",
        "-framerate", "12",
        "-i", "frame_%04d.png",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        SILENT
    ])

    # Generate English narration
    voice = edge_tts.Communicate(
        STORY,
        "en-US-AnaNeural",
        rate="-10%",
        pitch="+2Hz"
    )
    await voice.save(VOICE)

    # Merge video and narration
    run([
        "ffmpeg", "-y",
        "-i", SILENT,
        "-i", VOICE,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-shortest",
        OUT
    ])

    print("VIDEO READY:", OUT)


if __name__ == "__main__":
    asyncio.run(main())
