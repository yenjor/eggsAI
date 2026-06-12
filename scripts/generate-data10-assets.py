from __future__ import annotations

import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "data10"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (66, 224, 255, 255)
BLUE = (29, 126, 236, 255)
DEEP = (3, 18, 45, 255)
GOLD = (255, 196, 65, 255)
GREEN = (95, 237, 151, 255)
RED = (255, 105, 82, 255)
MUTED = (150, 202, 236, 255)
WHITE = (231, 251, 255, 255)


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


def rgba(color: tuple[int, int, int, int] | tuple[int, int, int], alpha: int | None = None):
    if len(color) == 4:
        r, g, b, a = color
    else:
        r, g, b = color
        a = 255
    return (r, g, b, a if alpha is None else alpha)


def composite_glow(base: Image.Image, layer: Image.Image, blur: int = 12, opacity: float = 0.72) -> None:
    glow = layer.filter(ImageFilter.GaussianBlur(blur))
    if opacity < 1:
        alpha = glow.getchannel("A").point(lambda p: int(p * opacity))
        glow.putalpha(alpha)
    base.alpha_composite(glow)
    base.alpha_composite(layer)


def glow_line(
    img: Image.Image,
    points: list[tuple[float, float]],
    fill: tuple[int, int, int, int] = CYAN,
    width: int = 5,
    blur: int = 8,
) -> None:
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(points, fill=fill, width=width, joint="curve")
    composite_glow(img, layer, blur=blur, opacity=0.65)


def draw_ring(img: Image.Image, accent: tuple[int, int, int, int] = CYAN) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((25, 25, 231, 231), outline=rgba(accent, 160), width=3)
    ld.ellipse((39, 39, 217, 217), outline=(206, 247, 255, 92), width=2)
    ld.arc((18, 18, 238, 238), 200, 320, fill=rgba(accent, 180), width=5)
    ld.arc((18, 18, 238, 238), 20, 135, fill=rgba(accent, 145), width=5)
    composite_glow(img, layer, blur=9, opacity=0.72)
    d.ellipse((56, 56, 200, 200), fill=(5, 42, 85, 112), outline=rgba(accent, 128), width=2)
    return d


def save_icon(name: str, drawer, label: str, size: int = 256) -> dict:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    drawer(img)
    path = ICON_DIR / name
    img.save(path)
    return {
        "file": f"icons/{name}",
        "width": size,
        "height": size,
        "type": "icon-transparent-png",
        "label": label,
    }


def draw_database(d: ImageDraw.ImageDraw, cx: int, cy: int, w: int, h: int, color=CYAN) -> None:
    x0, x1 = cx - w // 2, cx + w // 2
    top = cy - h // 2
    d.ellipse((x0, top, x1, top + 32), fill=(23, 120, 220, 210), outline=rgba(color, 230), width=3)
    d.rectangle((x0, top + 16, x1, top + h - 16), fill=(19, 87, 178, 132), outline=rgba(color, 205), width=3)
    d.ellipse((x0, top + h - 32, x1, top + h), fill=(9, 55, 124, 218), outline=rgba(color, 230), width=3)
    for y in (top + 42, top + 70):
        d.arc((x0, y - 16, x1, y + 16), 0, 180, fill=rgba(color, 180), width=3)


def draw_shield(d: ImageDraw.ImageDraw, color=GREEN, check=True, warn=False) -> None:
    pts = [(128, 66), (177, 84), (171, 132), (128, 179), (85, 132), (79, 84)]
    d.polygon(pts, fill=(18, 92, 116, 168), outline=rgba(color, 235))
    d.line(pts + [pts[0]], fill=rgba(color, 235), width=5, joint="curve")
    if check:
        d.line([(105, 126), (123, 144), (154, 105)], fill=(216, 255, 232, 255), width=8, joint="curve")
    if warn:
        d.line([(128, 101), (128, 134)], fill=(255, 236, 190, 255), width=8)
        d.ellipse((124, 146, 132, 154), fill=(255, 236, 190, 255))


