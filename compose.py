#!/usr/bin/env python3
"""Compose the entry image for make.fun contest news-image-20261203.

Lays out six editorial illustrations (in art/) as a newspaper front page
for Thursday 3 December 2026, with a dated masthead, a headline and a
one-line summary per story, and an "also today" footer strip.

Drawn at 2x and downscaled so the text stays crisp. Output: entry.png
(1024 x 1024, under the contest's 1 MiB gate).
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor
W = 1024 * S

ROOT = Path(__file__).resolve().parent
ART = ROOT / "art"

FONT_DIR = Path("/usr/share/fonts/truetype/noto")
F_BLACK = str(FONT_DIR / "NotoSans-Bold.ttf")
F_REG = str(FONT_DIR / "NotoSans-Regular.ttf")


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size * S)


PAPER = (248, 245, 238)
INK = (26, 25, 22)
RED = (168, 44, 36)
GREY = (84, 79, 68)
FAINT = (216, 209, 192)
WHITE = (255, 255, 255)

STORIES = [
    {
        "img": "kyiv.webp",
        "focus": 0.42,
        "tag": "KYIV · UKRAINE",
        "headline": "Russian Strike Hits Kyiv Shopping Mall",
        "caption": "At least four killed in the Obolon district; Germany summons Moscow's envoy over damage to its embassy.",
    },
    {
        "img": "hormuz.webp",
        "focus": 0.50,
        "tag": "STRAIT OF HORMUZ",
        "headline": "Tanker Burns After Striking a Sea Mine",
        "caption": "Iran's Revolutionary Guards report the blast on the strait's southern route; the US disputes the claim.",
    },
    {
        "img": "nepal.webp",
        "focus": 0.55,
        "tag": "NEPAL · HIMALAYAS",
        "headline": "Nepal Declares 3,915 Flood Missing Dead",
        "caption": "The August floods' toll reaches 5,366 people, with 1,370 still unaccounted for.",
    },
    {
        "img": "climate.webp",
        "focus": 0.50,
        "tag": "CLIMATE · THE PLANET",
        "headline": "November Was the First Month Past 2°C",
        "caption": "Copernicus: the world averaged 2.05°C above pre-industrial levels, a first for a single month.",
    },
    {
        "img": "nvidia.webp",
        "focus": 0.52,
        "tag": "WASHINGTON · TECHNOLOGY",
        "headline": "Nvidia Chief Grilled on Chips to China",
        "caption": "Jensen Huang tells senators he can no longer deny that AI chips are being smuggled to China.",
    },
    {
        "img": "caracas.webp",
        "focus": 0.45,
        "tag": "CARACAS · VENEZUELA",
        "headline": "Exiled Opposition Leader Comes Home",
        "caption": "Edmundo González returns to Caracas after more than two years in exile.",
    },
]

ALSO_TODAY = (
    "Haiti forces retake Carrefour from gangs  ·  Houthi missile debris hits a Riyadh "
    "tower, four hurt  ·  NASA's Europa Clipper flies by Earth  ·  US jobless claims "
    "fall to their lowest since 1969"
)


def wrap(draw: ImageDraw.ImageDraw, text: str, fnt, max_w: int):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def cover(path: Path, w: int, h: int, focus: float) -> Image.Image:
    """Crop an image to fill w x h, keeping the vertical focus point."""
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    top = int((im.height - h) * focus)
    top = max(0, min(top, im.height - h))
    left = (im.width - w) // 2
    return im.crop((left, top, left + w, top + h))


def main() -> None:
    img = Image.new("RGB", (W, W), PAPER)
    d = ImageDraw.Draw(img)
    m = 26 * S  # page margin

    # --- masthead ------------------------------------------------------
    d.text((m, 16 * S), "W O R L D   N E W S   ·   I N   O N E   I M A G E",
           font=font(F_BLACK, 21), fill=RED)
    d.text((m, 40 * S), "3 DECEMBER 2026", font=font(F_BLACK, 60), fill=INK)
    d.text((m, 110 * S), "Thursday — the day's biggest stories, at a glance",
           font=font(F_REG, 23), fill=GREY)
    d.rectangle([m, 144 * S, W - m, 149 * S], fill=INK)

    # --- story grid ----------------------------------------------------
    grid_top, grid_bottom = 162 * S, 948 * S
    gap = 14 * S
    col_w = (W - 2 * m - gap) // 2
    row_h = (grid_bottom - grid_top - 2 * gap) // 3
    pic_h = 102 * S

    for i, story in enumerate(STORIES):
        row, col = divmod(i, 2)
        x = m + col * (col_w + gap)
        y = grid_top + row * (row_h + gap)

        pic = cover(ART / story["img"], col_w, pic_h, story["focus"])
        img.paste(pic, (x, y))
        d.rectangle([x, y, x + col_w - 1, y + pic_h - 1], outline=FAINT, width=S)

        ty = y + pic_h + 6 * S
        d.text((x, ty), story["tag"], font=font(F_BLACK, 19), fill=RED)
        ty += 26 * S
        for line in wrap(d, story["headline"], font(F_BLACK, 25), col_w)[:2]:
            d.text((x, ty), line, font=font(F_BLACK, 25), fill=INK)
            ty += 30 * S
        ty += 1 * S
        for line in wrap(d, story["caption"], font(F_REG, 18), col_w)[:2]:
            d.text((x, ty), line, font=font(F_REG, 18), fill=GREY)
            ty += 23 * S

    # --- footer ----------------------------------------------------------
    d.rectangle([m, 956 * S, W - m, 960 * S], fill=INK)
    d.text((m, 968 * S), "ALSO TODAY", font=font(F_BLACK, 18), fill=RED)
    label_w = d.textlength("ALSO TODAY  ", font=font(F_BLACK, 18))
    for j, line in enumerate(wrap(d, ALSO_TODAY, font(F_REG, 18), W - 2 * m - label_w)[:2]):
        d.text((m + label_w, (968 + j * 23) * S), line, font=font(F_REG, 18), fill=GREY)

    img = img.resize((1024, 1024), Image.LANCZOS)
    out = ROOT / "entry.png"
    img.save(out, optimize=True)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
