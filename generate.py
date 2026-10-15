import math
import subprocess
from PIL import Image, ImageDraw

WIDTH, HEIGHT = 640, 360
FPS = 12
DURATION = 10

def make_frame(t):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#87CEEB")
    d = ImageDraw.Draw(img)

    # Sun
    d.ellipse((500, 25, 565, 90), fill="#FFD700")

    # Green hills
    d.ellipse((-100, 190, 350, 470), fill="#48C774")
    d.ellipse((230, 170, 700, 450), fill="#32A852")

    # Clouds
    for x, y in [(80, 60), (300, 85)]:
        d.ellipse((x, y, x+55, y+25), fill="white")
        d.ellipse((x+15, y-12, x+45, y+22), fill="white")

    # Bouncing colourful ball
    x = int(320 + 180 * math.sin(t * 1.5))
    y = int(255 - 45 * abs(math.sin(t * 3)))
    d.ellipse((x-25, y-25, x+25, y+25), fill="#FF4B6E")
    d.arc((x-25, y-25, x+25, y+25), 70, 250, fill="white", width=4)

    # Title
    d.rounded_rectangle((100, 15, 400, 50), radius=12, fill="white")
    d.text((120, 25), "Happy Cartoon World!", fill="#FF4B6E")

    # Little house
    d.rectangle((60, 225, 130, 290), fill="#FFD166")
    d.polygon([(45, 230), (95, 185), (145, 230)], fill="#E63946")
    d.rectangle((85, 255, 105, 290), fill="#8B4513")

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

print("Cartoon video created successfully!")