def draw_cube(d: ImageDraw.ImageDraw, x: int = 82, y: int = 77, w: int = 92, h: int = 84, color=CYAN) -> None:
    top = [(128, y), (x + w, y + 25), (128, y + 50), (x, y + 25)]
    left = [(x, y + 25), (128, y + 50), (128, y + h), (x, y + h - 24)]
    right = [(x + w, y + 25), (128, y + 50), (128, y + h), (x + w, y + h - 24)]
    d.polygon(top, fill=(69, 196, 255, 72), outline=rgba(color, 220))
    d.polygon(left, fill=(28, 105, 204, 105), outline=rgba(color, 210))
    d.polygon(right, fill=(8, 69, 153, 130), outline=rgba(color, 210))
    d.line([(128, y + 50), (128, y + h)], fill=rgba(color, 165), width=3)


def icon_document(img: Image.Image) -> None:
    d = draw_ring(img)
    d.rounded_rectangle((88, 70, 168, 184), 8, fill=(25, 102, 184, 170), outline=rgba(CYAN, 225), width=4)
    d.polygon([(148, 70), (168, 91), (148, 91)], fill=(101, 221, 255, 110), outline=rgba(CYAN, 200))
    for y in (106, 128, 150):
        d.line((103, y, 150, y), fill=(197, 247, 255, 230), width=4)
    d.line((103, 168, 136, 168), fill=rgba(GOLD, 240), width=4)


def icon_customer(img: Image.Image) -> None:
    d = draw_ring(img)
    d.ellipse((97, 68, 145, 116), fill=(122, 225, 255, 220), outline=WHITE, width=3)
    d.pieslice((76, 103, 166, 190), 200, 340, fill=(37, 129, 225, 185), outline=rgba(CYAN, 230), width=4)
    d.ellipse((145, 130, 187, 172), fill=(10, 68, 135, 230), outline=rgba(CYAN, 230), width=4)
    d.line((157, 151, 181, 127), fill=rgba(GOLD, 255), width=6)
    d.ellipse((175, 120, 190, 135), outline=rgba(GOLD, 255), width=4)


def icon_chain(img: Image.Image) -> None:
    draw_ring(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((71, 92, 132, 129), 18, outline=rgba(CYAN, 235), width=10)
    ld.rounded_rectangle((124, 126, 185, 163), 18, outline=(184, 246, 255, 235), width=10)
    layer = layer.rotate(-38, center=(128, 128), resample=Image.Resampling.BICUBIC)
    composite_glow(img, layer, blur=8, opacity=0.68)


def icon_money(img: Image.Image) -> None:
    d = draw_ring(img)
    d.rounded_rectangle((82, 78, 174, 179), 10, fill=(26, 91, 160, 185), outline=rgba(CYAN, 230), width=4)
    d.rectangle((96, 67, 160, 88), fill=(138, 224, 255, 190), outline=rgba(CYAN, 230), width=3)
    d.text((113, 99), "$", fill=rgba(GOLD, 255), font=font(62, True))


def icon_box(img: Image.Image) -> None:
    d = draw_ring(img)
    draw_cube(d, color=CYAN)
    d.arc((103, 101, 153, 151), 30, 320, fill=rgba(GOLD, 220), width=4)
    d.line((151, 102, 163, 102, 160, 114), fill=rgba(GOLD, 220), width=4, joint="curve")


def icon_compliance(img: Image.Image) -> None:
    d = draw_ring(img, GREEN)
    draw_shield(d, GREEN, True)


def icon_route(img: Image.Image) -> None:
    d = draw_ring(img)
    pts = [(78, 156), (102, 104), (137, 130), (178, 82)]
    glow_line(img, pts, CYAN, 5, 7)
    for x, y in pts:
        d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(9, 63, 132, 240), outline=WHITE, width=3)


def icon_snow_box(img: Image.Image) -> None:
    d = draw_ring(img)
    draw_cube(d)
    for a in range(0, 180, 60):
        r = math.radians(a)
        x = 128 + math.cos(r) * 23
        y = 128 + math.sin(r) * 23
        d.line((128 - (x - 128), 128 - (y - 128), x, y), fill=(218, 250, 255, 240), width=3)


