from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
SOURCE_IMAGE = ROOT / "images" / "05-全国运输一张网.png"
OUT = ROOT / "assets" / "generated" / "transport05"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (64, 232, 255, 255)
CYAN_SOFT = (112, 243, 255, 210)
BLUE = (34, 130, 238, 255)
DEEP = (3, 19, 46, 255)
GREEN = (96, 238, 152, 255)
GOLD = (255, 204, 74, 255)
ORANGE = (255, 143, 56, 255)
RED = (255, 94, 72, 255)
WHITE = (232, 250, 255, 255)
MUTED = (143, 194, 232, 255)


def rgba(color: tuple[int, int, int, int] | tuple[int, int, int], alpha: int | None = None):
    if len(color) == 4:
        r, g, b, a = color
    else:
        r, g, b = color
        a = 255
    return (r, g, b, a if alpha is None else alpha)


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            pass
    return ImageFont.load_default()


def glow_composite(base: Image.Image, layer: Image.Image, blur: int = 10, opacity: float = 0.72) -> None:
    glow = layer.filter(ImageFilter.GaussianBlur(blur))
    if opacity != 1:
        alpha = glow.getchannel("A").point(lambda p: int(p * opacity))
        glow.putalpha(alpha)
    base.alpha_composite(glow)
    base.alpha_composite(layer)


def line_with_glow(
    img: Image.Image,
    pts: list[tuple[float, float]],
    color: tuple[int, int, int, int] = CYAN,
    width: int = 5,
    blur: int = 8,
) -> None:
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(pts, fill=color, width=width, joint="curve")
    glow_composite(img, layer, blur=blur, opacity=0.68)


def draw_icon_ring(img: Image.Image, accent: tuple[int, int, int, int] = CYAN) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((24, 24, 232, 232), outline=rgba(accent, 150), width=3)
    ld.ellipse((38, 38, 218, 218), outline=(207, 248, 255, 86), width=2)
    ld.arc((18, 18, 238, 238), 205, 320, fill=rgba(accent, 190), width=5)
    ld.arc((18, 18, 238, 238), 18, 135, fill=rgba(accent, 135), width=5)
    glow_composite(img, layer, blur=10, opacity=0.75)
    d.ellipse((55, 55, 201, 201), fill=(5, 42, 85, 98), outline=rgba(accent, 128), width=2)
    return d


def save_icon(name: str, label: str, drawer, accent: tuple[int, int, int, int] = CYAN) -> dict:
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    drawer(img, accent)
    path = ICON_DIR / name
    img.save(path)
    return {
        "name": label,
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "size": [256, 256],
        "transparent": True,
        "type": "icon-png",
    }


