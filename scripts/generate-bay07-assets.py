from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "bay07"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (68, 229, 255, 255)
BLUE = (69, 147, 255, 255)
DEEP = (2, 18, 43, 255)
GREEN = (111, 236, 151, 255)
YELLOW = (255, 211, 74, 255)
ORANGE = (255, 143, 55, 255)
RED = (255, 91, 72, 255)
PURPLE = (158, 108, 255, 255)
WHITE = (235, 252, 255, 255)
MUTED = (143, 198, 231, 255)


def rgba(color: tuple[int, int, int, int] | tuple[int, int, int], alpha: int | None = None):
    if len(color) == 4:
        r, g, b, a = color
    else:
        r, g, b = color
        a = 255
    return (r, g, b, a if alpha is None else alpha)


def hex_rgba(value: str, alpha: int = 255) -> tuple[int, int, int, int]:
    value = value.strip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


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
    composite_glow(img, layer, blur=blur, opacity=0.72)


def draw_icon_shell(img: Image.Image, accent: tuple[int, int, int, int] = CYAN) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((24, 24, 232, 232), outline=rgba(accent, 150), width=3)
    ld.ellipse((44, 44, 212, 212), fill=(6, 35, 73, 110), outline=rgba(accent, 96), width=2)
    ld.arc((18, 18, 238, 238), 204, 328, fill=rgba(accent, 222), width=6)
    ld.arc((18, 18, 238, 238), 24, 142, fill=rgba(accent, 145), width=5)
    composite_glow(img, layer, blur=10, opacity=0.68)
    return d


def save_icon(name: str, label: str, drawer, accent: tuple[int, int, int, int] = CYAN, size: int = 256) -> dict:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    drawer(img, accent)
    path = ICON_DIR / name
    img.save(path)
    return {
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "width": size,
        "height": size,
        "type": "transparent-png-icon",
        "label": label,
    }


def draw_self_sufficiency(img: Image.Image, accent=CYAN) -> None:
    d = draw_icon_shell(img, accent)
    d.arc((72, 72, 184, 184), 205, 50, fill=rgba(GREEN, 245), width=11)
    d.polygon([(176, 87), (198, 92), (181, 108)], fill=rgba(GREEN, 245))
    d.arc((92, 92, 164, 164), 25, 265, fill=rgba(CYAN, 162), width=4)
    d.ellipse((108, 88, 148, 170), fill=(232, 252, 255, 230), outline=rgba(WHITE, 240), width=3)
    d.pieslice((106, 87, 150, 171), 115, 255, fill=(93, 202, 174, 188))
    d.text((128, 129), "%", fill=rgba(DEEP, 235), font=font(26, True), anchor="mm")


def draw_supply_crate(img: Image.Image, accent=BLUE) -> None:
    d = draw_icon_shell(img, accent)
    d.rounded_rectangle((67, 100, 190, 176), 9, fill=(24, 101, 186, 190), outline=rgba(accent, 235), width=5)
    d.polygon([(80, 91), (176, 91), (190, 101), (67, 101)], fill=(77, 190, 250, 136), outline=rgba(CYAN, 210))
    for x in (91, 128, 165):
        d.line((x, 102, x, 175), fill=rgba(WHITE, 92), width=2)
    for y in (123, 148):
        d.line((72, y, 185, y), fill=rgba(WHITE, 82), width=2)
    for x in (96, 134, 164):
        d.ellipse((x - 13, 77, x + 13, 103), fill=(226, 249, 255, 236), outline=rgba(CYAN, 190), width=2)


def draw_consumption(img: Image.Image, accent=BLUE) -> None:
    d = draw_icon_shell(img, accent)
    d.rounded_rectangle((74, 91, 182, 172), 11, fill=(15, 70, 139, 178), outline=rgba(accent, 238), width=5)
    d.line((104, 91, 104, 74, 152, 74, 152, 91), fill=rgba(accent, 238), width=6)
    for i, h in enumerate((35, 55, 73)):
        x = 96 + i * 28
        d.rounded_rectangle((x, 154 - h, x + 16, 154), 4, fill=rgba([GREEN, CYAN, BLUE][i], 214), outline=rgba(WHITE, 110), width=1)
    d.line((93, 163, 165, 163), fill=rgba(WHITE, 154), width=3)


