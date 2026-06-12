from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "trade06"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (67, 221, 255, 255)
BLUE = (41, 133, 255, 255)
DEEP = (1, 16, 38, 255)
GOLD = (255, 198, 56, 255)
ORANGE = (255, 137, 43, 255)
GREEN = (103, 232, 148, 255)
PURPLE = (145, 99, 255, 255)
RED = (255, 92, 70, 255)
WHITE = (232, 249, 255, 255)


def rgba(color, alpha=None):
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


def glow(base: Image.Image, layer: Image.Image, blur: int = 12, opacity: float = 0.72) -> None:
    halo = layer.filter(ImageFilter.GaussianBlur(blur))
    alpha = halo.getchannel("A").point(lambda p: int(p * opacity))
    halo.putalpha(alpha)
    base.alpha_composite(halo)
    base.alpha_composite(layer)


def draw_ring(img: Image.Image, accent=CYAN) -> ImageDraw.ImageDraw:
    d = ImageDraw.Draw(img)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    size = img.size[0]
    pad = size * 0.1
    ld.ellipse((pad, pad, size - pad, size - pad), outline=rgba(accent, 170), width=max(2, size // 64))
    ld.ellipse((pad * 1.32, pad * 1.32, size - pad * 1.32, size - pad * 1.32), outline=rgba(WHITE, 80), width=max(1, size // 96))
    ld.arc((pad * 0.76, pad * 0.76, size - pad * 0.76, size - pad * 0.76), 205, 322, fill=rgba(accent, 220), width=max(3, size // 46))
    ld.arc((pad * 0.76, pad * 0.76, size - pad * 0.76, size - pad * 0.76), 22, 142, fill=rgba(accent, 130), width=max(3, size // 46))
    glow(img, layer, blur=max(8, size // 18), opacity=0.8)
    d.ellipse((pad * 2.12, pad * 2.12, size - pad * 2.12, size - pad * 2.12), fill=(5, 35, 76, 118), outline=rgba(accent, 126), width=max(1, size // 96))
    return d


def line_glow(img: Image.Image, pts, fill, width=6, blur=8):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.line(pts, fill=fill, width=width, joint="curve")
    glow(img, layer, blur=blur, opacity=0.68)


def save_icon(name: str, drawer, label: str, accent=CYAN, size=256) -> dict:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    drawer(img, accent)
    path = ICON_DIR / name
    img.save(path)
    return {
        "name": label,
        "file": str(path.relative_to(ROOT)).replace("\\", "/"),
        "size": [size, size],
        "transparent": True,
        "type": "icon-png",
    }


def icon_gmv(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    bars = [(78, 150, 102, 184), (116, 124, 140, 184), (154, 98, 178, 184)]
    for box in bars:
        d.rounded_rectangle(box, 4, fill=(31, 118, 222, 178), outline=rgba(accent, 230), width=4)
    d.line((68, 184, 190, 184), fill=rgba(WHITE, 210), width=4)
    line_glow(img, [(73, 118), (107, 96), (134, 108), (181, 72)], rgba(GOLD, 240), 5)
    d.polygon([(181, 72), (171, 76), (179, 84)], fill=rgba(GOLD, 255))


def icon_checklist(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    d.rounded_rectangle((70, 76, 186, 182), 10, fill=(20, 86, 164, 138), outline=rgba(accent, 235), width=5)
    d.rounded_rectangle((103, 60, 153, 82), 8, fill=(5, 38, 82, 235), outline=rgba(WHITE, 190), width=3)
    for y in (106, 136, 164):
        d.rectangle((88, y - 8, 104, y + 8), outline=rgba(GOLD, 230), width=3)
        d.line((116, y, 166, y), fill=rgba(WHITE, 190), width=4)
    d.line((90, 106, 96, 113, 108, 97), fill=rgba(GREEN, 255), width=4)


def icon_inventory(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    d.polygon([(70, 107), (128, 70), (187, 107), (187, 176), (70, 176)], fill=(11, 79, 149, 132), outline=rgba(accent, 235))
    d.line((70, 107, 187, 107), fill=rgba(WHITE, 185), width=4)
    d.rounded_rectangle((97, 127, 159, 176), 8, fill=(13, 49, 98, 210), outline=rgba(GOLD, 238), width=4)
    d.arc((106, 118, 150, 160), 200, 340, fill=rgba(GOLD, 245), width=5)
    d.ellipse((122, 143, 134, 155), fill=rgba(CYAN, 255))


def icon_transfer(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    for r, alpha in ((60, 76), (42, 108), (24, 155)):
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=rgba(accent, alpha), width=3)
    for a in (25, 155, 270):
        rad = math.radians(a)
        x = 128 + math.cos(rad) * 62
        y = 128 + math.sin(rad) * 62
        line_glow(img, [(128, 128), (x, y)], rgba(GOLD if a != 155 else GREEN, 220), 4, 6)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(4, 24, 54, 235), outline=rgba(WHITE, 230), width=3)
    d.ellipse((106, 106, 150, 150), fill=rgba(accent, 170), outline=rgba(WHITE, 245), width=4)


def icon_shield(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    pts = [(128, 64), (179, 84), (171, 137), (128, 185), (85, 137), (77, 84)]
    d.polygon(pts, fill=(20, 92, 120, 164), outline=rgba(accent, 240))
    d.line(pts + [pts[0]], fill=rgba(accent, 240), width=5, joint="curve")
    d.line((104, 127, 123, 146, 156, 107), fill=rgba(WHITE, 255), width=8, joint="curve")


def icon_bell(img: Image.Image, accent=ORANGE) -> None:
    d = draw_ring(img, accent)
    d.arc((82, 72, 174, 176), 190, 350, fill=rgba(accent, 255), width=7)
    d.rounded_rectangle((88, 126, 168, 172), 18, fill=(132, 49, 25, 142), outline=rgba(accent, 240), width=5)
    d.line((78, 172, 178, 172), fill=rgba(WHITE, 220), width=5)
    d.ellipse((116, 178, 140, 202), fill=rgba(GOLD, 255))
    d.line((128, 64, 128, 78), fill=rgba(WHITE, 210), width=5)


def icon_rank(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    for idx, (x, h, c) in enumerate(((84, 54, GOLD), (120, 78, CYAN), (156, 42, GREEN)), 1):
        d.rounded_rectangle((x, 180 - h, x + 25, 182), 5, fill=rgba(c, 185), outline=rgba(c, 255), width=3)
        d.text((x + 5, 183), str(idx), font=font(20, True), fill=rgba(WHITE, 230))
    d.line((72, 182, 190, 182), fill=rgba(WHITE, 190), width=4)


def icon_route(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    pts = [(70, 162), (104, 96), (145, 142), (186, 84)]
    line_glow(img, pts, rgba(accent, 240), 6, 10)
    for x, y in pts:
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(4, 28, 62, 240), outline=rgba(GOLD, 255), width=4)
    d.polygon([(186, 84), (173, 87), (183, 97)], fill=rgba(GOLD, 255))


def icon_hub(img: Image.Image, accent=GOLD) -> None:
    d = draw_ring(img, accent)
    for r, alpha in ((62, 72), (46, 110), (30, 156)):
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=rgba(accent, alpha), width=3)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        d.line((128, 128, 128 + math.cos(rad) * 64, 128 + math.sin(rad) * 64), fill=rgba(accent, 78), width=2)
    d.ellipse((102, 102, 154, 154), fill=rgba(accent, 178), outline=rgba(WHITE, 245), width=5)
    d.ellipse((119, 119, 137, 137), fill=rgba(WHITE, 255))


def icon_supply(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    d.ellipse((95, 86, 161, 160), fill=(22, 106, 171, 168), outline=rgba(accent, 245), width=5)
    d.ellipse((116, 54, 142, 96), fill=rgba(WHITE, 210), outline=rgba(accent, 220), width=3)
    d.arc((78, 117, 178, 204), 200, 340, fill=rgba(GOLD, 255), width=6)
    d.line((84, 161, 70, 155, 76, 174), fill=rgba(GOLD, 255), width=6)
    d.line((172, 161, 186, 155, 180, 174), fill=rgba(GOLD, 255), width=6)


def icon_contract(img: Image.Image, accent=CYAN) -> None:
    d = draw_ring(img, accent)
    d.rounded_rectangle((82, 64, 172, 190), 8, fill=(15, 68, 133, 150), outline=rgba(accent, 230), width=5)
    for y in (95, 122, 150):
        d.line((99, y, 153, y), fill=rgba(WHITE, 180), width=4)
    d.line((104, 168, 122, 184, 156, 145), fill=rgba(GREEN, 255), width=7, joint="curve")


def icon_center_text(text: str):
    def draw(img: Image.Image, accent=CYAN) -> None:
        d = draw_ring(img, accent)
        d.ellipse((86, 86, 170, 170), fill=rgba(accent, 126), outline=rgba(WHITE, 240), width=5)
        d.ellipse((108, 108, 148, 148), fill=(255, 255, 255, 52), outline=rgba(accent, 250), width=4)
        bbox = d.textbbox((0, 0), text, font=font(38, True))
        d.text(((256 - bbox[2]) / 2, 184), text, font=font(38, True), fill=rgba(WHITE, 255), stroke_width=2, stroke_fill=rgba(accent, 160))

    return draw


def draw_panel_frame(width: int, height: int, filename: str) -> dict:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, width - 3, height - 3), 8, fill=(2, 26, 59, 204), outline=rgba(CYAN, 126), width=2)
    d.rounded_rectangle((9, 10, width - 10, height - 10), 6, outline=rgba(BLUE, 70), width=1)
    for x, y, sx, sy in ((2, 2, 34, 1), (width - 36, 2, width - 3, 1), (2, height - 3, 34, height - 2), (width - 36, height - 3, width - 3, height - 2)):
        d.line((x, y, sx, sy), fill=rgba(CYAN, 230), width=3)
    for _ in range(90):
        x = random.randrange(0, width)
        y = random.randrange(0, height)
        d.point((x, y), fill=rgba(CYAN, random.randrange(20, 80)))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((2, 2, width - 3, height - 3), 8, outline=rgba(CYAN, 135), width=2)
    glow(img, layer, blur=10, opacity=0.48)
    path = BG_DIR / filename
    img.save(path)
    return {"name": filename, "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [width, height], "type": "background-png"}


def draw_page_bg() -> dict:
    width, height = 1672, 941
    img = Image.new("RGB", (width, height), (0, 8, 21))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(height):
        alpha = y / height
        d.line((0, y, width, y), fill=(0, int(14 + alpha * 22), int(35 + alpha * 35), 255))
    for x in range(0, width, 38):
        d.line((x, 0, x, height), fill=(42, 185, 255, 16))
    for y in range(0, height, 38):
        d.line((0, y, width, y), fill=(42, 185, 255, 12))
    for _ in range(260):
        x = random.randrange(0, width)
        y = random.randrange(0, height)
        r = random.choice((1, 1, 2))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(80, 213, 255, random.randrange(30, 110)))
    for _ in range(70):
        x1 = random.randrange(0, width)
        y1 = random.randrange(70, height)
        x2 = x1 + random.randrange(-90, 90)
        y2 = y1 + random.randrange(-70, 70)
        d.line((x1, y1, x2, y2), fill=(60, 180, 255, random.randrange(18, 48)), width=1)
    d.ellipse((460, 120, 1220, 830), fill=(0, 112, 210, 30))
    d.ellipse((625, 206, 1028, 670), fill=(32, 202, 255, 28))
    img = img.filter(ImageFilter.GaussianBlur(0.2))
    path = BG_DIR / "trade06-bg-page-tech.png"
    img.save(path)
    return {"name": "page tech background", "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [width, height], "type": "background-png"}


def draw_title_frame() -> dict:
    width, height = 620, 76
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(20, 34), (180, 34), (198, 45), (310, 45), (328, 34), (500, 34), (520, 25), (600, 25)]
    d.line(pts, fill=rgba(CYAN, 210), width=2)
    d.line([(20, 42), (175, 42), (195, 53), (422, 53), (444, 42), (600, 42)], fill=rgba(BLUE, 120), width=2)
    for x in (245, 255, 265, 430, 440, 450):
        d.line((x, 47, x + 14, 47), fill=rgba(CYAN, 150), width=1)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).line(pts, fill=rgba(CYAN, 230), width=3)
    glow(img, layer, blur=8, opacity=0.72)
    path = BG_DIR / "trade06-bg-title-frame.png"
    img.save(path)
    return {"name": "title frame", "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [width, height], "type": "background-png"}


def draw_metric_card() -> dict:
    width, height = 296, 78
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((1, 1, width - 2, height - 2), 6, fill=(2, 28, 62, 212), outline=rgba(CYAN, 106), width=2)
    d.rectangle((3, 3, width - 4, 28), fill=(14, 73, 132, 46))
    d.line((1, 1, 36, 1), fill=rgba(CYAN, 220), width=2)
    d.line((width - 36, height - 2, width - 2, height - 2), fill=rgba(CYAN, 210), width=2)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((1, 1, width - 2, height - 2), 6, outline=rgba(CYAN, 120), width=2)
    glow(img, layer, blur=8, opacity=0.5)
    path = BG_DIR / "trade06-bg-metric-card.png"
    img.save(path)
    return {"name": "metric card frame", "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [width, height], "type": "background-png"}


def draw_map_grid() -> dict:
    width, height = 760, 535
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle((0, 0, width - 1, height - 1), 8, fill=(2, 22, 50, 138), outline=rgba(CYAN, 90), width=2)
    for x in range(-height, width, 36):
        d.line((x, 0, x + height, height), fill=(76, 202, 255, 18), width=1)
    for x in range(0, width + height, 48):
        d.line((x, 0, x - height, height), fill=(76, 202, 255, 11), width=1)
    for r, a in ((92, 64), (142, 42), (198, 28), (258, 20)):
        d.ellipse((width / 2 - r, height / 2 - r, width / 2 + r, height / 2 + r), outline=(255, 194, 64, a), width=1)
    path = BG_DIR / "trade06-bg-map-grid.png"
    img.save(path)
    return {"name": "map grid texture", "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [width, height], "type": "background-png"}


def make_preview(icon_paths: list[Path]) -> dict:
    cell = 120
    cols = 8
    rows = math.ceil(len(icon_paths) / cols)
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (2, 13, 32, 255))
    for idx, path in enumerate(icon_paths):
        icon = Image.open(path).convert("RGBA").resize((86, 86), Image.Resampling.LANCZOS)
        x = (idx % cols) * cell + 17
        y = (idx // cols) * cell + 10
        sheet.alpha_composite(icon, (x, y))
    path = PREVIEW_DIR / "trade06-icon-contact-sheet.png"
    sheet.convert("RGB").save(path)
    return {"name": "icon contact sheet", "file": str(path.relative_to(ROOT)).replace("\\", "/"), "size": [sheet.width, sheet.height], "type": "preview-png"}


def main() -> None:
    random.seed(608)
    icon_defs = [
        ("trade06-metric-gmv.png", icon_gmv, "GMV metric"),
        ("trade06-metric-order.png", icon_checklist, "Order metric"),
        ("trade06-metric-inventory.png", icon_inventory, "Inventory metric"),
        ("trade06-metric-transfer.png", icon_transfer, "Cross-center transfer metric"),
        ("trade06-metric-contract.png", icon_shield, "Contract rate metric"),
        ("trade06-metric-alert.png", icon_bell, "Emergency alert metric", ORANGE),
        ("trade06-ranking.png", icon_rank, "Ranking icon"),
        ("trade06-route-flow.png", icon_route, "Route flow icon"),
        ("trade06-supply-cover.png", icon_supply, "Supply cover icon"),
        ("trade06-contract-doc.png", icon_contract, "Contract document icon"),
        ("trade06-center-huanan.png", icon_center_text("南"), "Huanan center", GOLD),
        ("trade06-center-huadong.png", icon_center_text("东"), "Huadong center", BLUE),
        ("trade06-center-huabei.png", icon_center_text("北"), "Huabei center", GREEN),
        ("trade06-center-dongbei.png", icon_center_text("北"), "Dongbei center", PURPLE),
        ("trade06-center-huazhong.png", icon_center_text("中"), "Huazhong center", ORANGE),
        ("trade06-map-hub-gold.png", icon_hub, "Gold hub marker", GOLD),
        ("trade06-map-hub-blue.png", icon_hub, "Blue hub marker", BLUE),
    ]
    assets: list[dict] = []
    icon_paths: list[Path] = []
    for item in icon_defs:
        name, drawer, label, *accent = item
        assets.append(save_icon(name, drawer, label, accent[0] if accent else CYAN))
        icon_paths.append(ICON_DIR / name)

    assets.extend(
        [
            draw_page_bg(),
            draw_title_frame(),
            draw_metric_card(),
            draw_panel_frame(420, 278, "trade06-bg-panel-frame.png"),
            draw_panel_frame(496, 210, "trade06-bg-table-panel.png"),
            draw_panel_frame(310, 228, "trade06-bg-center-card.png"),
            draw_map_grid(),
            make_preview(icon_paths),
        ]
    )

    manifest = {
        "generatedAt": "2026-06-12",
        "sourcePrototype": "images/06-五大交易中心一张网.png",
        "note": "Generated local assets for screen 06. Icons are separate transparent PNG files.",
        "assets": assets,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"generated {len(assets)} assets in {OUT}")


if __name__ == "__main__":
    main()
