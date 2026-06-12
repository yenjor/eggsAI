from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "prosperity08"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (70, 226, 255, 255)
BLUE = (65, 147, 255, 255)
DEEP = (2, 18, 43, 255)
GREEN = (103, 232, 143, 255)
YELLOW = (255, 214, 76, 255)
ORANGE = (255, 155, 47, 255)
RED = (255, 91, 73, 255)
PURPLE = (156, 102, 255, 255)
WHITE = (231, 250, 255, 255)
MUTED = (143, 198, 231, 255)


def font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf" if bold else "C:/Windows/Fonts/msyh.ttc",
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


def composite_glow(base: Image.Image, layer: Image.Image, blur: int = 10, opacity: float = 0.68) -> None:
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
    composite_glow(img, layer, blur=blur, opacity=0.7)


def draw_icon_shell(img: Image.Image, accent: tuple[int, int, int, int] = CYAN) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((30, 30, 226, 226), outline=rgba(accent, 175), width=4)
    ld.arc((18, 18, 238, 238), 205, 330, fill=rgba(accent, 220), width=7)
    ld.arc((18, 18, 238, 238), 25, 145, fill=rgba(accent, 165), width=6)
    ld.ellipse((58, 58, 198, 198), fill=(6, 36, 74, 128), outline=rgba(accent, 112), width=2)
    composite_glow(img, layer, blur=9, opacity=0.65)
    return d


def draw_shield_shape(d: ImageDraw.ImageDraw, color=YELLOW, x=79, y=58, w=98, h=126, fill_alpha=120) -> None:
    pts = [
        (x + w * 0.5, y),
        (x + w * 0.88, y + h * 0.16),
        (x + w * 0.78, y + h * 0.67),
        (x + w * 0.5, y + h),
        (x + w * 0.22, y + h * 0.67),
        (x + w * 0.12, y + h * 0.16),
    ]
    d.polygon(pts, fill=rgba(color, fill_alpha), outline=rgba(color, 245))
    d.line(pts + [pts[0]], fill=rgba(color, 245), width=6, joint="curve")


def draw_hex(d: ImageDraw.ImageDraw, color=GREEN, cx=128, cy=126, r=58) -> None:
    pts = []
    for i in range(6):
        a = math.radians(30 + i * 60)
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d.polygon(pts, fill=rgba(color, 58), outline=rgba(color, 230))
    d.line(pts + [pts[0]], fill=rgba(color, 230), width=5, joint="curve")


def draw_bars(d: ImageDraw.ImageDraw, color=BLUE, base_y=174) -> None:
    for i, h in enumerate([44, 68, 88, 112]):
        x = 72 + i * 33
        d.rounded_rectangle((x, base_y - h, x + 19, base_y), 4, fill=rgba(color, 172), outline=rgba(CYAN, 225), width=2)


def draw_trend_arrow(img: Image.Image, color=CYAN) -> None:
    pts = [(75, 155), (105, 126), (132, 137), (176, 88)]
    glow_line(img, pts, rgba(color, 245), 6, 8)
    d = ImageDraw.Draw(img)
    d.line((176, 88, 176, 112, 153, 88), fill=rgba(color, 245), width=5, joint="curve")
    for x, y in pts:
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)


def save_icon(name: str, label: str, drawer, size: int = 256) -> dict:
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


