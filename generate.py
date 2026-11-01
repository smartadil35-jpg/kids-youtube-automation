import os
import shutil
import subprocess
import asyncio
import random
import json
from pathlib import Path

import edge_tts
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google.auth.transport.requests import Request

OUT = "kids_cartoon.mp4"
SILENT = "silent_video.mp4"
VOICE = "narration.mp3"
BLENDER = "scene.py"

CHARACTERS = [
    ("Teddy Bear", "brown"),
    ("Cute Bunny", "white"),
    ("Baby Elephant", "blue"),
    ("Little Lion", "golden"),
    ("Funny Panda", "black and white"),
    ("Baby Fox", "orange"),
    ("Cute Dinosaur", "green")
]

PLACES = [
    "Magical Rainbow Forest",
    "Candy Land",
    "Underwater Kingdom",
    "Dinosaur Island",
    "Space Adventure",
    "Magical Snow Village",
    "Animal Playground"
]

ADVENTURES = [
    "finds a magical treasure",
    "helps a lost baby animal",
    "discovers a secret rainbow",
    "saves a beautiful garden",
    "finds a mysterious golden key",
    "helps friends cross a river",
    "discovers a magical flying balloon"
]

def create_story():
    character = random.choice(CHARACTERS)
    place = random.choice(PLACES)
    adventure = random.choice(ADVENTURES)

    story = (
        f"Hello little friends! Welcome to {place}! "
        f"Today our {character[0]} goes on an exciting adventure. "
        f"Our little hero {adventure}. "
        "Along the way, new friends come to help. "
        "They work together and solve the problem. "
        "Everyone celebrates with a happy dance! "
        "Remember, kindness and friendship make life magical!"
    )

    return {
        "character": character,
        "place": place,
        "adventure": adventure,
        "story": story,
        "title": f"{place}! A Magical Kids Adventure"
    }

DATA = create_story()
STORY = DATA["story"]

print("NEW STORY:", STORY)
def run(cmd):
    subprocess.run(cmd, check=True)


