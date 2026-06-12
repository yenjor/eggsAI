from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "quality09"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


CYAN = (73, 232, 255, 255)
BLUE = (73, 150, 255, 255)
DEEP = (2, 18, 43, 255)
GREEN = (103, 237, 151, 255)
GOLD = (255, 202, 86, 255)
ORANGE = (255, 148, 89, 255)
RED = (255, 98, 80, 255)
PURPLE = (140, 129, 255, 255)
WHITE = (232, 252, 255, 255)
MUTED = (146, 203, 236, 255)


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
    ld.ellipse((28, 28, 228, 228), outline=rgba(accent, 150), width=3)
    ld.ellipse((49, 49, 207, 207), fill=(5, 38, 82, 124), outline=rgba(accent, 96), width=2)
    ld.arc((18, 18, 238, 238), 210, 328, fill=rgba(accent, 220), width=7)
    ld.arc((18, 18, 238, 238), 28, 146, fill=rgba(accent, 150), width=6)
    composite_glow(img, layer, blur=10, opacity=0.72)
    return d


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


def draw_shield(d: ImageDraw.ImageDraw, color=CYAN) -> None:
    pts = [(128, 62), (181, 84), (172, 134), (128, 184), (84, 134), (75, 84)]
    d.polygon(pts, fill=rgba(color, 78), outline=rgba(color, 238))
    d.line(pts + [pts[0]], fill=rgba(color, 238), width=6, joint="curve")
    d.line([(104, 124), (122, 144), (154, 104)], fill=WHITE, width=8, joint="curve")


def draw_target(d: ImageDraw.ImageDraw, color=ORANGE) -> None:
    for r, a in [(61, 120), (43, 190), (23, 240)]:
        d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=rgba(color, a), width=5)
    d.line((128, 63, 128, 86), fill=rgba(color, 230), width=5)
    d.line((128, 170, 128, 193), fill=rgba(color, 230), width=5)
    d.line((63, 128, 86, 128), fill=rgba(color, 230), width=5)
    d.line((170, 128, 193, 128), fill=rgba(color, 230), width=5)
    d.ellipse((119, 119, 137, 137), fill=rgba(color, 255))


def draw_flask(d: ImageDraw.ImageDraw, color=BLUE) -> None:
    d.line((110, 69, 146, 69), fill=rgba(color, 235), width=6)
    d.line((118, 73, 118, 105, 88, 168), fill=rgba(color, 235), width=5)
    d.line((138, 73, 138, 105, 168, 168), fill=rgba(color, 235), width=5)
    d.polygon([(96, 145), (160, 145), (176, 178), (80, 178)], fill=rgba(color, 82), outline=rgba(color, 235))
    d.ellipse((111, 132, 126, 147), fill=rgba(GOLD, 245))
    d.ellipse((139, 150, 153, 164), fill=rgba(GREEN, 245))


def draw_diamond(d: ImageDraw.ImageDraw, color=BLUE) -> None:
    pts = [(128, 58), (184, 100), (128, 188), (72, 100)]
    d.polygon(pts, fill=rgba(color, 62), outline=rgba(color, 235))
    d.line(pts + [pts[0]], fill=rgba(color, 235), width=5, joint="curve")
    d.line((72, 100, 184, 100), fill=rgba(WHITE, 170), width=3)
    d.line((99, 100, 128, 188, 157, 100), fill=rgba(WHITE, 150), width=3)
    d.line((99, 100, 128, 58, 157, 100), fill=rgba(WHITE, 130), width=3)


def draw_recall(d: ImageDraw.ImageDraw, color=BLUE) -> None:
    d.arc((75, 77, 181, 183), 32, 320, fill=rgba(color, 240), width=10)
    d.polygon([(176, 76), (195, 85), (178, 100)], fill=rgba(color, 240))
    d.arc((88, 91, 168, 171), 210, 512, fill=rgba(CYAN, 190), width=6)
    d.polygon([(83, 173), (61, 169), (77, 153)], fill=rgba(CYAN, 220))


def icon_kpi_pass(img: Image.Image) -> None:
    d = draw_icon_shell(img, CYAN)
    draw_shield(d, CYAN)


def icon_kpi_trace(img: Image.Image) -> None:
    d = draw_icon_shell(img, ORANGE)
    draw_target(d, ORANGE)