def draw_inventory(img: Image.Image, accent=BLUE) -> None:
    d = draw_icon_shell(img, accent)
    d.polygon([(70, 112), (128, 65), (186, 112)], fill=(60, 155, 232, 100), outline=rgba(accent, 230))
    d.rounded_rectangle((80, 111, 176, 178), 5, fill=(14, 69, 141, 184), outline=rgba(accent, 235), width=5)
    for x in (98, 125, 152):
        d.rectangle((x, 91, x + 18, 112), fill=rgba(CYAN, 126), outline=rgba(WHITE, 110), width=1)
        d.rectangle((x, 132, x + 18, 158), fill=rgba(CYAN, 92), outline=rgba(WHITE, 86), width=1)
    d.line((90, 120, 166, 120), fill=rgba(WHITE, 138), width=3)


def draw_deficit(img: Image.Image, accent=GREEN) -> None:
    d = draw_icon_shell(img, accent)
    pts = [(128, 65), (182, 166), (74, 166)]
    d.polygon(pts, fill=(74, 135, 107, 132), outline=rgba(accent, 245))
    d.line(pts + [pts[0]], fill=rgba(accent, 235), width=5, joint="curve")
    d.text((128, 129), "%", fill=rgba(WHITE, 255), font=font(44, True), anchor="mm")
    d.line((112, 95, 144, 95), fill=rgba(WHITE, 240), width=5)
    d.line((104, 180, 152, 180), fill=rgba(GREEN, 210), width=5)


def draw_contract(img: Image.Image, accent=YELLOW) -> None:
    d = draw_icon_shell(img, accent)
    d.polygon([(128, 62), (178, 84), (169, 139), (128, 186), (87, 139), (78, 84)], fill=(132, 95, 26, 135), outline=rgba(accent, 245))
    d.line([(128, 62), (178, 84), (169, 139), (128, 186), (87, 139), (78, 84), (128, 62)], fill=rgba(accent, 245), width=5, joint="curve")
    d.line((91, 126, 116, 106, 137, 124, 162, 101), fill=rgba(WHITE, 245), width=7, joint="curve")
    d.line((97, 143, 121, 122, 141, 140, 165, 119), fill=rgba(CYAN, 220), width=5, joint="curve")
    d.ellipse((106, 100, 126, 120), fill=rgba(accent, 245))
    d.ellipse((135, 119, 155, 139), fill=rgba(accent, 220))


def draw_supermarket(img: Image.Image, accent=BLUE) -> None:
    d = draw_icon_shell(img, accent)
    d.rounded_rectangle((72, 104, 184, 176), 7, fill=(17, 80, 153, 180), outline=rgba(accent, 230), width=5)
    d.rectangle((85, 134, 111, 176), fill=rgba(CYAN, 76), outline=rgba(CYAN, 160), width=2)
    d.rectangle((124, 124, 168, 152), fill=rgba(GREEN, 95), outline=rgba(WHITE, 110), width=2)
    for i, c in enumerate((RED, YELLOW, GREEN, BLUE)):
        x = 72 + i * 28
        d.pieslice((x, 82, x + 36, 124), 0, 180, fill=rgba(c, 210), outline=rgba(WHITE, 100))
    d.line((66, 82, 190, 82), fill=rgba(WHITE, 160), width=3)


