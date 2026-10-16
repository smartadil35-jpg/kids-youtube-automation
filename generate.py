import math
import asyncio
import subprocess
import os
from PIL import Image, ImageDraw
import edge_tts

WIDTH, HEIGHT = 640, 360
FPS = 12
DURATION = 30

VOICE = "en-US-AriaNeural"
OUTPUT = "kids_cartoon.mp4"
AUDIO = "narration.mp3"

async def make_voice():
    narration = (
        "Hello, friends! Meet Benny the bear and Ruby the rabbit. "
        "Benny loves to play. Ruby loves to explore. "
        "One sunny day, they met in a beautiful green forest. "
        "Benny said, Hello, Ruby! Would you like to play with me? "
        "Ruby smiled and said, Yes! Let us play together. "
        "They jumped, laughed, and shared their happiness. "
        "Benny learned that sharing makes friendship stronger. "
        "Remember, friends are special. Be kind and help each other!"
    )
    communicate = edge_tts.Communicate(narration, VOICE)
    await communicate.save(AUDIO)

def make_frame(t):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#87CEEB")
    d = ImageDraw.Draw(img)

    # Sun and clouds
    d.ellipse((510, 20, 570, 80), fill="#FFD700")
    for x, y in [(60, 55), (300, 70), (430, 45)]:
        d.ellipse((x, y, x+65, y+25), fill="white")
        d.ellipse((x+15, y-12, x+45, y+25), fill="white")

    # Green grass
    d.rectangle((0, 240, WIDTH, HEIGHT), fill="#35B85A")

    # Trees
    for x in [70, 570]:
        d.rectangle((x, 170, x+18, 260), fill="#8B4513")
        d.ellipse((x-25, 125, x+45, 195), fill="#168A45")

    # Benny the bear
    bx = int(205 + 18 * math.sin(t * 2))
    by = 225
    d.ellipse((bx-25, by-60, bx-5, by-40), fill="#8B5A2B")
    d.ellipse((bx+15, by-60, bx+35, by-40), fill="#8B5A2B")
    d.ellipse((bx-28, by-25, bx+38, by+45), fill="#A66A35")
    d.ellipse((bx-35, by-65, bx+40, by-5), fill="#A66A35")
    d.ellipse((bx-22, by-45, bx-12, by-35), fill="black")
    d.ellipse((bx+12, by-45, bx+22, by-35), fill="black")
    d.ellipse((bx-12, by-30, bx+15, by-12), fill="#F5DEB3")
    d.ellipse((bx-3, by-27, bx+6, by-20), fill="black")

    # Ruby the rabbit
    rx = int(420 + 20 * math.sin(t * 2.5))
    ry = int(220 - 10 * abs(math.sin(t * 4)))
    d.ellipse((rx-20, ry-85, rx-5, ry-35), fill="white")
    d.ellipse((rx+5, ry-85, rx+20, ry-35), fill="#FFB6C1")
    d.ellipse((rx-28, ry-15, rx+28, ry+45), fill="white")
    d.ellipse((rx-30, ry-55, rx+30, ry+5), fill="white")
    d.ellipse((rx-17, ry-35, rx-9, ry-27), fill="black")
    d.ellipse((rx+9, ry-35, rx+17, ry-27), fill="black")
    d.ellipse((rx-5, ry-22, rx+5, ry-14), fill="#FF69B4")

    # Title
    d.rounded_rectangle((65, 10, 575, 48), radius=12, fill="white")
    d.text((90, 22), "Benny Bear & Ruby Rabbit", fill="#E63946")

    # Captions
    messages = [
        "A beautiful day in the forest!",
        "Hello, my new friend!",
        "Let's play together!",
        "Sharing makes us happy!",
    ]
    idx = min(int(t // 7.5), 3)
    d.rounded_rectangle((100, 305, 540, 342), radius=10, fill="white")
    d.text((120, 317), messages[idx], fill="#333333")

    return img

def create_video():
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{WIDTH}x{HEIGHT}",
        "-r", str(FPS),
        "-i", "-",
        "-an",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "silent_video.mp4"
    ]

    process = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    try:
        for frame_no in range(FPS * DURATION):
            frame = make_frame(frame_no / FPS)
            process.stdin.write(frame.tobytes())
    finally:
        process.stdin.close()

    if process.wait() != 0:
        raise RuntimeError("Cartoon video creation failed")

def add_audio():
    cmd = [
        "ffmpeg", "-y",
        "-i", "silent_video.mp4",
        "-i", AUDIO,
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "128k",
        "-af", "apad",
        "-shortest",
        OUTPUT
    ]
    subprocess.run(cmd, check=True)
    os.remove("silent_video.mp4")
    print("Cartoon with English narration created successfully!")

if __name__ == "__main__":
    asyncio.run(make_voice())
    create_video()
    add_audio()