def make_scene():
    character, color_name = DATA["character"]

    colors = {
        "brown": (0.45, 0.18, 0.06, 1),
        "white": (0.9, 0.9, 0.85, 1),
        "blue": (0.1, 0.5, 0.9, 1),
        "golden": (1.0, 0.65, 0.05, 1),
        "black and white": (0.08, 0.08, 0.08, 1),
        "orange": (1.0, 0.3, 0.02, 1),
        "green": (0.1, 0.6, 0.12, 1)
    }

    code = r'''
import bpy, math, random, os
from mathutils import Vector

random.seed(SEED)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 240
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.abspath("frame_")

def mat(name, color):
    m = bpy.data.materials.new(name)
    m.diffuse_color = color
    return m

def ball(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=24, location=loc
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

def box(name, loc, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = scale
    bpy.ops.object.transform_apply(
        location=False, rotation=False, scale=True
    )
    obj.data.materials.append(material)
    return obj

body_mat = mat("Character", COLOR)
white = mat("White", (1,1,1,1))
black = mat("Black", (0.01,0.01,0.01,1))
ground_mat = mat("Ground", GROUND)
sky_mat = mat("Sky", SKY)
gold = mat("Treasure", (1,0.65,0.02,1))
green = mat("Leaves", (0.04,0.4,0.08,1))

# Environment
box("Ground", (0,0,-0.5), (20,15,1), ground_mat)
box("Sky", (0,4,4), (20,0.2,10), sky_mat)

# Trees
for x in (-6,-4,4,6):
    trunk = mat("Tree Trunk", (0.3,0.12,0.04,1))
    box("Tree Trunk", (x,0,0.6), (0.4,0.4,2), trunk)
    ball("Tree Leaves", (x,0,1.9), (1,0.8,1), green)

# Random decorations
for i in range(12):
    x = random.uniform(-7,7)
    z = random.uniform(0.1,0.8)
    ball("Flower", (x,-0.5,z), (0.15,0.15,0.15), gold)

# Character
body = ball("Hero Body", (-1,0,0.9), (0.65,0.5,0.75), body_mat)
head = ball("Hero Head", (-1,-0.1,1.85), (0.65,0.5,0.58), body_mat)

ball("Left Eye", (-1.23,-0.55,1.95), (0.08,0.06,0.1), black)
ball("Right Eye", (-0.77,-0.55,1.95), (0.08,0.06,0.1), black)
ball("Left Foot", (-1.4,0,0.2), (0.28,0.3,0.2), body_mat)
ball("Right Foot", (-0.6,0,0.2), (0.28,0.3,0.2), body_mat)

# Adventure treasure
treasure = ball("Magic Treasure", (2,-0.2,1.2),
                (0.35,0.35,0.35), gold)

# Floating animation
for frame in range(1,241,12):
    body.location.z = 0.9 + 0.15*math.sin(frame*0.1)
    head.location.z = 1.85 + 0.15*math.sin(frame*0.1)
    treasure.location.z = 1.2 + 0.3*math.sin(frame*0.08)
    treasure.rotation_euler[1] = frame*0.04

    body.keyframe_insert("location", frame=frame)
    head.keyframe_insert("location", frame=frame)
    treasure.keyframe_insert("location", frame=frame)
    treasure.keyframe_insert("rotation_euler", frame=frame)

# Camera
bpy.ops.object.camera_add(location=(0,-12,4))
camera = bpy.context.object
camera.rotation_euler = (
    Vector((0,0,1.5))-camera.location
).to_track_quat("-Z","Y").to_euler()
camera.data.lens = 42
scene.camera = camera

# Lighting
bpy.ops.object.light_add(type="AREA", location=(-3,-5,8))
light = bpy.context.object
light.data.energy = 1800
light.data.shape = "DISK"
light.data.size = 8
light.rotation_euler = (
    Vector((0,0,1))-light.location
).to_track_quat("-Z","Y").to_euler()

scene.frame_set(1)
bpy.ops.render.render(animation=True)
'''

    code = code.replace("SEED", str(random.randint(1,999999)))
    code = code.replace("COLOR", repr(colors[color_name]))
    code = code.replace("GROUND", repr((random.random()*0.15,
                                       0.3+random.random()*0.3,0.1,1)))
    code = code.replace("SKY", repr((0.2,0.5+random.random()*0.3,0.95,1)))

    Path(BLENDER).write_text(code)


def upload_to_youtube():
    credentials = Credentials(
        token=None,
        refresh_token=os.environ["YOUTUBE_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YOUTUBE_CLIENT_ID"],
        client_secret=os.environ["YOUTUBE_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"]
    )

    credentials.refresh(Request())

    youtube = build("youtube", "v3", credentials=credentials)

    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": DATA["title"],
                "description": STORY,
                "tags": ["kids cartoon", "3D animation", "kids adventure"],
                "categoryId": "1"
            },
            "status": {
                "privacyStatus": "private",
                "selfDeclaredMadeForKids": True
            }
        },
        media_body=MediaFileUpload(
            OUT, mimetype="video/mp4", resumable=True
        )
    )

    response = request.execute()
    print("YOUTUBE UPLOAD SUCCESS:", response["id"])


async def main():
    for frame in Path(".").glob("frame_*.png"):
        frame.unlink()

    make_scene()

    run(["blender", "--background", "--python", BLENDER])

    run([
        "ffmpeg", "-y", "-framerate", "12",
        "-i", "frame_%04d.png",
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        SILENT
    ])

    voice = edge_tts.Communicate(
        STORY, "en-US-AnaNeural"
    )
    await voice.save(VOICE)

    run([
        "ffmpeg", "-y", "-i", SILENT, "-i", VOICE,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac",
        "-shortest", OUT
    ])

    upload_to_youtube()
    print("VIDEO GENERATED AND UPLOADED")


if __name__ == "__main__":
    asyncio.run(main())
