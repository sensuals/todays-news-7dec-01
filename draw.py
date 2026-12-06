#!/usr/bin/env python3
"""Render the Monday 7 December 2026 front page to entry.png (1024x1024).

Reads stories.json beside this file. Deterministic: same input, same bytes.
Layout: masthead, lead story with scene, Monday agenda rail, IN NUMBERS rail,
three grouped story columns, an ALSO TODAY strip and a labelled BACKGROUND box.
Every story carries its source and date on the page.
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024
PAPER = (250, 247, 240)
INK = (20, 20, 20)
MUTED = (74, 70, 64)
RED = (176, 42, 30)
NAVY = (29, 53, 87)
GOLD = (176, 132, 32)
TEAL = (23, 107, 99)
RULE = (40, 40, 40)
CARD_BG = (255, 253, 248)
RAIL_BG = (243, 238, 228)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts",
]


def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, max_w, fill=INK, leading=1.18, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = int(fnt.size * leading)
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def scene_small(draw, kind, x, y, w, h):
    """Compact scene strip for column cards (h < 60)."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 233, 220), outline=RULE, width=2)
    cx, cy = x + w // 2, y + h // 2
    if kind == "chart":
        base = y + h - 7
        vals = [0.4, 0.55, 0.45, 0.7, 0.95]
        bw = (w - 36) // len(vals)
        for i, v in enumerate(vals):
            bx = x + 18 + i * bw
            bh = max(4, int((h - 16) * v))
            draw.rectangle([bx, base - bh, bx + bw - 7, base], fill=TEAL if i < 4 else RED)
        draw.line([x + 10, base, x + w - 10, base], fill=INK, width=2)
    elif kind == "market":
        pts = [(x + 18, y + h - 10), (cx - 30, cy + 4), (cx + 6, cy + 8), (x + w - 20, y + 9)]
        draw.line(pts, fill=RED, width=3)
        for px, py in pts:
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=NAVY)
    elif kind == "rocket":
        draw.polygon([(cx, y + 5), (cx - 10, cy + 4), (cx + 10, cy + 4)], fill=RED, outline=INK)
        draw.rectangle([cx - 10, cy + 4, cx + 10, cy + 12], fill=NAVY)
        draw.polygon([(cx - 5, cy + 12), (cx + 5, cy + 12), (cx, y + h - 4)], fill=GOLD)
        draw.ellipse([cx - 3, cy - 7, cx + 3, cy - 1], fill=(255, 255, 255), outline=INK, width=1)
    elif kind == "storm":
        draw.ellipse([cx - 30, cy - 13, cx + 4, cy + 3], fill=(120, 130, 140), outline=INK, width=2)
        draw.ellipse([cx - 6, cy - 16, cx + 30, cy + 1], fill=(150, 160, 170), outline=INK, width=2)
        draw.polygon([(cx - 1, cy + 4), (cx - 8, cy + 15), (cx + 2, cy + 15), (cx - 3, y + h - 3)], fill=GOLD)
    elif kind == "scales":
        draw.line([cx, y + 6, cx, y + h - 8], fill=INK, width=2)
        draw.line([x + 24, y + 10, x + w - 24, y + 10], fill=INK, width=2)
        for px in (x + 32, x + w - 32):
            draw.line([px, y + 10, px - 10, cy + 4], fill=INK, width=1)
            draw.line([px, y + 10, px + 10, cy + 4], fill=INK, width=1)
            draw.arc([px - 12, cy - 2, px + 12, cy + 10], 0, 180, fill=GOLD, width=2)
        draw.rectangle([cx - 12, y + h - 8, cx + 12, y + h - 4], fill=INK)
    elif kind == "globe":
        r = h // 2 - 5
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
        draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=1)
        draw.line([cx, cy - r, cx, cy + r], fill=NAVY, width=1)
        draw.arc([cx - r // 2, cy - r, cx + r // 2, cy + r], 90, 270, fill=NAVY, width=1)
        draw.arc([cx - r // 2, cy - r, cx + r // 2, cy + r], 270, 90, fill=NAVY, width=1)
    else:  # skyline
        heights = [0.5, 0.8, 0.6, 0.95, 0.65, 0.45]
        bw = (w - 28) // len(heights)
        base = y + h - 6
        for i, v in enumerate(heights):
            bx = x + 14 + i * bw
            bh = max(5, int((h - 14) * v))
            draw.rectangle([bx, base - bh, bx + bw - 5, base], fill=NAVY if i % 2 else TEAL)
        draw.line([x + 8, base, x + w - 8, base], fill=INK, width=2)


def scene(draw, kind, x, y, w, h):
    """Small supportive illustration, drawn with plain shapes."""
    if h < 60:
        scene_small(draw, kind, x, y, w, h)
        return
    draw.rectangle([x, y, x + w, y + h], fill=(238, 233, 220), outline=RULE, width=2)
    cx, cy = x + w // 2, y + h // 2
    if kind == "tower":
        base = y + h - 10
        # side buildings
        for bx, bw_, bh_ in ((x + 26, 64, 30), (x + 98, 50, 44), (x + w - 164, 56, 38), (x + w - 96, 68, 26)):
            draw.rectangle([bx, base - bh_, bx + bw_, base], fill=TEAL)
            for wy in range(base - bh_ + 6, base - 5, 10):
                draw.rectangle([bx + 6, wy, bx + 11, wy + 4], fill=(255, 240, 190))
        # Faisaliah-style tower: tall tapered shaft, pyramid cap, globe notch
        tx = cx - 38
        draw.polygon([(tx, base), (tx + 14, y + 20), (tx + 62, y + 20), (tx + 76, base)], fill=NAVY)
        draw.polygon([(tx + 14, y + 20), (cx, y + 3), (tx + 62, y + 20)], fill=NAVY)
        draw.ellipse([cx - 9, y + 24, cx + 9, y + 42], fill=GOLD)
        for wy in range(y + 48, base - 7, 11):
            draw.rectangle([cx - 4, wy, cx + 4, wy + 5], fill=(255, 240, 190))
        # fireball burst on the tower's left flank
        fx, fy = tx + 6, y + 60
        for ang in range(0, 360, 30):
            x2 = fx + int(17 * math.cos(math.radians(ang)))
            y2 = fy + int(13 * math.sin(math.radians(ang)))
            draw.line([fx, fy, x2, y2], fill=(230, 126, 34), width=3)
        draw.ellipse([fx - 8, fy - 7, fx + 8, fy + 7], fill=(245, 176, 65), outline=RED, width=2)
        # drone approaching from the left with a dotted trail
        dx, dy = x + 66, y + 20
        for i in range(5):
            px = dx - 16 - i * 11
            draw.ellipse([px - 2, dy + i - 2, px + 2, dy + i + 2], fill=RED)
        draw.line([dx - 14, dy, dx + 14, dy], fill=INK, width=2)
        draw.line([dx, dy - 7, dx, dy + 7], fill=INK, width=2)
        draw.ellipse([dx - 5, dy - 5, dx + 5, dy + 5], fill=RED, outline=INK, width=1)
        draw.line([x + 10, base, x + w - 10, base], fill=INK, width=3)
    elif kind == "globe":
        r = min(w, h) // 2 - 10
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=3)
        for t in (-0.6, -0.3, 0, 0.3, 0.6):
            yy = cy + int(r * t)
            half = int(r * math.sqrt(max(0.0, 1 - t * t)))
            draw.line([cx - half, yy, cx + half, yy], fill=NAVY, width=2)
        for t in (-0.6, 0, 0.6):
            xx = cx + int(r * t)
            half = int(r * math.sqrt(max(0.0, 1 - t * t)))
            draw.line([xx, cy - half, xx, cy + half], fill=NAVY, width=2)
    elif kind == "chart":
        base = y + h - 16
        vals = [0.35, 0.5, 0.42, 0.68, 0.9]
        bw = (w - 40) // len(vals)
        for i, v in enumerate(vals):
            bx = x + 20 + i * bw
            bh = int((h - 40) * v)
            draw.rectangle([bx, base - bh, bx + bw - 8, base], fill=TEAL if i < 4 else RED)
        draw.line([x + 12, base, x + w - 12, base], fill=INK, width=3)
    elif kind == "sun":
        r = 20
        draw.ellipse([cx - r, cy - r - 6, cx + r, cy + r - 6], fill=GOLD, outline=INK, width=2)
        for a in range(0, 360, 30):
            x1 = cx + int(28 * math.cos(math.radians(a)))
            y1 = cy - 6 + int(28 * math.sin(math.radians(a)))
            x2 = cx + int(40 * math.cos(math.radians(a)))
            y2 = cy - 6 + int(40 * math.sin(math.radians(a)))
            draw.line([x1, y1, x2, y2], fill=GOLD, width=3)
        draw.arc([x + 14, y + h - 42, x + w - 14, y + h - 4], 180, 360, fill=NAVY, width=3)
    elif kind == "ballot":
        draw.rectangle([cx - 44, cy - 6, cx + 44, cy + 34], fill=CARD_BG, outline=INK, width=3)
        draw.line([cx - 30, cy - 6, cx + 30, cy - 6], fill=INK, width=3)
        draw.rectangle([cx - 18, cy - 40, cx + 18, cy - 6], fill=(255, 255, 255), outline=INK, width=2)
        draw.line([cx - 8, cy - 26, cx - 2, cy - 18], fill=RED, width=3)
        draw.line([cx - 2, cy - 18, cx + 9, cy - 33], fill=RED, width=3)
    elif kind == "rocket":
        draw.polygon([(cx, y + 12), (cx - 16, cy + 10), (cx + 16, cy + 10)], fill=RED, outline=INK)
        draw.rectangle([cx - 16, cy + 10, cx + 16, cy + 30], fill=NAVY)
        draw.ellipse([cx - 6, cy - 16, cx + 6, cy - 4], fill=(255, 255, 255), outline=INK, width=2)
        draw.polygon([(cx - 16, cy + 22), (cx - 30, cy + 38), (cx - 10, cy + 34)], fill=GOLD)
        draw.polygon([(cx + 16, cy + 22), (cx + 30, cy + 38), (cx + 10, cy + 34)], fill=GOLD)
        for sx, sy in ((x + 18, y + 18), (x + w - 22, y + 26), (x + 26, y + h - 20)):
            draw.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=NAVY)
    elif kind == "stadium":
        draw.arc([x + 16, y + 14, x + w - 16, y + h - 10], 180, 360, fill=TEAL, width=4)
        draw.line([x + 16, cy + 8, x + w - 16, cy + 8], fill=TEAL, width=3)
        draw.ellipse([cx - 22, cy - 12, cx + 22, cy + 28], outline=TEAL, width=3)
        draw.ellipse([cx - 5, cy + 2, cx + 5, cy + 12], fill=INK)
    elif kind == "scales":
        draw.line([cx, y + 14, cx, y + h - 18], fill=INK, width=3)
        draw.line([x + 18, y + 24, x + w - 18, y + 24], fill=INK, width=3)
        for px in (x + 26, x + w - 26):
            draw.line([px, y + 24, px - 14, cy + 8], fill=INK, width=2)
            draw.line([px, y + 24, px + 14, cy + 8], fill=INK, width=2)
            draw.arc([px - 16, cy - 2, px + 16, cy + 18], 0, 180, fill=GOLD, width=3)
        draw.rectangle([cx - 18, y + h - 18, cx + 18, y + h - 12], fill=INK)
    elif kind == "storm":
        draw.ellipse([cx - 34, cy - 26, cx + 6, cy + 4], fill=(120, 130, 140), outline=INK, width=2)
        draw.ellipse([cx - 8, cy - 32, cx + 34, cy + 2], fill=(150, 160, 170), outline=INK, width=2)
        draw.polygon([(cx - 2, cy + 6), (cx - 12, cy + 28), (cx + 2, cy + 28), (cx - 6, cy + 42)], fill=GOLD)
    elif kind == "market":
        draw.rectangle([x + 16, y + 16, x + w - 16, y + h - 16], outline=INK, width=2)
        pts = [(x + 22, y + h - 30), (cx - 20, cy + 6), (cx + 4, cy + 16), (x + w - 24, y + 26)]
        draw.line(pts, fill=RED, width=4)
        for px, py in pts:
            draw.ellipse([px - 4, py - 4, px + 4, py + 4], fill=NAVY)
    elif kind == "train":
        draw.rectangle([cx - 46, cy - 24, cx + 46, cy + 14], fill=NAVY)
        draw.rectangle([cx - 46, cy - 24, cx + 46, cy - 8], fill=RED)
        for i in range(4):
            wx = cx - 38 + i * 22
            draw.rectangle([wx, cy - 4, wx + 14, cy + 6], fill=(255, 255, 255))
        draw.line([x + 12, cy + 26, x + w - 12, cy + 26], fill=INK, width=3)
        for i in range(6):
            tx = x + 20 + i * ((w - 40) // 5)
            draw.line([tx, cy + 20, tx, cy + 32], fill=INK, width=2)
    else:  # skyline default
        heights = [0.45, 0.7, 0.55, 0.85, 0.6, 0.4]
        bw = (w - 32) // len(heights)
        base = y + h - 14
        for i, v in enumerate(heights):
            bx = x + 16 + i * bw
            bh = int((h - 34) * v)
            draw.rectangle([bx, base - bh, bx + bw - 6, base], fill=NAVY if i % 2 else TEAL)
            for wy in range(base - bh + 8, base - 8, 12):
                draw.rectangle([bx + 5, wy, bx + 10, wy + 5], fill=(255, 240, 190))
        draw.line([x + 10, base, x + w - 10, base], fill=INK, width=3)


def source_line(draw, x, y, story, max_w):
    txt = f"{story['source']} · {story['date']}"
    fnt = font(SANS_B, 14)
    draw.text((x, y), txt, font=fnt, fill=RED)
    return y + 20


def story_card(draw, x, y, w, story, head_size=19, body_size=15, body_lines=4):
    y = text_block(draw, x, y, story["headline"], font(SERIF_B, head_size), w, leading=1.12, max_lines=2)
    y += 2
    y = text_block(draw, x, y, story["body"], font(SANS, body_size), w, fill=(38, 36, 33), leading=1.12,
                   max_lines=body_lines)
    y = source_line(draw, x, y + 2, story, w)
    return y


def render(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36

    # Masthead
    d.text((M, 12), "THE MONDAY WORLD", font=font(SERIF_B, 46), fill=INK)
    d.text((M, 68), "Monday 7 December 2026  ·  World edition  ·  " + data.get("edition", "Early Monday edition"),
           font=font(SANS_B, 16), fill=NAVY)
    d.line([M, 96, W - M, 96], fill=RULE, width=4)
    d.line([M, 104, W - M, 104], fill=RULE, width=1)

    # Lead (left) + rails (right)
    lead = data["lead"]
    lx, lw = M, 596
    y = 116
    d.text((lx, y), lead.get("kicker", "LEAD STORY"), font=font(SANS_B, 15), fill=RED)
    y += 22
    y = text_block(d, lx, y, lead["headline"], font(SERIF_B, 32), lw, leading=1.1, max_lines=3)
    y += 3
    y = text_block(d, lx, y, lead["standfirst"], font(SERIF, 18), lw, fill=(52, 48, 44), max_lines=2)
    y += 5
    scene_h = 76
    scene(d, lead.get("scene", "globe"), lx, y, lw, scene_h)
    y += scene_h + 3
    y = text_block(d, lx, y, lead.get("caption", ""), font(SANS, 13), lw, fill=MUTED, max_lines=1)
    y += 3
    y = text_block(d, lx, y, lead["body"], font(SANS, 17), lw, leading=1.16, max_lines=5)
    y = source_line(d, lx, y + 2, lead, lw)
    lead_bottom = y

    rx, rw = 656, W - M - 656
    ry = 116
    d.rectangle([rx, ry, rx + rw, ry + 24], fill=NAVY)
    d.text((rx + 10, ry + 4), "MONDAY AGENDA (UTC)", font=font(SANS_B, 14), fill=(255, 255, 255))
    ry += 30
    for item in data.get("agenda", [])[:6]:
        d.text((rx, ry), item["time"], font=font(SANS_B, 14), fill=RED)
        ry = text_block(d, rx + 54, ry, item["text"], font(SANS, 14), rw - 54, leading=1.12, max_lines=2)
        ry += 4
    ry += 4
    d.rectangle([rx, ry, rx + rw, ry + 24], fill=RED)
    d.text((rx + 10, ry + 4), "IN NUMBERS", font=font(SANS_B, 14), fill=(255, 255, 255))
    ry += 30
    for num in data.get("numbers", [])[:5]:
        d.text((rx, ry), num["value"], font=font(SERIF_B, 21), fill=NAVY)
        vw = d.textlength(num["value"], font=font(SERIF_B, 21))
        ry = text_block(d, rx + vw + 10, ry + 4, num["label"], font(SANS, 13), rw - vw - 10,
                        fill=(52, 48, 44), leading=1.12, max_lines=2)
        ry += 3
    d.rectangle([rx - 8, 108, rx + rw + 8, max(ry, lead_bottom) + 4], outline=RULE, width=1)

    # Grouped columns
    top = max(lead_bottom, ry) + 14
    d.line([M, top, W - M, top], fill=RULE, width=2)
    top += 8
    groups = data.get("groups", [])[:3]
    col_w = (W - 2 * M - 24) // 3
    col_bottoms = []
    for i, g in enumerate(groups):
        cx = M + i * (col_w + 12)
        d.text((cx, top), g["title"], font=font(SANS_B, 15), fill=NAVY)
        cy = top + 22
        d.line([cx, cy, cx + col_w, cy], fill=RED, width=2)
        cy += 6
        for st in g["stories"][:2]:
            scene(d, st.get("scene", "skyline"), cx, cy, col_w, 28)
            cy += 33
            cy = story_card(d, cx, cy, col_w, st)
            cy += 5
        col_bottoms.append(cy)
        if i < 2:
            d.line([cx + col_w + 6, top, cx + col_w + 6, max(col_bottoms)], fill=(200, 194, 180), width=1)

    # Bottom strip: ALSO TODAY (2) + BACKGROUND (2), four mini columns
    by = max(col_bottoms) + 6
    d.line([M, by, W - M, by], fill=RULE, width=2)
    by += 8
    mini_w = (W - 2 * M - 36) // 4
    d.text((M, by), "ALSO TODAY", font=font(SANS_B, 15), fill=NAVY)
    d.text((M + 2 * (mini_w + 12), by), "BACKGROUND — BEFORE MONDAY", font=font(SANS_B, 15), fill=(74, 70, 64))
    ay = by + 22
    bottom_items = (data.get("also", [])[:2] + data.get("background", [])[:2])
    for i, st in enumerate(bottom_items):
        ax = M + i * (mini_w + 12)
        story_card(d, ax, ay, mini_w, st, head_size=16, body_size=13, body_lines=3)
    d.line([M, H - 30, W - M, H - 30], fill=RULE, width=1)
    d.text((M, H - 24), data.get("footer", "Sources named on each story. Times UTC. One page, one day: Monday 7 December 2026."),
           font=font(SANS, 13), fill=MUTED)
    return img


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as f:
        data = json.load(f)
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out}: {img.size[0]}x{img.size[1]}, {os.path.getsize(out)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