def draw_restaurant(img: Image.Image, accent=GREEN) -> None:
    d = draw_icon_shell(img, accent)
    d.arc((75, 91, 181, 197), 0, 180, fill=rgba(accent, 245), width=9)
    d.line((82, 144, 174, 144), fill=rgba(accent, 235), width=7)
    d.arc((88, 100, 168, 180), 0, 180, fill=rgba(WHITE, 120), width=3)
    d.line((98, 72, 98, 121), fill=rgba(WHITE, 235), width=5)
    d.line((113, 72, 113, 121), fill=rgba(WHITE, 235), width=5)
    d.line((151, 69, 137, 128), fill=rgba(YELLOW, 230), width=5)
    d.line((165, 73, 143, 130), fill=rgba(YELLOW, 230), width=5)


def draw_community(img: Image.Image, accent=GREEN) -> None:
    d = draw_icon_shell(img, accent)
    for x, y, r, c in [(128, 92, 22, GREEN), (92, 119, 18, CYAN), (164, 119, 18, BLUE)]:
        d.ellipse((x - r, y - r, x + r, y + r), fill=rgba(c, 140), outline=rgba(WHITE, 220), width=3)
        d.arc((x - r - 10, y + 12, x + r + 10, y + 68), 188, 352, fill=rgba(c, 230), width=5)
    d.line((94, 154, 162, 154), fill=rgba(WHITE, 110), width=3)


def draw_ecommerce(img: Image.Image, accent=ORANGE) -> None:
    d = draw_icon_shell(img, accent)
    d.rounded_rectangle((89, 66, 167, 188), 12, fill=(21, 78, 137, 188), outline=rgba(CYAN, 220), width=5)
    d.rectangle((100, 86, 156, 146), fill=(3, 30, 64, 214), outline=rgba(CYAN, 118), width=2)
    d.line((106, 161, 150, 161), fill=rgba(WHITE, 128), width=4)
    d.line((109, 111, 122, 131, 149, 98), fill=rgba(accent, 250), width=6, joint="curve")
    d.ellipse((118, 139, 126, 147), fill=rgba(accent, 250))
    d.ellipse((146, 139, 154, 147), fill=rgba(accent, 250))


def draw_city_green(img: Image.Image, accent=GREEN) -> None:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse((42, 42, 214, 214), fill=rgba(accent, 36), outline=rgba(accent, 210), width=4)
    ld.ellipse((82, 82, 174, 174), fill=rgba(accent, 64), outline=rgba(WHITE, 168), width=3)
    ld.ellipse((109, 109, 147, 147), fill=rgba(accent, 238), outline=rgba(WHITE, 245), width=4)
    for r, a in [(34, 90), (62, 52), (92, 28)]:
        ld.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=rgba(accent, a), width=2)
    composite_glow(img, layer, blur=13, opacity=0.82)


def draw_city_purple(img: Image.Image, accent=PURPLE) -> None:
    draw_city_green(img, accent)


def draw_route_main(img: Image.Image, accent=YELLOW) -> None:
    d = ImageDraw.Draw(img)
    pts = [(18, 58), (82, 24), (151, 42), (226, 21)]
    glow_line(img, pts, rgba(accent, 245), 8, 12)
    d.polygon([(225, 21), (207, 10), (212, 34)], fill=rgba(accent, 245))


def draw_route_secondary(img: Image.Image, accent=GREEN) -> None:
    d = ImageDraw.Draw(img)
    pts = [(21, 60), (72, 45), (138, 57), (224, 34)]
    glow_line(img, pts, rgba(accent, 226), 6, 10)
    d.polygon([(224, 34), (206, 24), (211, 47)], fill=rgba(accent, 226))