def icon_gauge(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.arc((72, 76, 184, 188), 190, 350, fill=rgba(BLUE, 245), width=10)
    d.arc((84, 88, 172, 176), 205, 330, fill=rgba(CYAN, 160), width=3)
    d.line((128, 132, 166, 101), fill=WHITE, width=7)
    d.ellipse((119, 123, 137, 141), fill=WHITE)
    d.ellipse((86, 169, 98, 181), fill=rgba(BLUE, 255))


def icon_supply(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    draw_hex(d, GREEN)
    for i, (x, y) in enumerate([(102, 100), (147, 94), (160, 142), (104, 153)]):
        d.text((x, y), str(i + 1), fill=WHITE, font=font(20, True), anchor="mm")
    d.line([(102, 100), (147, 94), (160, 142), (104, 153), (102, 100)], fill=rgba(GREEN, 190), width=3)


def icon_profit(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    draw_bars(d, BLUE)
    draw_trend_arrow(img, BLUE)


def icon_flow(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    d.arc((83, 82, 179, 178), 30, 305, fill=rgba(GREEN, 238), width=7)
    d.polygon([(178, 80), (194, 89), (179, 99)], fill=rgba(GREEN, 238))
    draw_bars(d, GREEN, 168)


def icon_consumption(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    d.rounded_rectangle((75, 103, 181, 173), 10, fill=(17, 92, 104, 170), outline=rgba(GREEN, 235), width=5)
    d.rectangle((110, 82, 146, 108), fill=(10, 42, 72, 230), outline=rgba(GREEN, 230), width=4)
    d.line((119, 82, 119, 67, 137, 67, 137, 82), fill=rgba(GREEN, 230), width=5)
    d.ellipse((121, 122, 136, 137), fill=rgba(YELLOW, 245))
    d.line((92, 145, 164, 145), fill=rgba(CYAN, 185), width=4)


def icon_warning_level(img: Image.Image) -> None:
    d = draw_icon_shell(img, YELLOW)
    draw_shield_shape(d, YELLOW, x=79, y=54, w=98, h=132, fill_alpha=105)
    d.text((128, 124), "III", fill=rgba(YELLOW, 255), font=font(46, True), anchor="mm")
    d.line((98, 88, 158, 88), fill=rgba(YELLOW, 245), width=4)


def icon_feed(img: Image.Image) -> None:
    d = draw_icon_shell(img, ORANGE)
    d.rounded_rectangle((79, 88, 176, 176), 10, fill=rgba(ORANGE, 78), outline=rgba(ORANGE, 235), width=5)
    d.polygon([(92, 102), (160, 102), (148, 128), (104, 128)], fill=rgba(YELLOW, 170), outline=rgba(YELLOW, 235))
    for x in (101, 119, 137, 155):
        d.ellipse((x - 5, 144, x + 5, 154), fill=rgba(YELLOW, 230))


def icon_futures(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.rounded_rectangle((77, 74, 178, 180), 8, fill=(19, 82, 162, 150), outline=rgba(BLUE, 230), width=4)
    for y in (104, 131, 158):
        d.line((92, y, 162, y), fill=rgba(MUTED, 220), width=3)
    d.line([(95, 151), (118, 125), (139, 136), (162, 100)], fill=rgba(CYAN, 245), width=5, joint="curve")


def icon_weather(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.ellipse((78, 91, 139, 152), fill=rgba(YELLOW, 230))
    d.pieslice((70, 83, 147, 160), 180, 360, fill=rgba(YELLOW, 230))
    d.ellipse((96, 119, 185, 170), fill=(98, 206, 255, 220), outline=WHITE, width=3)
    for x in (104, 130, 156):
        d.line((x, 184, x - 10, 204), fill=rgba(BLUE, 245), width=5)


def icon_demand(img: Image.Image) -> None:
    d = draw_icon_shell(img, ORANGE)
    d.rounded_rectangle((78, 92, 178, 174), 12, fill=rgba(ORANGE, 68), outline=rgba(ORANGE, 235), width=5)
    d.line((96, 132, 118, 110, 141, 141, 164, 104), fill=rgba(YELLOW, 245), width=6, joint="curve")
    d.text((128, 154), "D", fill=WHITE, font=font(28, True), anchor="mm")


def icon_price(img: Image.Image) -> None:
    d = draw_icon_shell(img, RED)
    d.polygon([(128, 70), (181, 159), (75, 159)], fill=rgba(RED, 100), outline=rgba(RED, 240))
    d.line([(128, 70), (181, 159), (75, 159), (128, 70)], fill=rgba(RED, 240), width=5, joint="curve")
    d.text((128, 131), "¥", fill=WHITE, font=font(56, True), anchor="mm")


def icon_quality(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    draw_shield_shape(d, GREEN, x=79, y=62, w=98, h=116, fill_alpha=85)
    d.line((104, 128, 123, 147, 155, 105), fill=WHITE, width=8, joint="curve")


def icon_cost(img: Image.Image) -> None:
    d = draw_icon_shell(img, ORANGE)
    d.ellipse((84, 72, 154, 110), fill=rgba(YELLOW, 210), outline=rgba(ORANGE, 245), width=3)
    for y in (95, 119, 143):
        d.ellipse((84, y, 154, y + 38), fill=rgba(YELLOW, 165), outline=rgba(ORANGE, 245), width=3)
    d.line((157, 96, 181, 120, 157, 144, 181, 168), fill=rgba(ORANGE, 255), width=7, joint="curve")


def icon_data(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    for y, color in [(78, GREEN), (114, CYAN), (150, GREEN)]:
        d.ellipse((82, y, 174, y + 34), fill=rgba(color, 145), outline=rgba(color, 230), width=4)
    d.rectangle((82, 95, 174, 167), fill=(10, 70, 96, 116), outline=rgba(GREEN, 185), width=2)
    d.line((105, 132, 123, 150, 154, 112), fill=WHITE, width=6, joint="curve")


def icon_truck(img: Image.Image) -> None:
    d = draw_icon_shell(img, GREEN)
    d.rounded_rectangle((68, 103, 139, 151), 5, fill=rgba(GREEN, 115), outline=rgba(GREEN, 235), width=4)
    d.polygon([(139, 113), (170, 113), (188, 136), (188, 151), (139, 151)], fill=rgba(GREEN, 95), outline=rgba(GREEN, 230))
    d.rectangle((152, 122, 171, 136), fill=rgba(CYAN, 130), outline=rgba(CYAN, 200))
    for x in (94, 166):
        d.ellipse((x - 13, 144, x + 13, 170), fill=(4, 22, 44, 255), outline=rgba(YELLOW, 230), width=4)


def icon_severity(img: Image.Image, color: tuple[int, int, int, int], symbol: str) -> None:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rounded_rectangle((54, 54, 202, 202), 32, fill=rgba(color, 70), outline=rgba(color, 240), width=7)
    composite_glow(img, layer, blur=12, opacity=0.75)
    if symbol == "!":
        d.polygon([(128, 78), (180, 169), (76, 169)], fill=rgba(color, 232), outline=WHITE)
        d.text((128, 140), "!", fill=(6, 18, 35, 255), font=font(56, True), anchor="mm")
    elif symbol == "up":
        d.polygon([(128, 75), (184, 151), (148, 151), (148, 184), (108, 184), (108, 151), (72, 151)], fill=rgba(color, 245))
    else:
        d.ellipse((84, 84, 172, 172), fill=rgba(color, 225), outline=WHITE, width=4)
        d.text((128, 131), "?", fill=(5, 21, 40, 255), font=font(46, True), anchor="mm")


def save_background(name: str, img: Image.Image, label: str) -> dict:
    path = BG_DIR / name
    img.save(path)
    return {
        "file": f"backgrounds/{name}",
        "width": img.width,
        "height": img.height,
        "type": "background-png",
        "label": label,
    }


def make_page_bg() -> Image.Image:
    w, h = 1672, 941
    img = Image.new("RGBA", (w, h), (0, 8, 20, 255))
    px = img.load()
    for y in range(h):
        for x in range(w):
            dx = (x - w / 2) / w
            dy = (y - h * 0.24) / h
            radial = max(0, 1 - math.sqrt(dx * dx * 5.0 + dy * dy * 7.2))
            bottom = max(0, 1 - abs((y - h * 0.8) / (h * 0.32)))
            r = int(0 + radial * 7 + bottom * 3)
            g = int(12 + radial * 31 + bottom * 15)
            b = int(32 + radial * 72 + bottom * 46)
            px[x, y] = (r, g, b, 255)

    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, w, 48):
        d.line((x, 66, x - 260, h), fill=(28, 130, 210, 18), width=1)
    for y in range(110, h, 46):
        d.line((0, y, w, y + 15), fill=(28, 130, 210, 14), width=1)
    d.rectangle((0, 0, w, h), outline=(8, 83, 148, 90), width=2)
    rng = random.Random(803)
    for _ in range(260):
        x = rng.randrange(0, w)
        y = rng.randrange(55, h - 30)
        a = rng.randrange(24, 112)
        d.ellipse((x, y, x + 2, y + 2), fill=(42, 202, 255, a))
    for r in (300, 390, 492):
        bbox = (w / 2 - r, 115 - r * .26, w / 2 + r, 115 + r * 1.74)
        d.arc(bbox, 198, 342, fill=(33, 151, 255, 46), width=2)
    return img.filter(ImageFilter.GaussianBlur(0.2))


def make_frame(w: int, h: int, radius: int = 9, fill_alpha: int = 88) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.rounded_rectangle((5, 5, w - 5, h - 5), radius, fill=(5, 31, 68, fill_alpha), outline=(35, 201, 255, 205), width=2)
    for x0, y0, x1, y1 in [(5, 5, 70, 5), (5, 5, 5, 52), (w - 70, 5, w - 5, 5), (w - 5, 5, w - 5, 52), (5, h - 5, 70, h - 5), (5, h - 52, 5, h - 5), (w - 70, h - 5, w - 5, h - 5), (w - 5, h - 52, w - 5, h - 5)]:
        ld.line((x0, y0, x1, y1), fill=(83, 232, 255, 230), width=4)
    composite_glow(img, layer, blur=7, opacity=0.62)
    d.rectangle((16, 36, w - 16, 37), fill=(61, 186, 255, 42))
    return img


def make_metric_card() -> Image.Image:
    img = make_frame(278, 90, 7, 88)
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle((20, 1, 258, 2), fill=(75, 220, 255, 120))
    d.rectangle((20, 88, 258, 89), fill=(12, 107, 180, 120))
    return img


def make_title_frame() -> Image.Image:
    img = Image.new("RGBA", (920, 86), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx = img.width // 2
    for side in (-1, 1):
        base = cx + side * 220
        pts = [(base, 46), (base + side * 46, 46), (base + side * 74, 18), (base + side * 102, 18)]
        d.line(pts, fill=(52, 211, 255, 220), width=3, joint="curve")
        for off in (24, 48, 72):
            d.line((base + side * off, 34, base + side * (off + 54), 34), fill=(44, 151, 255, 105), width=2)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer, "RGBA")
    ld.line((cx - 255, 57, cx + 255, 57), fill=(72, 221, 255, 220), width=3)
    ld.ellipse((cx - 12, 50, cx + 12, 74), fill=(96, 233, 255, 180))
    composite_glow(img, layer, blur=10, opacity=0.76)
    return img


def make_center_orbit() -> Image.Image:
    w, h = 680, 330
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    cx, cy = w // 2, 252
    for r, a in [(314, 45), (260, 70), (204, 82), (156, 66)]:
        d.arc((cx - r, cy - r, cx + r, cy + r), 185, 355, fill=(34, 151, 255, a), width=2)
    for angle in range(188, 354, 4):
        r1, r2 = 176, 187 if angle % 16 == 0 else 181
        rad = math.radians(angle)
        d.line((cx + math.cos(rad) * r1, cy + math.sin(rad) * r1, cx + math.cos(rad) * r2, cy + math.sin(rad) * r2), fill=(142, 212, 240, 72), width=1)
    return img.filter(ImageFilter.GaussianBlur(0.15))


def make_advice_card(color: tuple[int, int, int, int]) -> Image.Image:
    img = make_frame(468, 58, 8, 66)
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((8, 8, 62, 50), 6, fill=rgba(color, 88), outline=rgba(color, 180), width=1)
    return img


def make_contact_sheet(icon_entries: list[dict]) -> None:
    cols = 6
    cell = 172
    rows = math.ceil(len(icon_entries) / cols)
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (0, 14, 32, 255))
    d = ImageDraw.Draw(sheet)
    for idx, entry in enumerate(icon_entries):
        x = (idx % cols) * cell
        y = (idx // cols) * cell
        d.rectangle((x, y, x + cell - 1, y + cell - 1), outline=(31, 103, 162, 180), width=1)
        icon = Image.open(ICON_DIR / Path(entry["file"]).name).resize((104, 104), Image.Resampling.LANCZOS)
        sheet.alpha_composite(icon, (x + 34, y + 18))
        label = Path(entry["file"]).stem.replace("prosperity08-", "")
        d.text((x + cell // 2, y + 132), label[:22], fill=WHITE, font=font(13), anchor="ma")
    sheet.save(PREVIEW_DIR / "prosperity08-icon-contact-sheet.png")


def main() -> None:
    icon_specs = [
        ("prosperity08-metric-composite.png", "Comprehensive prosperity gauge icon", icon_gauge),
        ("prosperity08-metric-supply.png", "Supply capacity hexagon icon", icon_supply),
        ("prosperity08-metric-profit.png", "Cost profit rising bars icon", icon_profit),
        ("prosperity08-metric-flow.png", "Market circulation index icon", icon_flow),
        ("prosperity08-metric-consumption.png", "Consumption prosperity briefcase icon", icon_consumption),
        ("prosperity08-warning-level.png", "Warning level shield III icon", icon_warning_level),
        ("prosperity08-leading-breeding.png", "Breeding replenishment leading index icon", icon_quality),
        ("prosperity08-leading-feed.png", "Feed cost leading index icon", icon_feed),
        ("prosperity08-leading-futures.png", "Futures position leading index icon", icon_futures),
        ("prosperity08-leading-weather.png", "Weather influence leading index icon", icon_weather),
        ("prosperity08-leading-demand.png", "Market demand leading index icon", icon_demand),
        ("prosperity08-dim-supply.png", "Warning matrix supply dimension icon", icon_supply),
        ("prosperity08-dim-price.png", "Warning matrix price dimension icon", icon_price),
        ("prosperity08-dim-flow.png", "Warning matrix flow dimension icon", icon_flow),
        ("prosperity08-dim-quality.png", "Warning matrix quality dimension icon", icon_quality),
        ("prosperity08-dim-cost.png", "Warning matrix cost dimension icon", icon_cost),
        ("prosperity08-dim-data.png", "Warning matrix data quality dimension icon", icon_data),
        ("prosperity08-action-supply.png", "Suggested action supply regulation icon", icon_profit),
        ("prosperity08-action-cost.png", "Suggested action cost attention icon", icon_cost),
        ("prosperity08-action-logistics.png", "Suggested action logistics efficiency icon", icon_truck),
        ("prosperity08-action-quality.png", "Suggested action quality safety icon", icon_quality),
        ("prosperity08-severity-serious.png", "Serious warning severity icon", lambda img: icon_severity(img, RED, "!")),
        ("prosperity08-severity-warning.png", "Warning severity icon", lambda img: icon_severity(img, ORANGE, "up")),
        ("prosperity08-severity-attention.png", "Attention severity icon", lambda img: icon_severity(img, YELLOW, "?")),
    ]

    assets: list[dict] = []
    icon_entries = []
    for filename, label, drawer in icon_specs:
        entry = save_icon(filename, label, drawer)
        icon_entries.append(entry)
        assets.append(entry)

    background_entries = [
        save_background("prosperity08-bg-page-tech.png", make_page_bg(), "Full-screen dark technology background"),
        save_background("prosperity08-bg-title-frame.png", make_title_frame(), "Header title beam frame"),
        save_background("prosperity08-bg-panel-frame.png", make_frame(520, 260), "Stretchable cyan panel frame"),
        save_background("prosperity08-bg-metric-card.png", make_metric_card(), "Top KPI metric card frame"),
        save_background("prosperity08-bg-center-orbit.png", make_center_orbit(), "Central gauge orbit arcs"),
        save_background("prosperity08-bg-advice-blue.png", make_advice_card(BLUE), "Blue advice card background"),
        save_background("prosperity08-bg-advice-orange.png", make_advice_card(ORANGE), "Orange advice card background"),
        save_background("prosperity08-bg-advice-green.png", make_advice_card(GREEN), "Green advice card background"),
        save_background("prosperity08-bg-advice-purple.png", make_advice_card(PURPLE), "Purple advice card background"),
    ]
    assets.extend(background_entries)
    make_contact_sheet(icon_entries)

    manifest = {
        "generatedAt": "2026-06-12",
        "sourcePrototype": "images/08-蛋业景气预警.png",
        "note": "Generated local assets for screen 08. Icons are individual transparent PNG files.",
        "assets": assets,
        "preview": "preview/prosperity08-icon-contact-sheet.png",
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(icon_entries)} icons and {len(background_entries)} backgrounds in {OUT}")


if __name__ == "__main__":
    main()