def icon_kpi_loss(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    pts = [(74, 137), (96, 118), (119, 130), (144, 110), (181, 126)]
    glow_line(img, pts, BLUE, 6, 8)
    d.arc((82, 78, 174, 166), 20, 330, fill=rgba(MUTED, 230), width=5)
    d.line((99, 163, 159, 163), fill=rgba(MUTED, 220), width=5)


def icon_kpi_abnormal(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    draw_flask(d, BLUE)


def icon_kpi_brand(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    draw_diamond(d, BLUE)


def icon_kpi_recall(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    draw_recall(d, BLUE)


def icon_node_farm(img: Image.Image) -> None:
    d = draw_icon_shell(img, CYAN)
    d.rectangle((80, 125, 170, 176), fill=rgba(BLUE, 108), outline=rgba(CYAN, 230), width=4)
    d.polygon([(73, 127), (125, 89), (176, 127)], fill=rgba(BLUE, 72), outline=rgba(CYAN, 230))
    d.rectangle((112, 138, 138, 176), fill=rgba(DEEP, 230), outline=rgba(CYAN, 185), width=3)
    d.ellipse((70, 131, 112, 171), fill=rgba(WHITE, 190), outline=rgba(CYAN, 230), width=3)
    d.polygon([(64, 146), (44, 139), (63, 133)], fill=rgba(WHITE, 190), outline=rgba(CYAN, 210))


def icon_node_inspection(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.rounded_rectangle((84, 70, 169, 185), 8, fill=rgba(BLUE, 120), outline=rgba(BLUE, 232), width=4)
    d.rounded_rectangle((105, 59, 151, 84), 8, fill=rgba(CYAN, 170), outline=WHITE, width=3)
    for y in (110, 136):
        d.line((103, y, 151, y), fill=rgba(MUTED, 230), width=4)
    d.line((101, 162, 121, 177, 157, 127), fill=rgba(GREEN, 245), width=7, joint="curve")


def icon_node_warehouse(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.polygon([(75, 102), (128, 68), (181, 102), (181, 177), (75, 177)], fill=rgba(BLUE, 82), outline=rgba(BLUE, 235))
    d.line((75, 102, 181, 102), fill=rgba(CYAN, 210), width=4)
    for x in (95, 123, 151):
        d.rectangle((x, 123, x + 18, 177), fill=rgba(DEEP, 170), outline=rgba(CYAN, 178), width=3)


def icon_node_cold(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.rounded_rectangle((66, 104, 139, 153), 5, fill=rgba(BLUE, 138), outline=rgba(CYAN, 232), width=4)
    d.polygon([(139, 114), (169, 114), (188, 135), (188, 153), (139, 153)], fill=rgba(BLUE, 102), outline=rgba(CYAN, 232))
    for x in (92, 166):
        d.ellipse((x - 12, 145, x + 12, 169), fill=rgba(DEEP, 255), outline=rgba(GOLD, 230), width=4)
    for a in range(0, 180, 60):
        r = math.radians(a)
        x = 127 + math.cos(r) * 20
        y = 93 + math.sin(r) * 20
        d.line((127 - (x - 127), 93 - (y - 93), x, y), fill=WHITE, width=3)


def icon_node_trade(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.line((80, 90, 97, 163, 169, 163), fill=rgba(CYAN, 235), width=7, joint="curve")
    d.line((98, 107, 177, 107, 163, 145, 105, 145), fill=rgba(CYAN, 235), width=5, joint="curve")
    for x in (111, 158):
        d.ellipse((x - 9, 171, x + 9, 189), fill=rgba(GOLD, 235))


def icon_node_customer(img: Image.Image) -> None:
    d = draw_icon_shell(img, BLUE)
    d.ellipse((100, 67, 154, 121), fill=rgba(WHITE, 205), outline=rgba(CYAN, 230), width=4)
    d.pieslice((76, 109, 180, 196), 200, 340, fill=rgba(BLUE, 140), outline=rgba(CYAN, 235), width=5)


def icon_qr(img: Image.Image) -> None:
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((8, 8, 248, 248), 10, fill=(255, 255, 255, 255), outline=(8, 34, 57, 255), width=4)
    rng = random.Random(20260523)
    cell = 8

    def finder(x: int, y: int) -> None:
        d.rectangle((x, y, x + 48, y + 48), fill=(8, 22, 35, 255))
        d.rectangle((x + 8, y + 8, x + 40, y + 40), fill=(255, 255, 255, 255))
        d.rectangle((x + 18, y + 18, x + 30, y + 30), fill=(8, 22, 35, 255))

    finder(28, 28)
    finder(180, 28)
    finder(28, 180)
    for yy in range(28, 220, cell):
        for xx in range(28, 220, cell):
            in_finder = (xx < 84 and yy < 84) or (xx > 172 and yy < 84) or (xx < 84 and yy > 172)
            if in_finder:
                continue
            if rng.random() > 0.58:
                d.rectangle((xx, yy, xx + 5, yy + 5), fill=(17, 27, 38, 255))
    d.ellipse((105, 105, 151, 151), fill=(235, 246, 246, 255), outline=(205, 174, 107, 255), width=3)
    d.text((128, 128), "蛋", fill=(126, 92, 37, 255), font=font(22, True), anchor="mm")


def draw_page_bg() -> dict:
    w, h = 1672, 941
    img = Image.new("RGB", (w, h), (0, 7, 19))
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for r in range(540, 0, -18):
        a = int(56 * (1 - r / 540) ** 1.8)
        d.ellipse((w // 2 - r, -162 - r // 2, w // 2 + r, -162 + r), fill=(0, 149, 255, a))
    for r in range(680, 0, -24):
        a = int(32 * (1 - r / 680) ** 1.7)
        d.ellipse((w // 2 - r, h // 2 - r, w // 2 + r, h // 2 + r), fill=(0, 108, 214, a))
    for x in range(0, w, 56):
        d.line((x, 58, x, h), fill=(57, 198, 255, 18))
    for y in range(0, h, 48):
        d.line((0, y, w, y), fill=(57, 198, 255, 12))
    for i in range(70):
        x = (i * 83) % w
        y = 95 + ((i * 137) % (h - 160))
        d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=(107, 230, 255, 58))
        if i % 4 == 0:
            d.line((x, y, (x + 92) % w, y + 38), fill=(57, 198, 255, 18))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    path = BG_DIR / "quality09-bg-page-tech.png"
    img.save(path)
    return {"file": "backgrounds/quality09-bg-page-tech.png", "width": w, "height": h, "type": "background-png", "label": "full screen dark tech background"}


def draw_title_frame() -> dict:
    w, h = 850, 78
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    left = [(10, 42), (265, 42), (304, 69), (378, 69)]
    right = [(w - 10, 42), (w - 265, 42), (w - 304, 69), (w - 378, 69)]
    d.line(left, fill=rgba(CYAN, 205), width=3)
    d.line(right, fill=rgba(CYAN, 205), width=3)
    for x, flip in [(252, 1), (w - 252, -1)]:
        d.polygon([(x, 43), (x + flip * 74, 43), (x + flip * 93, 56), (x + flip * 22, 56)], fill=(30, 135, 245, 82), outline=rgba(CYAN, 142))
    for x in (390, 422, 454, w - 390, w - 422, w - 454):
        d.line((x, 56, x + 18, 56), fill=rgba(BLUE, 100), width=2)
    composite_glow(img, layer, blur=8, opacity=0.72)
    path = BG_DIR / "quality09-bg-title-frame.png"
    img.save(path)
    return {"file": "backgrounds/quality09-bg-title-frame.png", "width": w, "height": h, "type": "background-png", "label": "header title angular frame"}


def draw_panel_frame(width: int, height: int, name: str) -> dict:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((5, 5, width - 6, height - 6), 7, fill=(4, 29, 64, 215), outline=rgba(CYAN, 132), width=2)
    for x, y, sx, sy in [(5, 5, 1, 1), (width - 6, 5, -1, 1), (5, height - 6, 1, -1), (width - 6, height - 6, -1, -1)]:
        d.line((x, y + 26 * sy, x, y, x + 40 * sx, y), fill=rgba(CYAN, 210), width=3)
    d.line((12, 34, width - 12, 34), fill=rgba(BLUE, 64), width=1)
    composite_glow(img, layer, blur=10, opacity=0.64)
    path = BG_DIR / name
    img.save(path)
    return {"file": f"backgrounds/{name}", "width": width, "height": height, "type": "background-png", "label": name}


def draw_metric_card() -> dict:
    w, h = 320, 86
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((4, 4, w - 5, h - 5), 7, fill=(5, 38, 80, 196), outline=rgba(CYAN, 150), width=2)
    d.line((w - 2, 12, w - 2, h - 12), fill=rgba(CYAN, 92), width=2)
    d.rectangle((5, 5, 80, h - 6), fill=(23, 116, 205, 48))
    composite_glow(img, layer, blur=9, opacity=0.58)
    path = BG_DIR / "quality09-bg-metric-card.png"
    img.save(path)
    return {"file": "backgrounds/quality09-bg-metric-card.png", "width": w, "height": h, "type": "background-png", "label": "metric card background"}


def draw_node_card() -> dict:
    w, h = 150, 136
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((5, 5, w - 6, h - 6), 8, fill=(5, 39, 82, 190), outline=rgba(CYAN, 132), width=2)
    d.line((24, h - 18, w - 24, h - 18), fill=rgba(GREEN, 170), width=2)
    composite_glow(img, layer, blur=8, opacity=0.58)
    path = BG_DIR / "quality09-bg-flow-card.png"
    img.save(path)
    return {"file": "backgrounds/quality09-bg-flow-card.png", "width": w, "height": h, "type": "background-png", "label": "trace flow metric card"}


def make_preview(icon_paths: list[Path]) -> dict:
    cell = 128
    cols = 7
    rows = math.ceil(len(icon_paths) / cols)
    sheet = Image.new("RGB", (cols * cell, rows * cell), (2, 14, 32))
    for idx, path in enumerate(icon_paths):
        icon = Image.open(path).convert("RGBA").resize((92, 92), Image.Resampling.LANCZOS)
        x = (idx % cols) * cell + 18
        y = (idx // cols) * cell + 14
        sheet.paste(icon, (x, y), icon)
    out = PREVIEW_DIR / "quality09-icon-contact-sheet.png"
    sheet.save(out)
    return {"file": "preview/quality09-icon-contact-sheet.png", "width": sheet.width, "height": sheet.height, "type": "background-png", "label": "generated quality09 icon contact sheet"}


icon_defs = [
    ("quality09-kpi-pass.png", "KPI sampling pass rate shield", icon_kpi_pass),
    ("quality09-kpi-trace.png", "KPI trace coverage target", icon_kpi_trace),
    ("quality09-kpi-loss.png", "KPI breakage rate wave", icon_kpi_loss),
    ("quality09-kpi-abnormal.png", "KPI drug residue abnormal flask", icon_kpi_abnormal),
    ("quality09-kpi-brand.png", "KPI brand premium diamond", icon_kpi_brand),
    ("quality09-kpi-recall.png", "KPI recall loop", icon_kpi_recall),
    ("quality09-node-farm.png", "Trace node farm", icon_node_farm),
    ("quality09-node-inspection.png", "Trace node grading inspection", icon_node_inspection),
    ("quality09-node-warehouse.png", "Trace node warehouse", icon_node_warehouse),
    ("quality09-node-cold.png", "Trace node cold chain truck", icon_node_cold),
    ("quality09-node-trade.png", "Trace node trading center", icon_node_trade),
    ("quality09-node-customer.png", "Trace node end customer", icon_node_customer),
    ("quality09-qr-trace.png", "Trace QR code", icon_qr),
]


def main() -> None:
    assets: list[dict] = []
    icon_paths: list[Path] = []
    for name, label, drawer in icon_defs:
        assets.append(save_icon(name, label, drawer))
        icon_paths.append(ICON_DIR / name)
    assets.extend(
        [
            draw_page_bg(),
            draw_title_frame(),
            draw_metric_card(),
            draw_node_card(),
            draw_panel_frame(420, 300, "quality09-bg-panel-frame.png"),
            draw_panel_frame(780, 320, "quality09-bg-center-panel.png"),
            draw_panel_frame(470, 260, "quality09-bg-side-panel.png"),
            make_preview(icon_paths),
        ]
    )
    manifest = {
        "generatedAt": "2026-06-12",
        "sourcePrototype": "images/09-质量安全与品牌价值.png",
        "note": "Generated local assets for screen 09. Icons are individual transparent PNG files.",
        "assets": assets,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"generated {len(assets)} assets in {OUT}")


if __name__ == "__main__":
    main()