def draw_background_page() -> dict:
    w, h = 1672, 941
    img = Image.new("RGBA", (w, h), (0, 8, 20, 255))
    px = img.load()
    for y in range(h):
        for x in range(w):
            dx = (x - w * 0.5) / w
            dy = (y - h * 0.45) / h
            glow = max(0, 1 - math.sqrt(dx * dx * 5.6 + dy * dy * 7.8))
            top = max(0, 1 - y / h)
            px[x, y] = (
                int(0 + glow * 9 + top * 2),
                int(9 + glow * 34 + top * 8),
                int(26 + glow * 76 + top * 18),
                255,
            )
    d = ImageDraw.Draw(img)
    random.seed(707)
    for step, alpha in ((40, 24), (80, 18)):
        for x in range(0, w, step):
            d.line((x, 0, x, h), fill=(50, 188, 255, alpha), width=1)
        for y in range(0, h, step):
            d.line((0, y, w, y), fill=(50, 188, 255, alpha), width=1)
    for _ in range(230):
        x = random.randint(0, w)
        y = random.randint(0, h)
        d.ellipse((x, y, x + 2, y + 2), fill=(80, 220, 255, random.randint(42, 160)))
        if random.random() < 0.34:
            x2 = x + random.randint(-70, 70)
            y2 = y + random.randint(-48, 48)
            d.line((x, y, x2, y2), fill=(48, 150, 232, random.randint(18, 64)), width=1)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((w * 0.27, -120, w * 0.73, 280), fill=(0, 127, 255, 62))
    gd.ellipse((w * 0.24, h * 0.32, w * 0.78, h * 0.76), fill=(0, 189, 255, 34))
    gd.ellipse((-180, h * 0.68, w * 0.32, h + 160), fill=(0, 92, 190, 32))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(46)))
    path = BG_DIR / "bay07-bg-page-tech.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": w, "height": h}


def draw_title_frame() -> dict:
    w, h = 920, 86
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.line((0, h - 23, w * 0.27, h - 23, w * 0.33, h - 6), fill=rgba(CYAN, 160), width=2)
    d.line((w, h - 23, w * 0.73, h - 23, w * 0.67, h - 6), fill=rgba(CYAN, 160), width=2)
    d.line((w * 0.33, h - 6, w * 0.67, h - 6), fill=rgba(BLUE, 120), width=2)
    d.polygon([(w * 0.39, 6), (w * 0.61, 6), (w * 0.57, 20), (w * 0.43, 20)], fill=rgba(BLUE, 56), outline=rgba(CYAN, 112))
    for x in (w * 0.275, w * 0.295, w * 0.705, w * 0.725):
        d.line((x, h - 18, x + 22, h - 18), fill=rgba(CYAN, 165), width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.15))
    path = BG_DIR / "bay07-bg-title-frame.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": w, "height": h}


def draw_panel_frame(name: str, width: int, height: int, header: int = 31) -> dict:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, width - 3, height - 3), radius=8, fill=(3, 23, 51, 216), outline=rgba(CYAN, 118), width=2)
    d.rounded_rectangle((8, 8, width - 9, height - 9), radius=5, outline=(48, 152, 230, 72), width=1)
    d.rectangle((4, 4, width - 4, header), fill=(6, 39, 78, 98))
    d.line((13, header, width - 13, header), fill=(68, 202, 255, 56), width=1)
    d.line((0, 20, 56, 20), fill=rgba(CYAN, 154), width=2)
    d.line((width - 56, height - 20, width, height - 20), fill=rgba(CYAN, 112), width=2)
    for x, y, flip in [(8, 8, 1), (width - 8, 8, -1), (8, height - 8, 1), (width - 8, height - 8, -1)]:
        d.arc((x - 6 if flip > 0 else x - 18, y - 6, x + 18 if flip > 0 else x + 6, y + 18), 180 if flip > 0 else 270, 270 if flip > 0 else 360, fill=rgba(CYAN, 180), width=2)
    path = BG_DIR / name
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": width, "height": height}


def draw_metric_card() -> dict:
    w, h = 270, 72
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=6, fill=(3, 27, 61, 210), outline=rgba(CYAN, 112), width=2)
    d.rectangle((4, 3, w - 4, 11), fill=rgba(CYAN, 22))
    d.line((80, 12, 80, h - 12), fill=rgba(CYAN, 52), width=1)
    d.line((w - 2, 14, w - 2, h - 14), fill=rgba(CYAN, 84), width=1)
    path = BG_DIR / "bay07-bg-metric-card.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": w, "height": h}


