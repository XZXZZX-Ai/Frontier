"""Draw subtitle-timed shorts and mux their approved instrumental tracks."""
import importlib
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageFont

if __package__:
    from .check import FPS, MEDIA, MUSIC, STUDIO, captions, probe, read
else:
    from check import FPS, MEDIA, MUSIC, STUDIO, captions, probe, read

OUT = MEDIA
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
GROUPS = {
    'worlds': 'genie predict weather', 'science': 'fold dolphin', 'learning': 'vision',
    'story': 'coffee mind', 'labs': 'auto', 'people': 'brass tube', 'future': 'infra'
}
modules = {k: m for m, items in GROUPS.items() for k in items.split()}


def font(n):
    return ImageFont.truetype(FONT, n, index=2)


label = font(23)


def overlay(text, name):
    canvas = Image.new('RGBA', (1280, 720))
    d = ImageDraw.Draw(canvas)
    for y in range(574, 720):
        d.line((0, y, 1280, y), fill=(4, 8, 21, int(216*min((y-574)/80, 1)**1.4)))
    d.rounded_rectangle((32, 21, 204+label.getlength(name), 69), radius=14, fill=(5,13,28,202))
    d.polygon([(51, 35), (51, 55), (68, 45)], fill='#ffdf53')
    d.text((79, 43), 'Frontier', font=label, fill='#ffda55', anchor='lm')
    d.text((180, 43), name, font=label, fill='white', anchor='lm')
    f = font(43)
    while f.getlength(text) > 1180:
        f = font(f.size-1)
    d.text((640, 646), text, font=f, fill='white', anchor='mm',
           stroke_width=2, stroke_fill='#080f1d')
    return canvas.crop((0, 0, 1280, 78)), canvas.crop((0, 574, 1280, 720))


def render(key):
    module = modules[key]
    draw = importlib.import_module('.'+module if __package__ else module, __package__).draw
    lines, times, count = captions(key)
    name = read(STUDIO/'titles.json')[key]
    layers = [overlay(line, name) for line in lines]
    music = MUSIC/f'{key}.m4a'
    if not music.is_file():
        raise FileNotFoundError(music)

    out = OUT/f'{key}.mp4'
    OUT.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=OUT) as folder:
        temp = Path(folder)/out.name
        args = [
            'ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo',
            '-pix_fmt', 'rgb24', '-s', '1280x720', '-r', str(FPS), '-i', 'pipe:0',
            '-i', music, '-map', '0:v:0', '-map', '1:a:0',
            '-pix_fmt', 'yuv420p', '-c:v', 'libx264', '-threads', '2',
            '-preset', 'veryfast', '-crf', '26', '-g', str(2*FPS),
            '-c:a', 'copy', '-movflags', '+faststart', temp
        ]
        idx = 0
        with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
            for n in range(count):
                t = n/FPS
                # Hold the first and last captions through the opening and closing frames.
                while idx < len(lines)-1 and t >= times[idx+1]:
                    idx += 1
                scene = idx//2
                start = 0 if scene == 0 else times[2*scene]
                end = times[2*scene+2]
                im = Image.new('RGB', (1280, 720), '#0b162b')
                draw(im, key, scene, min(1, (t-start)/(end-start)), t)
                top, bot = layers[idx]
                im.paste(top, (0, 0), top)
                im.paste(bot, (0, 574), bot)
                proc.stdin.write(im.tobytes())
        if proc.returncode:
            raise RuntimeError(f'Video encoding failed: {key}')
        probe(temp, count/FPS, count, music)
        temp.replace(out)
    print(key, round(count/FPS, 2), 's', out.stat().st_size, flush=True)


if __name__ == '__main__':
    for key in sys.argv[1:] or modules:
        render(key)
