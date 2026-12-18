import math
import re
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 720, 1280
FPS = 24
SCENE_DIR = Path("output/scenes")

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()

def hex_rgb(value):
    value = value.lstrip("#")
    try:
        return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))
    except Exception:
        return (139, 92, 246)

def gradient_background(index):
    top = [(18, 20, 48), (35, 16, 55), (12, 42, 58), (55, 22, 35)][index % 4]
    bottom = [(65, 32, 90), (100, 42, 40), (20, 78, 88), (105, 55, 28)][index % 4]
    im = Image.new("RGB", (W, H))
    pix = im.load()
    for y in range(H):
        t = y / H
        col = tuple(int(top[k]*(1-t) + bottom[k]*t) for k in range(3))
        for x in range(W):
            pix[x, y] = col
    return im

def draw_character(draw, x, y, radius, color, name, mood="normal"):
    base = hex_rgb(color)
    # Soft shadow
    draw.ellipse((x-radius+12, y+radius-10, x+radius+18, y+radius+24), fill=(8, 8, 20))
    # Sphere-like body using concentric highlights
    for r in range(radius, 0, -2):
        t = r / radius
        shade = tuple(max(0, min(255, int(base[k] * (0.72 + 0.28*t)))) for k in range(3))
        draw.ellipse((x-r, y-r, x+r, y+r), fill=shade)
    draw.ellipse((x-radius*0.62, y-radius*0.72, x-radius*0.05, y-radius*0.18),
                 fill=tuple(min(255, int(c*1.45+30)) for c in base))
    eye_y = y - radius*0.10
    eye_dx = radius*0.34
    draw.ellipse((x-eye_dx-15, eye_y-18, x-eye_dx+15, eye_y+18), fill="white")
    draw.ellipse((x+eye_dx-15, eye_y-18, x+eye_dx+15, eye_y+18), fill="white")
    pupil_shift = 5 if mood == "suspicious" else 0
    draw.ellipse((x-eye_dx-5+pupil_shift, eye_y-8, x-eye_dx+7+pupil_shift, eye_y+9), fill=(20, 20, 30))
    draw.ellipse((x+eye_dx-5+pupil_shift, eye_y-8, x+eye_dx+7+pupil_shift, eye_y+9), fill=(20, 20, 30))
    if mood == "shocked":
        draw.ellipse((x-13, y+radius*0.27, x+13, y+radius*0.55), fill=(45, 10, 25))
    else:
        draw.arc((x-24, y+radius*0.16, x+24, y+radius*0.52), 5, 175, fill=(35, 10, 25), width=6)
    label_font = font(25, True)
    box = draw.textbbox((0, 0), name, font=label_font)
    draw.rounded_rectangle((x-(box[2]-box[0])/2-15, y+radius+22,
                            x+(box[2]-box[0])/2+15, y+radius+66), radius=16, fill=(10, 10, 25))
    draw.text((x-(box[2]-box[0])/2, y+radius+27), name, font=label_font, fill="white")

def wrap_lines(text, max_chars=27):
    return textwrap.wrap(text, width=max_chars)[:3]