def icon_clipboard(img: Image.Image) -> None:
    d = draw_ring(img)
    d.rounded_rectangle((86, 73, 171, 184), 9, fill=(21, 94, 171, 160), outline=rgba(CYAN, 225), width=4)
    d.rounded_rectangle((104, 61, 153, 84), 8, fill=(115, 219, 255, 190), outline=WHITE, width=3)
    d.line((103, 113, 153, 113), fill=rgba(MUTED, 245), width=4)
    d.line((103, 138, 153, 138), fill=rgba(MUTED, 245), width=4)
    d.line((103, 162, 123, 174, 156, 133), fill=rgba(GOLD, 245), width=5, joint="curve")


def icon_link_small(img: Image.Image) -> None:
    icon_chain(img)


def icon_truck(img: Image.Image) -> None:
    d = draw_ring(img)
    d.rounded_rectangle((70, 103, 139, 151), 5, fill=(24, 115, 208, 185), outline=rgba(CYAN, 230), width=4)
    d.polygon([(139, 113), (169, 113), (187, 135), (187, 151), (139, 151)], fill=(10, 68, 145, 200), outline=rgba(CYAN, 230))
    d.rectangle((151, 121, 170, 136), fill=(139, 233, 255, 115), outline=rgba(CYAN, 210))
    for x in (94, 166):
        d.ellipse((x - 13, 144, x + 13, 170), fill=(4, 23, 48, 255), outline=rgba(GOLD, 230), width=4)


def icon_people(img: Image.Image) -> None:
    d = draw_ring(img)
    for cx, cy, r in [(100, 91, 18), (132, 81, 21), (164, 93, 17)]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(117, 222, 255, 210), outline=WHITE, width=3)
    d.pieslice((76, 111, 188, 190), 200, 340, fill=(27, 120, 218, 170), outline=rgba(CYAN, 230), width=4)


def icon_chart(img: Image.Image) -> None:
    d = draw_ring(img)
    for i, h in enumerate([44, 67, 87]):
        x = 86 + i * 32
        d.rounded_rectangle((x, 171 - h, x + 18, 171), 4, fill=(50, 174, 255, 185), outline=rgba(CYAN, 230), width=2)
    glow_line(img, [(82, 143), (111, 119), (139, 128), (178, 86)], GOLD, 5, 7)
    d.line((178, 86, 178, 112, 154, 86), fill=rgba(GOLD, 240), width=4, joint="curve")


def icon_api(img: Image.Image) -> None:
    d = draw_ring(img)
    d.arc((78, 78, 178, 178), 30, 300, fill=rgba(CYAN, 240), width=8)
    d.polygon([(174, 77), (190, 83), (178, 96)], fill=rgba(CYAN, 240))
    d.arc((92, 92, 164, 164), 210, 520, fill=rgba(GOLD, 230), width=6)
    d.text((91, 106), "API", fill=WHITE, font=font(30, True))


def icon_bank(img: Image.Image) -> None:
    d = draw_ring(img)
    d.polygon([(128, 67), (183, 96), (73, 96)], fill=(39, 122, 204, 165), outline=rgba(CYAN, 230))
    for x in (88, 114, 140, 166):
        d.rounded_rectangle((x, 99, x + 14, 158), 4, fill=(89, 202, 255, 135), outline=rgba(CYAN, 220), width=2)
    d.rectangle((76, 164, 180, 174), fill=(14, 72, 145, 190), outline=rgba(CYAN, 230))


def icon_lab(img: Image.Image) -> None:
    d = draw_ring(img)
    d.line((112, 73, 144, 73), fill=rgba(CYAN, 235), width=6)
    d.line((118, 76, 118, 105, 88, 162), fill=rgba(CYAN, 235), width=5)
    d.line((138, 76, 138, 105, 168, 162), fill=rgba(CYAN, 235), width=5)
    d.polygon([(96, 144), (160, 144), (174, 176), (82, 176)], fill=(54, 224, 255, 76), outline=rgba(CYAN, 230))
    d.ellipse((112, 133, 125, 146), fill=rgba(GOLD, 230))
    d.ellipse((138, 149, 151, 162), fill=rgba(GREEN, 230))


def icon_table(img: Image.Image) -> None:
    d = draw_ring(img)
    d.rounded_rectangle((76, 76, 180, 177), 7, fill=(22, 92, 174, 160), outline=rgba(CYAN, 230), width=4)
    for y in (108, 138):
        d.line((77, y, 180, y), fill=rgba(CYAN, 155), width=3)
    for x in (111, 146):
        d.line((x, 77, x, 177), fill=rgba(CYAN, 155), width=3)
    d.rectangle((77, 77, 180, 101), fill=(75, 191, 255, 105))


