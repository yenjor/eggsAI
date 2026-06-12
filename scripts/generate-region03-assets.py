from __future__ import annotations

import json
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "generated" / "region03"
ICON_DIR = OUT / "icons"
BG_DIR = OUT / "backgrounds"
PREVIEW_DIR = OUT / "preview"

for folder in (ICON_DIR, BG_DIR, PREVIEW_DIR):
    folder.mkdir(parents=True, exist_ok=True)


def rgba(hex_color: str, alpha: int = 255) -> tuple[int, int, int, int]:
    value = hex_color.strip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4)) + (alpha,)


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for candidate in candidates:
        try:
            return ImageFont.truetype(candidate, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def add_glow(base: Image.Image, mask_drawer, color: tuple[int, int, int, int], blur: int = 10) -> None:
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)
    mask_drawer(draw)
    glow = Image.eval(glow.filter(ImageFilter.GaussianBlur(blur)), lambda px: min(px, color[3]))
    tinted = Image.new("RGBA", base.size, color)
    tinted.putalpha(glow.getchannel("A"))
    base.alpha_composite(tinted)


def downsample(img: Image.Image, scale: int) -> Image.Image:
    if scale <= 1:
        return img
    return img.resize((img.width // scale, img.height // scale), Image.Resampling.LANCZOS)


def make_icon(name: str, painter, size: int = 128) -> dict[str, str | int]:
    scale = 3
    img = Image.new("RGBA", (size * scale, size * scale), (0, 0, 0, 0))
    painter(img, scale)
    img = downsample(img, scale)
    path = ICON_DIR / name
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": size, "height": size, "transparent": True}


def make_background(name: str, width: int, height: int, painter) -> dict[str, str | int]:
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    painter(img)
    path = BG_DIR / name
    img.save(path)
    return {"file": str(path.relative_to(ROOT)).replace("\\", "/"), "width": width, "height": height}


def sxy(values, scale):
    return tuple(round(v * scale) for v in values)


def chicken_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    add_glow(img, lambda g: g.ellipse(sxy((18, 34, 108, 96), scale), fill=(255, 255, 255, 255)), rgba("8fefff", 170), 18 * scale)
    d.ellipse(sxy((32, 42, 92, 86), scale), fill=rgba("aee8ee", 235), outline=rgba("e7ffff", 255), width=2 * scale)
    d.ellipse(sxy((72, 30, 102, 60), scale), fill=rgba("c7f5f8", 245), outline=rgba("efffff", 255), width=2 * scale)
    d.polygon([sxy((96, 45), scale), sxy((112, 50), scale), sxy((97, 57), scale)], fill=rgba("d8fbff", 245))
    d.ellipse(sxy((86, 41, 91, 46), scale), fill=rgba("0d2538", 255))
    for pts in [
        ((37, 43), (17, 33), (25, 58)),
        ((34, 54), (13, 48), (27, 69)),
        ((37, 65), (18, 76), (42, 76)),
    ]:
        d.polygon([sxy(p, scale) for p in pts], fill=rgba("8cdce8", 215), outline=rgba("dffcff", 230))
    for x in (50, 70):
        d.line(sxy((x, 85, x - 5, 106), scale), fill=rgba("9ed0de", 230), width=3 * scale)
        d.line(sxy((x - 5, 106, x - 15, 108), scale), fill=rgba("9ed0de", 230), width=2 * scale)
        d.line(sxy((x - 5, 106, x + 5, 109), scale), fill=rgba("9ed0de", 230), width=2 * scale)


def egg_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    add_glow(img, lambda g: g.ellipse(sxy((30, 18, 98, 110), scale), fill=(255, 255, 255, 255)), rgba("ffffff", 140), 14 * scale)
    for i in range(22):
        pad = i * 1.25
        shade = 246 - i * 5
        d.ellipse(sxy((35 + pad, 16 + pad, 99 - pad, 112 - pad), scale), fill=(shade, shade, min(255, shade + 10), 246))
    d.arc(sxy((28, 12, 94, 116), scale), 104, 256, fill=rgba("25314c", 110), width=10 * scale)
    d.ellipse(sxy((47, 28, 65, 45), scale), fill=rgba("ffffff", 180))


def cube_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    add_glow(img, lambda g: g.polygon([sxy((64, 18), scale), sxy((104, 41), scale), sxy((104, 88), scale), sxy((64, 111), scale), sxy((24, 88), scale), sxy((24, 41), scale)], fill=(255, 255, 255, 255)), rgba("4ccfff", 190), 13 * scale)
    top = [sxy(p, scale) for p in ((64, 18), (104, 41), (64, 64), (24, 41))]
    left = [sxy(p, scale) for p in ((24, 41), (64, 64), (64, 111), (24, 88))]
    right = [sxy(p, scale) for p in ((104, 41), (64, 64), (64, 111), (104, 88))]
    d.polygon(top, fill=rgba("6fdcff", 235), outline=rgba("caffff", 250))
    d.polygon(left, fill=rgba("1a74dc", 235), outline=rgba("78e8ff", 245))
    d.polygon(right, fill=rgba("0f53b7", 235), outline=rgba("78e8ff", 245))
    d.line(sxy((44, 52, 44, 75, 64, 86), scale), fill=rgba("b7f9ff", 180), width=2 * scale)
    d.line(sxy((84, 52, 84, 75, 64, 86), scale), fill=rgba("b7f9ff", 180), width=2 * scale)


def tag_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    pts = [(36, 28), (96, 28), (104, 36), (104, 95), (94, 105), (34, 105), (24, 95), (24, 39)]
    add_glow(img, lambda g: g.polygon([sxy(p, scale) for p in pts], fill=(255, 255, 255, 255)), rgba("ffb347", 210), 14 * scale)
    d.polygon([sxy(p, scale) for p in pts], fill=rgba("ffb33f", 245), outline=rgba("ffe49b", 255))
    d.ellipse(sxy((78, 38, 90, 50), scale), fill=rgba("112445", 255))
    d.line(sxy((48, 48, 82, 82), scale), fill=rgba("6f3500", 155), width=5 * scale)
    d.text(sxy((45, 55), scale), "5", font=font(27 * scale, True), fill=rgba("24324b", 245))


def shield_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    pts = [(64, 16), (103, 32), (99, 70), (88, 95), (64, 113), (40, 95), (29, 70), (25, 32)]
    add_glow(img, lambda g: g.polygon([sxy(p, scale) for p in pts], fill=(255, 255, 255, 255)), rgba("ff5b4d", 180), 13 * scale)
    d.polygon([sxy(p, scale) for p in pts], fill=rgba("14243c", 245), outline=rgba("ff8a72", 255))
    d.polygon([sxy(p, scale) for p in ((64, 26), (91, 37), (88, 66), (80, 87), (64, 101), (48, 87), (40, 66), (37, 37))], fill=rgba("29142b", 210), outline=rgba("ff6a57", 245))
    d.line(sxy((64, 45, 64, 72), scale), fill=rgba("ffd0b8", 255), width=6 * scale)
    d.ellipse(sxy((60, 81, 68, 89), scale), fill=rgba("ffd0b8", 255))


def pie_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    add_glow(img, lambda g: g.ellipse(sxy((22, 22, 106, 106), scale), fill=(255, 255, 255, 255)), rgba("60d8ff", 160), 12 * scale)
    box = sxy((25, 25, 103, 103), scale)
    d.pieslice(box, -90, 25, fill=rgba("6af0b1", 245), outline=rgba("caffff", 220))
    d.pieslice(box, 25, 150, fill=rgba("4a8fff", 245), outline=rgba("caffff", 220))
    d.pieslice(box, 150, 260, fill=rgba("3ec4d9", 245), outline=rgba("caffff", 220))
    d.pieslice(box, 260, 270, fill=rgba("ffd14b", 245), outline=rgba("caffff", 220))
    d.ellipse(sxy((49, 49, 79, 79), scale), fill=rgba("062244", 250), outline=rgba("b9fbff", 180))


def target_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    add_glow(img, lambda g: g.ellipse(sxy((34, 34, 94, 94), scale), fill=(255, 255, 255, 255)), rgba("ff4a35", 210), 14 * scale)
    for box, color, width in [
        ((34, 34, 94, 94), "ff3e2e", 5),
        ((44, 44, 84, 84), "ffffff", 4),
        ((54, 54, 74, 74), "ff3e2e", 0),
    ]:
        if width:
            d.ellipse(sxy(box, scale), outline=rgba(color, 245), width=width * scale)
        else:
            d.ellipse(sxy(box, scale), fill=rgba(color, 245))


def alert_icon(img: Image.Image, scale: int) -> None:
    d = ImageDraw.Draw(img)
    pts = [(64, 22), (109, 100), (19, 100)]
    add_glow(img, lambda g: g.polygon([sxy(p, scale) for p in pts], fill=(255, 255, 255, 255)), rgba("ff7b31", 175), 12 * scale)
    d.polygon([sxy(p, scale) for p in pts], fill=rgba("3a1f1b", 230), outline=rgba("ff8b48", 255))
    d.line(sxy((64, 47, 64, 76), scale), fill=rgba("ffd0a5", 255), width=6 * scale)
    d.ellipse(sxy((60, 84, 68, 92), scale), fill=rgba("ffd0a5", 255))


def flow_arrow(img: Image.Image, scale: int, color: str) -> None:
    d = ImageDraw.Draw(img)
    c = rgba(color, 245)
    add_glow(img, lambda g: g.line(sxy((16, 64, 104, 64), scale), fill=(255, 255, 255, 255), width=5 * scale), c, 10 * scale)
    d.line(sxy((18, 64, 102, 64), scale), fill=c, width=4 * scale)
    d.polygon([sxy(p, scale) for p in ((96, 48), (116, 64), (96, 80))], fill=c)


def page_bg(img: Image.Image) -> None:
    w, h = img.size
    base = Image.new("RGBA", img.size, rgba("000915", 255))
    img.alpha_composite(base)
    d = ImageDraw.Draw(img)
    random.seed(303)
    for step, alpha in ((38, 34), (76, 24)):
        for x in range(0, w, step):
            d.line((x, 0, x, h), fill=rgba("126eaf", alpha), width=1)
        for y in range(0, h, step):
            d.line((0, y, w, y), fill=rgba("126eaf", alpha), width=1)
    for _ in range(180):
        x = random.randint(0, w)
        y = random.randint(0, h)
        d.ellipse((x, y, x + 2, y + 2), fill=rgba("56d6ff", random.randint(35, 150)))
        if random.random() < 0.32:
            x2 = x + random.randint(-70, 70)
            y2 = y + random.randint(-40, 40)
            d.line((x, y, x2, y2), fill=rgba("1b8fe8", random.randint(20, 65)), width=1)
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((w * 0.28, -120, w * 0.72, 270), fill=rgba("007bff", 72))
    gd.ellipse((w * 0.38, h * 0.36, w * 0.72, h * 0.75), fill=rgba("00c7ff", 44))
    gd.ellipse((-180, h * 0.62, w * 0.34, h + 150), fill=rgba("0060bf", 34))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(42)))
    vignette = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vignette)
    vd.rectangle((0, 0, w, h), outline=rgba("0bbdff", 90), width=2)
    vd.rectangle((0, 0, w, h), fill=rgba("000000", 0))
    img.alpha_composite(vignette)