def make_scene(story, idx, scene):
    im = gradient_background(idx)
    draw = ImageDraw.Draw(im)
    # Decorative floating bubbles
    for j in range(12):
        x = (j*97 + idx*53) % W
        y = (j*173 + 80 + idx*37) % H
        r = 8 + (j % 4)*5
        draw.ellipse((x-r, y-r, x+r, y+r), outline=(170, 150, 220), width=2)

    chars = story["characters"]
    c1 = chars[0]
    c2 = chars[1] if len(chars) > 1 else chars[0]
    # Character positions vary to suggest scene action
    positions = [
        ((235, 610), (485, 650)),
        ((185, 650), (520, 590)),
        ((520, 650), (210, 630)),
        ((260, 630), (480, 630)),
        ((360, 650), (520, 690)),
        ((220, 660), (500, 650)),
        ((360, 620), (510, 620))
    ]
    p1, p2 = positions[idx % len(positions)]
    mood1 = "shocked" if any(w in scene["visual"].lower() for w in ["shock", "stare", "reveals"]) else "normal"
    mood2 = "suspicious" if any(w in scene["visual"].lower() for w in ["secret", "steal", "sneak", "runs"]) else "normal"
    draw_character(draw, *p1, 125, c1["color"], c1["name"], mood1)
    draw_character(draw, *p2, 105, c2["color"], c2["name"], mood2)

    # Top episode label
    draw.rounded_rectangle((38, 65, 682, 145), radius=24, fill=(8, 8, 25))
    draw.text((62, 85), "BRAINROT BETRAYALS", font=font(30, True), fill=(255, 220, 95))

    caption = scene.get("caption") or scene["visual"]
    lines = wrap_lines(caption)
    y0 = 970 - (len(lines)-1)*32
    draw.rounded_rectangle((38, y0-28, 682, y0+len(lines)*62+20), radius=28, fill=(8, 8, 25))
    for line_no, line in enumerate(lines):
        draw.text((65, y0+line_no*62), line, font=font(39, True), fill="white",
                  stroke_width=2, stroke_fill=(20, 10, 35))
    draw.text((45, 1190), "FOLLOW FOR THE NEXT TWIST", font=font(22, True), fill=(255, 220, 95))
    return im

def make_srt(story, duration, path):
    sentences = re.split(r'(?<=[.!?])\s+', story["narration"].strip())
    sentences = [s for s in sentences if s]
    if not sentences:
        sentences = [story["narration"]]
    weights = [max(1, len(s)) for s in sentences]
    total = sum(weights)
    cursor = 0.0
    entries = []
    for i, (sentence, weight) in enumerate(zip(sentences, weights), 1):
        start = cursor
        end = duration if i == len(sentences) else cursor + duration * weight / total
        cursor = end
        def stamp(t):
            ms = int(t * 1000)
            h, ms = divmod(ms, 3600000)
            m, ms = divmod(ms, 60000)
            sec, ms = divmod(ms, 1000)
            return f"{h:02}:{m:02}:{sec:02},{ms:03}"
        entries.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{sentence}\n")
    path.write_text("\n".join(entries), encoding="utf-8")

def run(cmd):
    subprocess.run(cmd, check=True)

def render_video(story, audio_path, output_path):
    SCENE_DIR.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Read narration duration
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(audio_path)
    ], text=True)
    duration = float(probe.strip())
    scenes = story["scenes"]
    scene_duration = duration / len(scenes)
    segments = []
    for i, scene in enumerate(scenes):
        image_path = SCENE_DIR / f"scene_{i:02}.png"
        make_scene(story, i, scene).save(image_path)
        seg = SCENE_DIR / f"segment_{i:02}.mp4"
        frames = max(1, math.ceil(scene_duration * FPS))
        vf = (f"scale=900:1600:force_original_aspect_ratio=increase,"
              f"crop=900:1600,zoompan=z='min(zoom+0.0008,1.08)':d={frames}:"
              f"s={W}x{H}:fps={FPS},setsar=1,format=yuv420p")
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(image_path), "-t", f"{scene_duration:.3f}",
             "-vf", vf, "-r", str(FPS), "-an", "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "25", str(seg)])
        segments.append(seg)

    concat_file = SCENE_DIR / "concat.txt"
    concat_file.write_text("".join(f"file '{p.resolve()}'\n" for p in segments), encoding="utf-8")
    silent = SCENE_DIR / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c", "copy", str(silent)])

    srt_path = SCENE_DIR / "captions.srt"
    make_srt(story, duration, srt_path)
    # Use a relative subtitle filename with escaped path separators for FFmpeg.
    subtitle_filter = f"subtitles={srt_path.as_posix()}:force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=3,Shadow=1,Alignment=2,MarginV=150'"
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(audio_path), "-vf", subtitle_filter,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "25", "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
         str(output_path)])