def icon_gear(img: Image.Image) -> None:
    d = draw_ring(img)
    cx, cy = 128, 128
    for i in range(12):
        a = math.radians(i * 30)
        x = cx + math.cos(a) * 52
        y = cy + math.sin(a) * 52
        d.rounded_rectangle((x - 8, y - 8, x + 8, y + 8), 3, fill=rgba(CYAN, 190))
    d.ellipse((82, 82, 174, 174), fill=(21, 96, 181, 178), outline=rgba(CYAN, 235), width=5)
    d.ellipse((111, 111, 145, 145), fill=(5, 32, 70, 220), outline=WHITE, width=4)


def icon_network(img: Image.Image) -> None:
    d = draw_ring(img)
    pts = [(92, 151), (127, 90), (164, 149)]
    glow_line(img, [pts[0], pts[1], pts[2], pts[0]], CYAN, 4, 7)
    for x, y in pts:
        d.rounded_rectangle((x - 15, y - 15, x + 15, y + 15), 7, fill=(20, 106, 205, 215), outline=WHITE, width=3)


def icon_target(img: Image.Image) -> None:
    d = draw_ring(img, GREEN)
    for r, c in [(56, rgba(GREEN, 120)), (40, rgba(GREEN, 180)), (23, rgba(GREEN, 235))]:
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=c, width=5)
    d.ellipse((119, 119, 137, 137), fill=rgba(GREEN, 255))


def icon_warning(img: Image.Image) -> None:
    d = draw_ring(img, GOLD)
    pts = [(128, 67), (184, 171), (72, 171)]
    d.polygon(pts, fill=(255, 174, 43, 92), outline=rgba(GOLD, 255))
    d.line(pts + [pts[0]], fill=rgba(GOLD, 255), width=5)
    d.line((128, 101, 128, 137), fill=WHITE, width=8)
    d.ellipse((123, 151, 133, 161), fill=WHITE)


def icon_status(img: Image.Image) -> None:
    d = draw_ring(img, GREEN)
    d.arc((82, 82, 174, 174), 20, 330, fill=rgba(GREEN, 235), width=8)
    d.polygon([(171, 84), (188, 89), (176, 101)], fill=rgba(GREEN, 235))
    d.line((103, 132, 123, 151, 158, 105), fill=WHITE, width=7, joint="curve")


def icon_core(img: Image.Image) -> None:
    d = ImageDraw.Draw(img)
    center = img.size[0] // 2
    for r, a in [(128, 46), (103, 72), (78, 105)]:
        d.ellipse((center - r, center - r, center + r, center + r), outline=rgba(CYAN, a), width=3)
    d.arc((center - 132, center - 132, center + 132, center + 132), 220, 336, fill=rgba(CYAN, 210), width=7)
    d.arc((center - 116, center - 116, center + 116, center + 116), 28, 144, fill=rgba(BLUE, 210), width=5)
    draw_database(d, center, center + 3, 92, 122, CYAN)


def draw_panel_frame(width: int, height: int, name: str) -> dict:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((5, 5, width - 6, height - 6), 8, fill=(5, 31, 66, 205), outline=rgba(CYAN, 150), width=2)
    for x, y, sx, sy in [(5, 5, 1, 1), (width - 6, 5, -1, 1), (5, height - 6, 1, -1), (width - 6, height - 6, -1, -1)]:
        d.line((x, y + 30 * sy, x, y, x + 42 * sx, y), fill=rgba(CYAN, 225), width=3)
    composite_glow(img, layer, blur=10, opacity=0.68)
    path = BG_DIR / name
    img.save(path)
    return {"file": f"backgrounds/{name}", "width": width, "height": height, "type": "background-png", "label": name}


