import asyncio
import math
import os
import random
import subprocess
import wave
import struct
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import edge_tts
from story_agents import StoryPipeline

W, H = 1280, 720
FPS = 12
SCENE_SECONDS = 15
OUT = Path("kids_fast_cartoon.mp4")

PALETTES = [
    ((95, 190, 245), (255, 220, 125), (76, 180, 105)),
    ((110, 205, 245), (255, 185, 115), (65, 165, 105)),
    ((115, 185, 245), (255, 220, 140), (80, 175, 120)),
    ((125, 205, 245), (250, 190, 135), (75, 170, 105)),
    ((105, 190, 240), (255, 215, 125), (75, 180, 115)),
    ((105, 195, 245), (255, 225, 145), (80, 185, 110)),
]

def font(size):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf",
    ]
    for name in candidates:
        if Path(name).exists():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()

def draw_scene(index, scene, hero, setting, seed):
    random.seed(seed + index)
    sky, sun, grass = PALETTES[index % len(PALETTES)]
    img = Image.new("RGB", (W, H), sky)
    d = ImageDraw.Draw(img)
    # soft clouds, sun and layered hills
    d.ellipse((930, 55, 1100, 225), fill=sun)
    for x, y in [(130, 105), (390, 155), (760, 95), (1080, 270)]:
        d.ellipse((x, y, x+130, y+48), fill=(245, 250, 255))
        d.ellipse((x+35, y-22, x+105, y+55), fill=(245, 250, 255))
    d.ellipse((-180, 390, 700, 900), fill=(105, 205, 125))
    d.ellipse((420, 380, 1450, 930), fill=grass)
    d.rectangle((0, 570, W, H), fill=grass)
    # decorative trees
    for x, y in [(95, 410), (1080, 405), (880, 465)]:
        d.rectangle((x-13, y+45, x+13, y+145), fill=(130, 78, 42))
        d.ellipse((x-65, y-35, x+65, y+95), fill=(45, 155, 85))
        d.ellipse((x-43, y-70, x+45, y+55), fill=(65, 180, 95))
    # hero: friendly original storybook animal mascot
    cx, cy = 520, 430
    body = (205, 135, 85) if hero in ("Teddy Bear", "Little Lion") else (245, 245, 235)
    if hero == "Baby Elephant":
        body = (120, 175, 220)
    elif hero == "Little Lion":
        body = (245, 175, 55)
    elif hero == "Baby Panda":
        body = (245, 245, 240)
    # ears, body and head
    d.ellipse((cx-150, cy-40, cx+150, cy+235), fill=body, outline=(80, 65, 55), width=7)
    d.ellipse((cx-135, cy-180, cx-35, cy-70), fill=body, outline=(80,65,55), width=6)
    d.ellipse((cx+35, cy-180, cx+135, cy-70), fill=body, outline=(80,65,55), width=6)
    d.ellipse((cx-145, cy-220, cx+145, cy+60), fill=body, outline=(80,65,55), width=7)
    # muzzle, eyes and smile
    d.ellipse((cx-65, cy-105, cx+65, cy-25), fill=(255, 225, 195))
    d.ellipse((cx-75, cy-135, cx-35, cy-85), fill=(35, 35, 45))
    d.ellipse((cx+35, cy-135, cx+75, cy-85), fill=(35, 35, 45))
    d.ellipse((cx-13, cy-78, cx+13, cy-58), fill=(55, 45, 45))
    d.arc((cx-45, cy-70, cx+45, cy-5), 5, 175, fill=(90, 45, 45), width=6)
    # friend character
    fx, fy = 875, 485
    d.ellipse((fx-80, fy-30, fx+80, fy+115), fill=(255, 205, 95), outline=(90,70,50), width=5)
    d.ellipse((fx-75, fy-150, fx+75, fy-5), fill=(255, 205, 95), outline=(90,70,50), width=5)
    d.ellipse((fx-38, fy-105, fx-18, fy-80), fill=(30,30,35))
    d.ellipse((fx+18, fy-105, fx+38, fy-80), fill=(30,30,35))
    # scene prop changes by beat
    if index == 1:
        d.rounded_rectangle((690, 515, 800, 590), radius=18, fill=(245, 190, 45), outline=(120,80,20), width=5)
        d.ellipse((725, 475, 765, 525), fill=(255,245,160))
    elif index == 2:
        d.arc((690, 450, 1010, 680), 180, 350, fill=(50,145,230), width=28)
        for px in range(720, 980, 65):
            d.ellipse((px, 585-random.randint(0,25), px+20, 605), fill=(255,255,255))
    elif index >= 3:
        for px, py in [(735,520),(820,560),(950,510),(1030,570)]:
            d.ellipse((px,py,px+24,py+24), fill=(255,90,125))
            d.ellipse((px+10,py-10,px+34,py+14), fill=(255,90,125))
    # readable scene title and caption
    title_font = font(38)
    small_font = font(25)
    d.rounded_rectangle((35, 28, 1245, 122), radius=28, fill=(255,255,255), outline=(255,255,255), width=3)
    d.text((65, 47), scene["name"], font=title_font, fill=(35,65,105))
    caption = scene["visual"]
    if len(caption) > 78:
        caption = caption[:75] + "..."
    d.rounded_rectangle((40, 625, 1240, 690), radius=20, fill=(255,255,255))
    d.text((65, 642), caption, font=small_font, fill=(35,65,105))
    path = Path(f"fast_scene_{index+1}.png")
    img.save(path, optimize=True)
    return path