def panel_bg(img: Image.Image) -> None:
    w, h = img.size
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((3, 3, w - 4, h - 4), radius=8, fill=rgba("041d3f", 205), outline=rgba("1fc8ff", 135), width=2)
    d.rounded_rectangle((8, 8, w - 9, h - 9), radius=5, outline=rgba("0a6bc6", 80), width=1)
    d.line((0, 24, 60, 24), fill=rgba("63ecff", 155), width=2)
    d.line((w - 60, h - 25, w, h - 25), fill=rgba("63ecff", 120), width=2)
    for i in range(7):
        x = 16 + i * 36
        d.line((x, h - 12, x + 18, h - 12), fill=rgba("1ca1ff", 32), width=1)


def metric_bg(img: Image.Image) -> None:
    w, h = img.size
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=5, fill=rgba("051f44", 215), outline=rgba("16baff", 135), width=2)
    d.rectangle((0, 0, w, 8), fill=rgba("31cfff", 26))
    d.line((w - 2, 14, w - 2, h - 14), fill=rgba("1fcfff", 90), width=1)
    d.line((82, 12, 82, h - 12), fill=rgba("176cff", 55), width=1)


def title_frame(img: Image.Image) -> None:
    w, h = img.size
    d = ImageDraw.Draw(img)
    d.line((0, h - 20, w * 0.28, h - 20, w * 0.34, h - 4), fill=rgba("4be6ff", 160), width=2)
    d.line((w, h - 20, w * 0.72, h - 20, w * 0.66, h - 4), fill=rgba("4be6ff", 160), width=2)
    d.line((w * 0.34, h - 4, w * 0.66, h - 4), fill=rgba("1a76ff", 95), width=2)
    for x in (w * 0.27, w * 0.29, w * 0.71, w * 0.73):
        d.line((x, h - 16, x + 18, h - 16), fill=rgba("4be6ff", 165), width=3)
    d.polygon([(w * 0.39, 6), (w * 0.61, 6), (w * 0.57, 18), (w * 0.43, 18)], fill=rgba("0e67c8", 54), outline=rgba("45dcff", 105))


