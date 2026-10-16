import math
import subprocess
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 640, 360
FPS = 12
DURATION = 30

def make_frame(t):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#87CEEB")
    d = ImageDraw.Draw(img)

    # Sun
    d.ellipse((510, 20, 570, 80), fill="#FFD700")

    # Clouds
    for x, y in [(60, 55), (300, 70), (430, 45)]:
        d.ellipse((x, y, x+65, y+25), fill="white")
        d.ellipse((x+15, y-12, x+45, y+25), fill="white")

    # Grass
    d.rectangle((0, 240, WIDTH, HEIGHT), fill="#35B85A")

    # Trees
    for x in [70, 570]:
        d.rectangle((x, 170, x+18, 260), fill="#8B4513")
        d.ellipse((x-25, 125, x+45, 195), fill="#168A45")

    # Bear movement
    bx = int(210 + 25 * math.sin(t * 2))
    by = 225

    # Bear ears
    d.ellipse((bx-25, by-60, bx-5, by-40), fill="#8B5A2B")
    d.ellipse((bx+15, by-60, bx+35, by-40), fill="#8B5A2B")

    # Bear body and head
    d.ellipse((bx-28, by-25, bx+38, by+45), fill="#A66A35")
    d.ellipse((bx-35, by-65, bx+40, by-5), fill="#A66A35")

    # Bear face
    d.ellipse((bx-22, by-45, bx-12, by-35), fill="black")
    d.ellipse((bx+12, by-45, bx+22, by-35), fill="black")
    d.ellipse((bx-12, by-30, bx+15, by-12), fill="#F5DEB3")
    d.ellipse((bx-3, by-27, bx+6, by-20), fill="black")

    # Rabbit movement
    rx = int(420 + 30 * math.sin(t * 2.5))
    ry = int(220 - 12 * abs(math.sin(t * 4)))

    # Rabbit ears
    d.ellipse((rx-20, ry-85, rx-5, ry-35), fill="white")
    d.ellipse((rx+5, ry-85, rx+20, ry-35), fill="#FFB6C1")

    # Rabbit body and head
    d.ellipse((rx-28, ry-15, rx+28, ry+45), fill="white")
    d.ellipse((rx-30, ry-55, rx+30, ry+5), fill="white")

    # Rabbit face
    d.ellipse((rx-17, ry-35, rx-9, ry-27), fill="black")
    d.ellipse((rx+9, ry-35, rx+17, ry-27), fill="black")
    d.ellipse((rx-5, ry-22, rx+5, ry-14), fill="#FF69B4")

    # Story title
    d.rounded_rectangle((100, 12, 450, 48), radius=12, fill="white")
    d.text((120, 22), "Benny Bear & Ruby Rabbit!", fill="#E63946")

    # Story message
    if t < 10:
        message = "Hello, my new friend!"
    elif t < 20:
        message = "Let's play together!"
    else:
        message = "Friends are special!"

    d.rounded_rectangle((120, 300, 520, 340), radius=12, fill="white")
    d.text((145, 313), message, fill="#333333")

    return img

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
    "kids_cartoon.mp4"
]

process = subprocess.Popen(cmd, stdin=subprocess.PIPE)

try:
    for frame_no in range(FPS * DURATION):
        frame = make_frame(frame_no / FPS)
        process.stdin.write(frame.tobytes())
finally:
    process.stdin.close()

if process.wait() != 0:
    raise RuntimeError("Video creation failed")

print("Animal cartoon story created successfully!")