def draw_page_bg() -> dict:
    w, h = 1672, 941
    img = Image.new("RGB", (w, h), (1, 8, 21))
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for r in range(520, 0, -18):
        a = int(58 * (1 - r / 520) ** 1.8)
        d.ellipse((w // 2 - r, -145 - r // 2, w // 2 + r, -145 + r), fill=(0, 142, 255, a))
    for r in range(640, 0, -24):
        a = int(32 * (1 - r / 640) ** 1.7)
        d.ellipse((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r), fill=(0, 112, 216, a))
    for x in range(0, w, 48):
        d.line((x, 0, x, h), fill=(49, 183, 255, 22))
    for y in range(0, h, 48):
        d.line((0, y, w, y), fill=(49, 183, 255, 16))
    for i in range(95):
        x = (i * 73) % w
        y = (i * 131) % h
        if 122 < y < 890:
            d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(99, 226, 255, 62))
            if i % 3 == 0:
                x2 = (x + 77) % w
                y2 = (y + 46) % h
                d.line((x, y, x2, y2), fill=(52, 172, 255, 20))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    path = BG_DIR / "data10-bg-page-tech.png"
    img.save(path)
    return {"file": "backgrounds/data10-bg-page-tech.png", "width": w, "height": h, "type": "background-png", "label": "full dashboard tech background"}


def draw_title_frame() -> dict:
    w, h = 770, 84
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    left = [(0, 50), (250, 50), (285, 78), (354, 78)]
    right = [(w, 50), (w - 250, 50), (w - 285, 78), (w - 354, 78)]
    d.line(left, fill=rgba(CYAN, 205), width=3)
    d.line(right, fill=rgba(CYAN, 205), width=3)
    for x in (232, 246, w - 246, w - 232):
        d.polygon([(x, 51), (x + 28, 51), (x + 44, 64), (x + 16, 64)], fill=(28, 132, 248, 95), outline=rgba(CYAN, 150))
    composite_glow(img, layer, blur=8, opacity=0.72)
    path = BG_DIR / "data10-bg-title-frame.png"
    img.save(path)
    return {"file": "backgrounds/data10-bg-title-frame.png", "width": w, "height": h, "type": "background-png", "label": "header title angular frame"}


def draw_node_card() -> dict:
    w, h = 270, 76
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 8, fill=(7, 44, 89, 220), outline=rgba(CYAN, 175), width=2)
    d.rectangle((5, 5, 80, h - 6), fill=(19, 101, 181, 70))
    d.line((4, h - 5, w - 5, h - 5), fill=rgba(CYAN, 115), width=2)
    composite_glow(img, layer, blur=8, opacity=0.62)
    path = BG_DIR / "data10-bg-node-card.png"
    img.save(path)
    return {"file": "backgrounds/data10-bg-node-card.png", "width": w, "height": h, "type": "background-png", "label": "flow node luminous card"}


def draw_core_orbit() -> dict:
    w, h = 560, 360
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = w // 2, h // 2
    for rx, ry, alpha in [(210, 148, 58), (176, 124, 86), (136, 95, 122), (102, 72, 150)]:
        d.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), outline=rgba(CYAN, alpha), width=2)
    d.arc((cx - 198, cy - 139, cx + 198, cy + 139), 195, 340, fill=rgba(CYAN, 190), width=5)
    d.arc((cx - 164, cy - 116, cx + 164, cy + 116), 20, 150, fill=rgba(BLUE, 185), width=4)
    for a in range(0, 360, 45):
        x = cx + math.cos(math.radians(a)) * 160
        y = cy + math.sin(math.radians(a)) * 112
        d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=rgba(CYAN, 190))
    composite_glow(img, layer, blur=12, opacity=0.7)
    path = BG_DIR / "data10-bg-core-orbit.png"
    img.save(path)
    return {"file": "backgrounds/data10-bg-core-orbit.png", "width": w, "height": h, "type": "background-png", "label": "transparent data hub orbit rings"}