def map_grid_bg(img: Image.Image) -> None:
    w, h = img.size
    d = ImageDraw.Draw(img)
    random.seed(53)
    for _ in range(120):
        x = random.randint(0, w)
        y = random.randint(0, h)
        d.ellipse((x, y, x + 2, y + 2), fill=rgba("49d6ff", random.randint(35, 120)))
        if random.random() < 0.45:
            x2 = x + random.randint(-90, 90)
            y2 = y + random.randint(-60, 60)
            d.line((x, y, x2, y2), fill=rgba("208ee8", random.randint(24, 75)), width=1)
    d.rounded_rectangle((2, 2, w - 3, h - 3), radius=7, outline=rgba("1fc8ff", 85), width=2)
    d.rectangle((0, 0, w, 32), fill=rgba("092a55", 100))


def build_preview(icon_paths: list[Path]) -> None:
    cell = 154
    cols = 6
    rows = math.ceil(len(icon_paths) / cols)
    sheet = Image.new("RGBA", (cols * cell, rows * cell), rgba("001020", 255))
    d = ImageDraw.Draw(sheet)
    for idx, icon_path in enumerate(icon_paths):
        icon = Image.open(icon_path).convert("RGBA")
        x = (idx % cols) * cell
        y = (idx // cols) * cell
        d.rounded_rectangle((x + 8, y + 8, x + cell - 8, y + cell - 8), radius=10, fill=rgba("05264e", 235), outline=rgba("25cfff", 105), width=1)
        sheet.alpha_composite(icon, (x + 13, y + 10))
        label = icon_path.stem.replace("region03-", "").replace("icon-", "")
        d.text((x + 12, y + 126), label[:20], font=font(12), fill=rgba("c7efff", 235))
    sheet.save(PREVIEW_DIR / "region03-icon-contact-sheet.png")


def main() -> None:
    manifest: dict[str, dict[str, str | int] | list[dict[str, str | int]]] = {"icons": [], "backgrounds": []}
    icon_defs = [
        ("region03-icon-inventory-chicken.png", chicken_icon),
        ("region03-icon-production-egg.png", egg_icon),
        ("region03-icon-trade-cube.png", cube_icon),
        ("region03-icon-price-tag.png", tag_icon),
        ("region03-icon-warning-shield.png", shield_icon),
        ("region03-icon-sample-pie.png", pie_icon),
        ("region03-icon-map-target.png", target_icon),
        ("region03-icon-panel-alert.png", alert_icon),
        ("region03-icon-flow-arrow-yellow.png", lambda img, scale: flow_arrow(img, scale, "ffd24a")),
        ("region03-icon-flow-arrow-cyan.png", lambda img, scale: flow_arrow(img, scale, "58e8ff")),
    ]
    generated_icons = []
    for name, painter in icon_defs:
        meta = make_icon(name, painter)
        manifest["icons"].append(meta)
        generated_icons.append(ROOT / meta["file"])

    bg_defs = [
        ("region03-bg-page-tech.png", 1672, 941, page_bg),
        ("region03-bg-panel.png", 520, 360, panel_bg),
        ("region03-bg-metric-card.png", 280, 86, metric_bg),
        ("region03-bg-title-frame.png", 660, 70, title_frame),
        ("region03-bg-map-grid.png", 780, 610, map_grid_bg),
    ]
    for name, width, height, painter in bg_defs:
        manifest["backgrounds"].append(make_background(name, width, height, painter))

    build_preview(generated_icons)
    manifest["preview"] = str((PREVIEW_DIR / "region03-icon-contact-sheet.png").relative_to(ROOT)).replace("\\", "/")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Generated {len(icon_defs)} icons and {len(bg_defs)} backgrounds in {OUT}")


if __name__ == "__main__":
    main()