def draw_map_panel() -> dict:
    w, h = 730, 535
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=8, fill=(3, 22, 49, 218), outline=rgba(CYAN, 112), width=2)
    d.rectangle((4, 4, w - 4, 32), fill=(8, 44, 85, 104))
    random.seed(1707)
    for _ in range(110):
        x = random.randint(18, w - 18)
        y = random.randint(48, h - 18)
        d.ellipse((x, y, x + 2, y + 2), fill=rgba(CYAN, random.randint(28, 118)))
        if random.random() < 0.44:
            x2 = x + random.randint(-75, 75)
            y2 = y + random.randint(-48, 48)
            d.line((x, y, x2, y2), fill=rgba(BLUE, random.randint(18, 58)), width=1)
    d.line((0, 22, 66, 22), fill=rgba(CYAN, 154), width=2)
    d.line((w - 66, h - 22, w, h - 22), fill=rgba(CYAN, 112), width=2)
    path = BG_DIR / "bay07-bg-map-panel-tech.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": w, "height": h}


def make_preview(icons: list[dict]) -> dict:
    cell_w, cell_h = 160, 180
    cols = 6
    rows = math.ceil(len(icons) / cols)
    img = Image.new("RGBA", (cols * cell_w, rows * cell_h), (3, 14, 34, 255))
    d = ImageDraw.Draw(img)
    for index, item in enumerate(icons):
        x = (index % cols) * cell_w
        y = (index // cols) * cell_h
        d.rounded_rectangle((x + 8, y + 8, x + cell_w - 8, y + cell_h - 8), 10, fill=(5, 34, 70, 255), outline=rgba(CYAN, 90), width=1)
        icon = Image.open(ROOT / item["file"]).convert("RGBA").resize((96, 96), Image.Resampling.LANCZOS)
        img.alpha_composite(icon, (x + 32, y + 22))
        d.text((x + cell_w / 2, y + 136), item["label"], fill=WHITE, font=font(14), anchor="mm")
    path = PREVIEW_DIR / "bay07-icon-contact-sheet.png"
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": img.width, "height": img.height}


def main() -> None:
    icons = [
        save_icon("bay07-metric-self-sufficiency.png", "self sufficiency", draw_self_sufficiency, GREEN),
        save_icon("bay07-metric-daily-supply.png", "daily supply", draw_supply_crate, BLUE),
        save_icon("bay07-metric-daily-consumption.png", "daily consumption", draw_consumption, BLUE),
        save_icon("bay07-metric-inventory-days.png", "inventory days", draw_inventory, BLUE),
        save_icon("bay07-metric-deficit.png", "future deficit", draw_deficit, GREEN),
        save_icon("bay07-metric-contract.png", "contract rate", draw_contract, YELLOW),
        save_icon("bay07-channel-supermarket.png", "supermarket", draw_supermarket, BLUE),
        save_icon("bay07-channel-restaurant.png", "restaurant", draw_restaurant, GREEN),
        save_icon("bay07-channel-community.png", "community", draw_community, GREEN),
        save_icon("bay07-channel-ecommerce.png", "ecommerce", draw_ecommerce, ORANGE),
        save_icon("bay07-map-city-green.png", "city green", draw_city_green, GREEN),
        save_icon("bay07-map-city-purple.png", "city purple", draw_city_purple, PURPLE),
        save_icon("bay07-flow-main-arrow.png", "main flow", draw_route_main, YELLOW),
        save_icon("bay07-flow-secondary-arrow.png", "secondary flow", draw_route_secondary, GREEN),
    ]
    backgrounds = [
        draw_background_page(),
        draw_title_frame(),
        draw_panel_frame("bay07-bg-panel-frame.png", 520, 320),
        draw_panel_frame("bay07-bg-table-panel.png", 510, 220),
        draw_metric_card(),
        draw_map_panel(),
    ]
    preview = make_preview(icons)
    manifest = {
        "screen": "07",
        "name": "Greater Bay Area supply production sales trend",
        "icons": icons,
        "backgrounds": backgrounds,
        "preview": preview,
    }
    manifest_path = OUT / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