icon_defs = [
    ("data10-kpi-products.png", icon_document, "KPI data product count"),
    ("data10-kpi-customers.png", icon_customer, "KPI authorized customers"),
    ("data10-kpi-api.png", icon_chain, "KPI API calls"),
    ("data10-kpi-income.png", icon_money, "KPI data product income"),
    ("data10-kpi-coverage.png", icon_box, "KPI sample coverage"),
    ("data10-kpi-compliance.png", icon_compliance, "KPI compliance score"),
    ("data10-catalog-price.png", lambda img: (draw_ring(img), draw_database(ImageDraw.Draw(img), 128, 130, 86, 100, CYAN)), "Catalog national price data"),
    ("data10-catalog-supply.png", icon_route, "Catalog supply chain data"),
    ("data10-catalog-cold-chain.png", icon_snow_box, "Catalog cold chain data"),
    ("data10-catalog-region.png", icon_document, "Catalog regional trend data"),
    ("data10-catalog-credit.png", icon_clipboard, "Catalog credit risk service"),
    ("data10-flow-trade.png", lambda img: (draw_ring(img), draw_database(ImageDraw.Draw(img), 128, 130, 92, 104, CYAN)), "Flow transaction data"),
    ("data10-flow-supply.png", icon_link_small, "Flow supply chain data"),
    ("data10-flow-logistics.png", icon_truck, "Flow logistics data"),
    ("data10-flow-quality.png", lambda img: (draw_ring(img), draw_shield(ImageDraw.Draw(img), CYAN, True)), "Flow quality data"),
    ("data10-flow-consumer.png", icon_people, "Flow consumption data"),
    ("data10-output-index.png", icon_chart, "Output index product"),
    ("data10-output-data-product.png", icon_cube := icon_box, "Output data product"),
    ("data10-output-api-service.png", icon_api, "Output API service"),
    ("data10-output-risk.png", icon_warning, "Output financial risk control"),
    ("data10-output-government.png", icon_bank, "Output government supervision"),
    ("data10-output-research.png", icon_lab, "Output research service"),
    ("data10-workflow-access.png", icon_table, "Workflow data access"),
    ("data10-workflow-governance.png", icon_gear, "Workflow data governance"),
    ("data10-workflow-exchange.png", icon_network, "Workflow trusted exchange"),
    ("data10-workflow-value.png", lambda img: (draw_ring(img, GREEN), draw_shield(ImageDraw.Draw(img), GREEN, True)), "Workflow value co-creation"),
    ("data10-security-target.png", icon_target, "Security risk target"),
    ("data10-security-shield.png", icon_compliance, "Security authorization shield"),
    ("data10-security-warning.png", icon_warning, "Security abnormal access"),
    ("data10-security-status.png", icon_status, "Security audit status"),
    ("data10-core-data-hub.png", icon_core, "Center data hub core icon", 320),
]


def make_preview(icon_paths: list[Path]) -> dict:
    cell = 128
    cols = 8
    rows = math.ceil(len(icon_paths) / cols)
    sheet = Image.new("RGB", (cols * cell, rows * cell), (2, 14, 32))
    for idx, path in enumerate(icon_paths):
        icon = Image.open(path).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
        x = (idx % cols) * cell + 18
        y = (idx // cols) * cell + 14
        sheet.alpha_composite(icon, (x, y)) if sheet.mode == "RGBA" else sheet.paste(icon, (x, y), icon)
    out = PREVIEW_DIR / "data10-icon-contact-sheet.png"
    sheet.save(out)
    return {"file": "preview/data10-icon-contact-sheet.png", "width": sheet.width, "height": sheet.height, "type": "background-png", "label": "generated data10 icon contact sheet"}


def main() -> None:
    assets: list[dict] = []
    icon_paths: list[Path] = []
    for item in icon_defs:
        name, drawer, label, *rest = item
        size = rest[0] if rest else 256
        assets.append(save_icon(name, drawer, label, size=size))
        icon_paths.append(ICON_DIR / name)

    assets.extend(
        [
            draw_page_bg(),
            draw_title_frame(),
            draw_panel_frame(640, 360, "data10-bg-panel-frame.png"),
            draw_panel_frame(310, 130, "data10-bg-metric-card.png"),
            draw_panel_frame(520, 220, "data10-bg-table-panel.png"),
            draw_node_card(),
            draw_core_orbit(),
            make_preview(icon_paths),
        ]
    )

    manifest = {
        "generatedAt": "2026-06-12",
        "sourcePrototype": "images/10-数据要素运营.png",
        "note": "Generated local assets for screen 10. Icons are individual transparent PNG files.",
        "assets": assets,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"generated {len(assets)} assets in {OUT}")


if __name__ == "__main__":
    main()