def draw_truck(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((65, 101, 143, 153), 8, fill=(24, 118, 209, 188), outline=rgba(accent, 230), width=4)
    d.polygon([(143, 113), (176, 113), (194, 135), (194, 153), (143, 153)], fill=(8, 67, 148, 205), outline=rgba(accent, 230))
    d.rectangle((155, 122, 176, 137), fill=(140, 233, 255, 116), outline=rgba(accent, 205))
    d.line((82, 118, 128, 118), fill=(204, 247, 255, 205), width=4)
    for x in (94, 169):
        d.ellipse((x - 15, 143, x + 15, 173), fill=(3, 21, 46, 255), outline=rgba(GOLD, 235), width=4)
        d.ellipse((x - 5, 153, x + 5, 163), fill=rgba(accent, 220))


def draw_empty_truck(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((65, 100, 145, 153), 8, fill=(20, 88, 160, 72), outline=rgba(accent, 230), width=4)
    d.line((80, 117, 128, 117), fill=rgba(accent, 178), width=3)
    d.line((80, 134, 128, 134), fill=rgba(accent, 126), width=3)
    d.polygon([(145, 113), (177, 113), (194, 134), (194, 153), (145, 153)], fill=(8, 67, 148, 112), outline=rgba(accent, 230))
    d.rectangle((157, 122, 176, 137), fill=(140, 233, 255, 70), outline=rgba(accent, 185))
    for x in (94, 169):
        d.ellipse((x - 14, 144, x + 14, 172), fill=(3, 21, 46, 255), outline=rgba(GREEN, 230), width=4)


def draw_cube(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    top = [(128, 68), (182, 96), (128, 124), (74, 96)]
    left = [(74, 96), (128, 124), (128, 184), (74, 155)]
    right = [(182, 96), (128, 124), (128, 184), (182, 155)]
    d.polygon(top, fill=(80, 205, 255, 82), outline=rgba(accent, 230))
    d.polygon(left, fill=(30, 112, 207, 130), outline=rgba(accent, 215))
    d.polygon(right, fill=(9, 71, 158, 160), outline=rgba(accent, 215))
    d.line((128, 124, 128, 184), fill=rgba(accent, 168), width=3)
    d.arc((100, 103, 158, 161), 25, 322, fill=rgba(GOLD, 230), width=5)
    d.line((156, 103, 170, 103, 166, 117), fill=rgba(GOLD, 230), width=5, joint="curve")


def draw_clock(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    d.ellipse((76, 70, 180, 174), fill=(13, 61, 128, 180), outline=rgba(accent, 238), width=6)
    for a in range(0, 360, 30):
        r = math.radians(a)
        x1, y1 = 128 + math.cos(r) * 41, 122 + math.sin(r) * 41
        x2, y2 = 128 + math.cos(r) * 48, 122 + math.sin(r) * 48
        d.line((x1, y1, x2, y2), fill=rgba(WHITE, 215), width=3)
    d.line((128, 122, 128, 87), fill=rgba(WHITE, 238), width=5)
    d.line((128, 122, 157, 134), fill=rgba(GOLD, 238), width=5)
    d.ellipse((120, 114, 136, 130), fill=rgba(accent, 255))


def draw_snow(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    cx, cy, r = 128, 123, 53
    for a in range(0, 180, 30):
        rad = math.radians(a)
        x, y = math.cos(rad) * r, math.sin(rad) * r
        d.line((cx - x, cy - y, cx + x, cy + y), fill=rgba(CYAN_SOFT, 245), width=6)
    for a in range(0, 360, 60):
        rad = math.radians(a)
        ex, ey = cx + math.cos(rad) * 40, cy + math.sin(rad) * 40
        for delta in (-34, 34):
            br = math.radians(a + 180 + delta)
            d.line((ex, ey, ex + math.cos(br) * 16, ey + math.sin(br) * 16), fill=rgba(CYAN_SOFT, 235), width=4)
    d.ellipse((120, 115, 136, 131), fill=rgba(WHITE, 255))


def draw_shield(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    pts = [(128, 64), (179, 83), (172, 135), (128, 184), (84, 135), (77, 83)]
    d.polygon(pts, fill=(18, 92, 116, 166), outline=rgba(accent, 235))
    d.line(pts + [pts[0]], fill=rgba(accent, 235), width=5, joint="curve")
    d.line((104, 126, 123, 146, 155, 106), fill=rgba(WHITE, 255), width=8, joint="curve")


def draw_warning(img: Image.Image, accent=ORANGE) -> None:
    d = draw_icon_ring(img, accent)
    d.polygon([(128, 69), (184, 174), (72, 174)], fill=(150, 54, 15, 145), outline=rgba(accent, 255))
    d.line((128, 104, 128, 139), fill=rgba(WHITE, 255), width=8)
    d.ellipse((123, 151, 133, 161), fill=rgba(WHITE, 255))


def draw_route_break(img: Image.Image, accent=RED) -> None:
    d = draw_icon_ring(img, accent)
    pts = [(68, 152), (96, 104), (123, 132), (155, 90), (190, 118)]
    line_with_glow(img, pts[:3], rgba(RED, 235), 6)
    line_with_glow(img, pts[3:], rgba(RED, 235), 6)
    d.line((118, 86, 139, 168), fill=rgba(GOLD, 255), width=6)
    for x, y in pts:
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(5, 31, 66, 255), outline=rgba(WHITE, 235), width=3)


def draw_temp_alert(img: Image.Image, accent=RED) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((109, 63, 146, 151), 16, fill=(20, 82, 132, 150), outline=rgba(CYAN, 225), width=5)
    d.ellipse((98, 132, 158, 192), fill=rgba(RED, 180), outline=rgba(RED, 255), width=5)
    d.rectangle((123, 84, 132, 145), fill=rgba(RED, 255))
    d.line((153, 92, 180, 92), fill=rgba(GOLD, 235), width=5)
    d.line((153, 114, 172, 114), fill=rgba(GOLD, 200), width=4)


def draw_delay(img: Image.Image, accent=GOLD) -> None:
    d = draw_icon_ring(img, accent)
    d.ellipse((80, 76, 176, 172), fill=(74, 46, 13, 120), outline=rgba(accent, 245), width=6)
    d.arc((70, 66, 186, 182), 210, 330, fill=rgba(RED, 235), width=6)
    d.line((128, 124, 128, 91), fill=rgba(WHITE, 245), width=5)
    d.line((128, 124, 156, 124), fill=rgba(WHITE, 245), width=5)
    d.text((91, 180), "ETA", fill=rgba(GOLD, 255), font=font(24, True))


def draw_node_hub(img: Image.Image, accent=GOLD) -> None:
    d = draw_icon_ring(img, accent)
    for r, alpha in [(62, 70), (45, 100), (28, 150)]:
        d.ellipse((128 - r, 123 - r, 128 + r, 123 + r), outline=rgba(accent, alpha), width=3)
    d.ellipse((100, 95, 156, 151), fill=(255, 160, 30, 160), outline=rgba(WHITE, 245), width=5)
    d.ellipse((116, 111, 140, 135), fill=rgba(GOLD, 255))
    for a in range(0, 360, 45):
        rad = math.radians(a)
        d.line((128, 123, 128 + math.cos(rad) * 58, 123 + math.sin(rad) * 58), fill=rgba(accent, 92), width=2)


def draw_node_yard(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((76, 120, 180, 172), 6, fill=(16, 94, 180, 135), outline=rgba(accent, 230), width=4)
    for x in (92, 125, 158):
        d.rectangle((x, 87, x + 17, 120), fill=(36, 158, 230, 150), outline=rgba(accent, 210), width=3)
    d.polygon([(70, 120), (128, 72), (186, 120)], fill=(57, 173, 245, 58), outline=rgba(accent, 178))
    d.line((86, 145, 170, 145), fill=rgba(WHITE, 200), width=3)


def draw_weather_level(img: Image.Image, accent=GREEN) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((77, 86, 180, 166), 9, fill=(11, 56, 107, 170), outline=rgba(accent, 235), width=4)
    d.text((110, 101), "高" if accent == RED else ("中" if accent == GOLD else "低"), fill=rgba(accent, 255), font=font(44, True))
    d.line((94, 176, 162, 176), fill=rgba(accent, 200), width=5)


def draw_signal(img: Image.Image, accent=GREEN) -> None:
    d = draw_icon_ring(img, accent)
    d.rounded_rectangle((84, 82, 172, 174), 12, fill=(13, 65, 116, 150), outline=rgba(accent, 230), width=4)
    for i, h in enumerate((26, 42, 60)):
        x = 101 + i * 24
        d.rounded_rectangle((x, 150 - h, x + 12, 150), 4, fill=rgba(accent, 210), outline=rgba(WHITE, 120), width=1)
    d.arc((95, 68, 161, 134), 220, 320, fill=rgba(CYAN, 210), width=5)
    d.arc((80, 53, 176, 149), 220, 320, fill=rgba(CYAN, 125), width=4)


def draw_background_page() -> dict:
    w, h = 1672, 941
    img = Image.new("RGBA", (w, h), (0, 8, 22, 255))
    px = img.load()
    for y in range(h):
        for x in range(w):
            dx = (x - w * 0.5) / w
            dy = (y - h * 0.38) / h
            glow = max(0, 1 - math.sqrt(dx * dx * 5.4 + dy * dy * 6.8))
            top = max(0, 1 - y / h)
            px[x, y] = (
                int(0 + glow * 7),
                int(10 + glow * 28 + top * 10),
                int(28 + glow * 64 + top * 15),
                255,
            )
    d = ImageDraw.Draw(img, "RGBA")
    random.seed(5023)
    points = [(random.randint(0, w), random.randint(0, h)) for _ in range(170)]
    for x, y in points:
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(31, 130, 255, random.randint(42, 116)))
    for i, (x1, y1) in enumerate(points):
        for x2, y2 in points[i + 1 : i + 6]:
            dist = math.hypot(x1 - x2, y1 - y2)
            if dist < 185:
                d.line((x1, y1, x2, y2), fill=(20, 132, 242, int(38 * (1 - dist / 185))), width=1)
    for x in range(0, w, 58):
        d.line((x, 0, x, h), fill=(38, 171, 255, 17), width=1)
    for y in range(0, h, 58):
        d.line((0, y, w, y), fill=(38, 171, 255, 12), width=1)
    path = BG_DIR / "transport05-bg-page-tech.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [w, h], "type": "background"}


def draw_panel_frame(name: str, size: tuple[int, int], mode: str = "panel") -> dict:
    w, h = size
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    fill = (3, 25, 56, 215) if mode != "metric" else (4, 32, 70, 185)
    d.rounded_rectangle((1, 1, w - 2, h - 2), 7 if mode == "panel" else 5, fill=fill, outline=(28, 151, 238, 176), width=2)
    d.line((18, 1, 70, 1), fill=(83, 226, 255, 170), width=2)
    d.line((w - 70, h - 2, w - 18, h - 2), fill=(83, 226, 255, 120), width=2)
    d.rectangle((0, 0, 13, 2), fill=(83, 226, 255, 190))
    d.rectangle((w - 14, h - 3, w, h), fill=(83, 226, 255, 120))
    if mode == "map":
        random.seed(507)
        for _ in range(90):
            x = random.randint(0, w)
            y = random.randint(0, h)
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(41, 153, 255, 48))
    path = BG_DIR / name
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [w, h], "type": "background"}


def draw_title_frame() -> dict:
    w, h = 820, 62
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    pts = [(0, 12), (270, 12), (292, 50), (528, 50), (550, 12), (820, 12), (772, 56), (48, 56)]
    d.polygon(pts, fill=(3, 22, 54, 155), outline=(76, 203, 255, 120))
    d.line((280, 49, 540, 49), fill=(160, 244, 255, 220), width=2)
    d.line((335, 55, 485, 55), fill=(60, 206, 255, 140), width=2)
    for x in (60, 74, 88, 732, 746, 760):
        d.line((x, 41, x + 24, 41), fill=(134, 229, 255, 180), width=4)
    glow_composite(img, img.copy(), blur=8, opacity=0.34)
    path = BG_DIR / "transport05-bg-title-frame.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [w, h], "type": "background"}


icons = [
    save_icon("transport05-metric-vehicle.png", "online vehicle metric", draw_truck, CYAN),
    save_icon("transport05-metric-volume.png", "shipment volume metric", draw_cube, CYAN),
    save_icon("transport05-metric-punctual.png", "punctual delivery metric", draw_clock, CYAN),
    save_icon("transport05-metric-coldchain.png", "cold chain coverage metric", draw_snow, CYAN),
    save_icon("transport05-metric-loss.png", "transport loss metric", draw_shield, CYAN),
    save_icon("transport05-metric-emptyload.png", "empty load metric", draw_empty_truck, CYAN),
    save_icon("transport05-warning-temperature.png", "temperature warning", draw_temp_alert, RED),
    save_icon("transport05-warning-delay.png", "delay warning", draw_delay, GOLD),
    save_icon("transport05-warning-break.png", "route break warning", draw_route_break, RED),
    save_icon("transport05-warning-signal.png", "signal warning", draw_signal, GREEN),
    save_icon("transport05-node-hub.png", "logistics hub node", draw_node_hub, GOLD),
    save_icon("transport05-node-yard.png", "regional yard node", draw_node_yard, CYAN),
    save_icon("transport05-weather-high.png", "weather influence high", draw_weather_level, RED),
    save_icon("transport05-weather-medium.png", "weather influence medium", draw_weather_level, GOLD),
    save_icon("transport05-weather-low.png", "weather influence low", draw_weather_level, GREEN),
]

backgrounds = [
    draw_background_page(),
    draw_title_frame(),
    draw_panel_frame("transport05-bg-panel-frame.png", (500, 280), "panel"),
    draw_panel_frame("transport05-bg-map-panel-tech.png", (840, 540), "map"),
    draw_panel_frame("transport05-bg-metric-card.png", (280, 72), "metric"),
    draw_panel_frame("transport05-bg-table-panel.png", (430, 210), "panel"),
]


def contact_sheet() -> dict:
    tile = 130
    cols = 5
    rows = math.ceil(len(icons) / cols)
    img = Image.new("RGBA", (cols * tile, rows * tile), (2, 15, 35, 255))
    d = ImageDraw.Draw(img, "RGBA")
    label_font = font(12)
    for idx, item in enumerate(icons):
        src = Image.open(ROOT / item["file"]).resize((82, 82), Image.Resampling.LANCZOS)
        x = (idx % cols) * tile
        y = (idx // cols) * tile
        d.rounded_rectangle((x + 8, y + 8, x + tile - 8, y + tile - 8), 8, fill=(5, 35, 76, 210), outline=(61, 197, 255, 90), width=1)
        img.alpha_composite(src, (x + 24, y + 12))
        d.text((x + 10, y + 100), item["name"][:18], fill=(190, 232, 255, 235), font=label_font)
    path = PREVIEW_DIR / "transport05-icon-contact-sheet.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [img.width, img.height], "type": "preview"}


manifest = {
    "source_reference": str(SOURCE_IMAGE.relative_to(ROOT)).replace("\\", "/"),
    "style": "neon-blue logistics control dashboard from prototype 05",
    "icons": icons,
    "backgrounds": backgrounds,
    "preview": contact_sheet(),
}

(OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"generated": len(icons), "output": str(OUT)}, ensure_ascii=False))
