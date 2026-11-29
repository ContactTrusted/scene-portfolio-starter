"""Recreate the starter's original raster artwork. Development only. Requires Pillow."""

import math
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "public/art"
SAMPLES = ROOT / "review/samples"
ART.mkdir(exist_ok=True, parents=True)
SAMPLES.mkdir(exist_ok=True, parents=True)
rng = random.Random(52)


def save(image, path):
    image.convert("RGB").save(path, "WEBP", quality=88, method=6)


def texture(size, base, grain, filename):
    w, h = size
    coarse = Image.new("L", (max(4, w // 12), max(4, h // 12)))
    coarse.putdata([rng.randrange(256) for _ in range(coarse.width * coarse.height)])
    coarse = coarse.resize(size, Image.Resampling.LANCZOS)
    data = []
    for n, value in enumerate(coarse.getdata()):
        x, y = n % w, n // w
        directional = 8 * math.sin(y / 2 + math.sin(x / 66)) + 7 * math.cos(y / 7) if grain else 0
        variation = (value - 128) / 7 + rng.gauss(0, 12 if grain else 17) + directional
        data.append(tuple(max(0, min(255, round(c + variation))) for c in base))
    img = Image.new("RGB", size)
    img.putdata(data)
    save(img, ART / filename)


def map_art(route_color):
    img = Image.new("RGB", (720, 490), "#ded5ac")
    draw = ImageDraw.Draw(img)
    for x in range(0, 721, 30):
        draw.line([(x, 0), (x, 490)], "#c8c29d")
    for y in range(0, 491, 30):
        draw.line([(0, y), (720, y)], "#c8c29d")
    for i in range(24):
        radius = 10 + i * 15
        points = []
        for j in range(151):
            a = j * math.tau / 150
            r = radius * (1 + .14 * math.cos(a * 3 + i * .06) + .08 * math.sin(a * 5))
            points.append((456 + r * math.cos(a), 221 + .78 * r * math.sin(a)))
        draw.line(points, "#7c8365" if i % 4 == 0 else "#a1a385", width=2)
    route = [(75, 350), (150, 334), (214, 290), (251, 316), (321, 248), (375, 219), (408, 168), (528, 147), (607, 92)]
    draw.line(route, "#f4ebcf", width=15, joint="curve")
    draw.line(route, route_color, width=7, joint="curve")
    for x, y in [route[0], route[4], route[-1]]:
        draw.ellipse((x - 10, y - 10, x + 10, y + 10), fill="#f4ebcf", outline=route_color, width=4)
    draw.rectangle((21, 22, 162, 60), fill="#eddfb8")
    draw.text((32, 33), "NORTH SHORE", fill="#353c30")
    draw.line((30, 453, 111, 453), "#353c30", width=3)
    return img


def coast():
    w, h = 720, 540
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    sky_top, sky_low = (49, 72, 79), (177, 169, 136)
    sea_top, sea_low = (64, 94, 92), (34, 53, 47)
    for y in range(h):
        lo, hi, t = (sky_top, sky_low, y / 270) if y < 270 else (sea_top, sea_low, (y - 270) / 270)
        draw.line((0, y, w, y), tuple(round(a * (1 - t) + b * t) for a, b in zip(lo, hi)))
    draw.ellipse((493, 89, 555, 151), fill="#e9c785")
    for color, level, peak in [("#7f8c78", 273, 179), ("#586956", 286, 202), ("#4c6051", 296, 220)]:
        pts = [(x, level - (level - peak) * max(0, math.cos((x - 142) / 202)) * (.9 + .1 * math.cos(x / 36))) for x in range(0, 482, 5)]
        pts[-1] = (482, level)
        draw.polygon([(0, level), *pts, (482, level + 4), (0, level + 4)], fill=color)
    sand = [(0, 408), (104, 393), (280, 421), (388, 493), (585, 508), (720, 496), (720, 540), (0, 540)]
    draw.polygon(sand, fill="#57604b")
    draw.line(sand[:6], fill="#a7ab83", width=5)
    for j in range(550):
        y = rng.randrange(270, h)
        width = rng.randrange(1, 5 + (y - 260) // 6)
        x = rng.randrange(w)
        if abs(x - 528) < (y - 280) * .57 and rng.random() < .52:
            color = rng.choice(("#b59e6d", "#dbc78d", "#d4af73"))
        else:
            color = rng.choice(("#748677", "#5e766b", "#3f5e55", "#858e70"))
        draw.line((x, y, x + width, y), color, width=1)
    grain = Image.effect_noise((w, h), 14).convert("RGB")
    return Image.blend(img.filter(ImageFilter.GaussianBlur(.35)), grain, .11)


texture((975, 550), (160, 109, 66), False, "cork.webp")
texture((1000, 144), (130, 100, 70), True, "wood.webp")
save(map_art("#a2392e"), ART / "map.webp")
save(map_art("#867657"), SAMPLES / "reference.webp")
save(coast(), ART / "coast.webp")
