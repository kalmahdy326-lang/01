#!/usr/bin/env python3
"""Render a simple pub storyboard animatic. Requires Pillow and FFmpeg."""
import json
import math
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "scenes/scene_manifest.json"
OUTPUT = ROOT / "output/oh-fuck-him-then-animatic.mp4"
W, H = 1280, 720


def get_font(size, bold=False):
    candidates = (["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"]
                  if bold else
                  ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf"])
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def centered(draw, x, y, text, face, fill):
    box = draw.textbbox((0, 0), text, font=face)
    draw.text((x - (box[2] - box[0]) / 2, y - (box[3] - box[1]) / 2),
              text, font=face, fill=fill)


def character(draw, x, floor, phase, pose, jacket):
    bob = int(math.sin(phase * 6.28) * 3)
    cy = floor - 205 + bob
    skin = (205, 170, 139)
    draw.ellipse((x-42, cy-43, x+42, cy+41), fill=skin, outline=(32,26,24), width=5)
    draw.ellipse((x-18, cy-9, x-10, cy-1), fill=(25,22,20))
    draw.ellipse((x+10, cy-9, x+18, cy-1), fill=(25,22,20))
    draw.arc((x-23, cy+1, x+23, cy+21), 5, 175, fill=(45,30,27), width=4)
    sy = cy + 43
    draw.rounded_rectangle((x-63, sy, x+63, floor-5), radius=20,
                           fill=jacket, outline=(28,24,23), width=5)
    draw.line((x-32, floor-5, x-42, floor+52), fill=(25,24,24), width=17)
    draw.line((x+32, floor-5, x+42, floor+52), fill=(25,24,24), width=17)
    if pose in {"talking", "lecturing", "whispering", "defensive", "asking"}:
        reach = 92 if pose in {"lecturing", "asking"} else 70
        ay = sy + 42
        hy = ay - 25 if pose == "lecturing" else ay + 12
        draw.line((x+46, ay, x+reach, hy), fill=skin, width=18)
        draw.ellipse((x+reach-10, hy-10, x+reach+10, hy+10),
                     fill=skin, outline=(32,26,24), width=3)


def render_scene(scene, index, frame, count):
    im = Image.new("RGB", (W, H), (35,31,30))
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,W,455), fill=(75,47,39))
    for x in range(0, W, 150):
        d.line((x,0,x,455), fill=(88,57,47), width=3)
    d.rectangle((0,455,W,H), fill=(47,39,34))
    d.rectangle((70,105,1210,355), fill=(42,35,32), outline=(143,101,67), width=8)
    for i in range(8):
        x = 105 + i*137
        d.rectangle((x,155,x+78,340), fill=(89,56,43), outline=(166,118,75), width=3)
        d.rectangle((x+12,175,x+66,310), fill=(54,83,68), outline=(30,27,24), width=2)
    for x in (250,640,1030):
        d.ellipse((x-22,32,x+22,76), fill=(244,184,105))
        d.polygon([(x-12,76),(x+12,76),(x+100,265),(x-100,265)], fill=(91,65,45))
    d.rectangle((330,500,950,535), fill=(112,72,48), outline=(28,23,21), width=4)
    d.rectangle((370,535,395,650), fill=(76,48,35))
    d.rectangle((910,535,935,650), fill=(76,48,35))
    for x in (485,795):
        d.rounded_rectangle((x-22,456,x+22,500), radius=5, fill=(188,151,94),
                            outline=(30,25,24), width=3)
    phase = frame / max(count, 1)
    character(d, 475, 490, phase, scene.get("left_pose","talking"), (64,79,91))
    character(d, 805, 490, phase+0.7, scene.get("right_pose","deadpan"), (91,67,57))
    d.rounded_rectangle((55,38,560,118), radius=12, fill=(24,22,22),
                        outline=(194,151,99), width=3)
    d.text((78,54), f"SCENE {index+1:02d}", font=get_font(21,True), fill=(225,187,133))
    d.text((78,82), scene["title"], font=get_font(27,True), fill=(247,239,224))
    # Wrap the visual beat into a maximum of three centred lines.
    words, lines, line = scene["visual_beat"].split(), [], ""
    face = get_font(24)
    for word in words:
        candidate = (line+" "+word).strip()
        if d.textbbox((0,0),candidate,font=face)[2] > 1050 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    d.rounded_rectangle((75,570,1205,690), radius=14, fill=(22,21,21),
                        outline=(130,102,78), width=2)
    for i, line in enumerate(lines[:3]):
        centered(d,640,600+i*32,line,face,(238,229,214))
    return im


def main():
    if not shutil.which("ffmpeg"):
        raise SystemExit("FFmpeg is required but was not found.")
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    fps = int(data.get("fps",12))
    OUTPUT.parent.mkdir(parents=True,exist_ok=True)
    cmd = ["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
           "-s",f"{W}x{H}","-r",str(fps),"-i","-","-an","-c:v","libx264",
           "-preset","veryfast","-pix_fmt","yuv420p","-movflags","+faststart",str(OUTPUT)]
    proc = subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for index, scene in enumerate(data["scenes"]):
            count = max(1,int(float(scene["duration_seconds"])*fps))
            for frame in range(count):
                proc.stdin.write(render_scene(scene,index,frame,count).tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
    status = proc.wait()
    if status:
        raise SystemExit(f"FFmpeg exited with status {status}")
    total = sum(float(s["duration_seconds"]) for s in data["scenes"])
    print(f"Rendered {OUTPUT} ({total:.1f}s at {fps} fps)")


if __name__ == "__main__":
    main()