def run(args):
    subprocess.run(args, check=True)

def make_music(path, seconds=60, rate=22050):
    notes = [523.25, 659.25, 783.99, 659.25, 587.33, 698.46, 880.0, 698.46]
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        frames = bytearray()
        for i in range(seconds * rate):
            t = i / rate
            freq = notes[int(t * 2) % len(notes)]
            env = min(1.0, (t % .5) * 10, (.5 - (t % .5)) * 10)
            sample = int(1500 * max(0, env) * math.sin(2 * math.pi * freq * t))
            frames.extend(struct.pack("<h", sample))
        wav.writeframes(frames)

async def main():
    package = StoryPipeline().run()
    brief = package.brief
    print("FAST STORY:", package.title)
    print("SAFETY:", package.safety, "QUALITY:", package.quality)
    seed = sum(ord(c) for c in package.title)
    for i, scene in enumerate(package.scenes):
        draw_scene(i, scene, brief["hero"], brief["setting"], seed)

    # Extend the short story with scene-linked narration to approximately one minute.
    narration = (
        f"Hello, little friends! Welcome to our colorful story. "
        f"Today, {brief['hero']} visits the beautiful {brief['setting']}. "
        f"At first, our little hero sees a friend who needs help. "
        f"Our hero walks closer, gives a friendly wave, and listens carefully. "
        f"Together they think of a clever and gentle way to solve the problem. "
        f"They work as a team, help one another, and never give up. "
        f"Soon the problem is solved and all the friends are smiling. "
        f"They celebrate with a happy dance under the bright sunshine. "
        f"Our {brief['hero']} learns about {brief['lesson']}. "
        f"When we share, listen, and help, even a small act can make a big difference. "
        f"Our friends promise to be kind tomorrow and every day after that. "
        f"Thank you for joining this adventure. Keep smiling, keep learning, and keep helping. Bye!"
    )
    await edge_tts.Communicate(narration, "en-US-AnaNeural").save("fast_narration.mp3")
    make_music("fast_music.wav", 60)

    # Turn each illustrated scene into a short, gently animated 720p clip.
    clips = []
    for i in range(1, 5):
        clip = f"fast_clip_{i}.mp4"
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-loop", "1", "-framerate", str(FPS), "-i", f"fast_scene_{i}.png",
            "-t", str(SCENE_SECONDS),
            "-vf", f"scale=1280:720,zoompan=z='min(zoom+0.0007,1.07)':d={SCENE_SECONDS*FPS}:s=1280x720:fps={FPS},format=yuv420p",
            "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
            clip
        ])
        clips.append(clip)

    Path("fast_concat.txt").write_text("".join(f"file '{c}'\n" for c in clips))
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0",
         "-i", "fast_concat.txt", "-c", "copy", "fast_silent.mp4"])
    run([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
        "-i", "fast_silent.mp4", "-i", "fast_narration.mp3", "-i", "fast_music.wav",
        "-filter_complex", "[2:a]volume=0.08[m];[1:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]",
        "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac",
        "-shortest", "-movflags", "+faststart", str(OUT)
    ])
    if not OUT.exists() or OUT.stat().st_size < 100_000:
        raise RuntimeError("Fast video output missing or unexpectedly small")
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                            "-of", "default=noprint_wrappers=1:nokey=1", str(OUT)],
                           check=True, capture_output=True, text=True)
    duration = float(probe.stdout.strip())
    print(f"FAST VIDEO READY: {OUT} | duration={duration:.1f}s | size={OUT.stat().st_size}")
    # Simple high-contrast thumbnail from the first illustrated scene.
    Image.open("fast_scene_1.png").save("kids_fast_thumbnail.png")

if __name__ == "__main__":
    asyncio.run(main())
