#!/usr/bin/env python3
"""A tiny flour-dusted kitchen robot proudly hugging a lopsided sourdough.

Procedural Pillow illustration, supersampled at 2048 and downscaled to
exactly 1024x1024. Deterministic: all randomness comes from a fixed seed.
Writes /output/entry.png by default; an output path may be given as the
first argument or via the OUTPUT_PATH environment variable.
"""

import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

SS = 2                      # supersample factor
W = 1024 * SS               # working canvas, downscaled at the end
INK = (74, 44, 32)          # warm dark-brown outline used throughout


def p(x, y):
    return (x * SS, y * SS)


def box(x0, y0, x1, y1):
    return [x0 * SS, y0 * SS, x1 * SS, y1 * SS]


def smooth_closed(points, samples=14):
    """Catmull-Rom spline through closed control points (1024-space)."""
    pts = points[:]
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append(p(x, y))
    return out


def shape_layer(points, fill, outline=INK, width=7):
    """A filled smooth blob on its own transparent layer, with outline."""
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    poly = smooth_closed(points)
    d.polygon(poly, fill=fill + (255,))
    if outline:
        d.line(poly + [poly[0]], fill=outline + (255,), width=width * SS,
               joint="curve")
    return layer


def clip_shade(base, mask_points, blobs):
    """Paint soft blurred colour blobs, clipped inside a smooth shape."""
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(smooth_closed(mask_points), fill=255)
    shade = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(shade)
    for (cx, cy, rx, ry, colour, alpha) in blobs:
        d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                  fill=colour + (alpha,))
    shade = shade.filter(ImageFilter.GaussianBlur(26 * SS))
    shade.putalpha(Image.composite(shade.split()[3],
                                   Image.new("L", (W, W), 0), mask))
    base.alpha_composite(shade)


def soft_ellipse(base, cx, cy, rx, ry, colour, alpha, blur=18):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
                                  fill=colour + (alpha,))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur * SS)))


def background(rng):
    """Warm kitchen: vertical gradient, window glow, bokeh, floor."""
    img = Image.new("RGBA", (W, W), (0, 0, 0, 255))
    top, mid, low = (255, 226, 178), (244, 178, 116), (196, 116, 72)
    px = img.load()
    for y in range(W):
        t = y / W
        if t < 0.55:
            a, b, u = top, mid, t / 0.55
        else:
            a, b, u = mid, low, (t - 0.55) / 0.45
        row = tuple(int(a[i] + (b[i] - a[i]) * u) for i in range(3)) + (255,)
        for x in range(0, W, 4):
            for dx in range(4):
                px[x + dx, y] = row
    # arched window glow, upper left
    glow = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(box(70, 60, 360, 470), radius=140 * SS,
                         fill=(255, 244, 205, 150))
    gd.line([p(215, 70), p(215, 460)], fill=(214, 150, 96, 120),
            width=10 * SS)
    gd.line([p(80, 270), p(350, 270)], fill=(214, 150, 96, 120),
            width=10 * SS)
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10 * SS)))
    # blurred hanging pans, upper right, kept low-contrast
    pans = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pans)
    for cx, cy, r in ((800, 150, 78), (930, 235, 58), (700, 255, 46)):
        pd.line([p(cx, 0), p(cx, cy - r)], fill=(140, 84, 58, 130),
                width=7 * SS)
        pd.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                   fill=(158, 96, 64, 82), outline=(120, 68, 44, 130),
                   width=6 * SS)
        pd.ellipse(box(cx - r * 0.62, cy - r * 0.62, cx + r * 0.62,
                       cy + r * 0.62), fill=(196, 128, 84, 110))
    img.alpha_composite(pans.filter(ImageFilter.GaussianBlur(7 * SS)))
    # bokeh dust motes in the light
    bokeh = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for _ in range(46):
        cx, cy = rng.uniform(30, 994), rng.uniform(30, 760)
        r = rng.uniform(7, 34)
        bd.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                   fill=(255, 240, 200, rng.randint(28, 84)))
    img.alpha_composite(bokeh.filter(ImageFilter.GaussianBlur(6 * SS)))
    # wooden floor / counter band
    d = ImageDraw.Draw(img)
    d.rectangle(box(0, 856, 1024, 1024), fill=(150, 90, 56, 255))
    d.rectangle(box(0, 856, 1024, 872), fill=(196, 132, 84, 255))
    for i, x in enumerate(range(-80, 1100, 190)):
        d.line([p(x, 1024), p(x + 130, 874)], fill=(128, 74, 44, 160),
               width=5 * SS)
    return img


def robot_body(img):
    """Legs, shoes, torso with apron, drawn behind the loaf."""
    d = ImageDraw.Draw(img)
    # stubby legs and big shoes, planted wide with pride
    for cx, tilt in ((330, -1), (486, 1)):
        d.rounded_rectangle(box(cx - 34, 792, cx + 34, 902), radius=30 * SS,
                            fill=(84, 128, 134, 255), outline=INK + (255,),
                            width=6 * SS)
        shoe = [(cx - 78, 916), (cx - 70, 876), (cx + 26, 866),
                (cx + 92 + 18 * tilt, 884), (cx + 96 + 18 * tilt, 920),
                (cx + 30, 934), (cx - 56, 932)]
        img.alpha_composite(shape_layer(shoe, (196, 74, 60), width=6))
        d = ImageDraw.Draw(img)
        d.ellipse(box(cx - 60, 884, cx + 6, 904), fill=(232, 122, 102, 200))
    # torso: enamel-teal body leaning back, chest out
    torso = [(300, 560), (330, 478), (470, 452), (548, 500), (566, 640),
             (540, 806), (452, 848), (332, 836), (292, 720)]
    img.alpha_composite(shape_layer(torso, (94, 156, 158)))
    clip_shade(img, torso, [(356, 540, 120, 150, (168, 214, 205), 150),
                            (540, 760, 110, 130, (52, 102, 110), 140)])
    d = ImageDraw.Draw(img)
    # cream apron with a heart pocket
    apron = [(352, 566), (508, 548), (528, 700), (500, 820), (384, 828),
             (344, 712)]
    img.alpha_composite(shape_layer(apron, (253, 243, 222), width=5))
    d = ImageDraw.Draw(img)
    d.line([p(360, 566), p(336, 486)], fill=INK + (255,), width=9 * SS)
    d.line([p(500, 550), p(512, 478)], fill=INK + (255,), width=9 * SS)
    heart = [(438, 742), (408, 706), (388, 724), (396, 756), (438, 786),
             (480, 756), (488, 724), (468, 706)]
    img.alpha_composite(shape_layer(heart, (226, 96, 84), width=4))
    return torso


def robot_head(img):
    """Big earnest head: chef hat askew, floury cheek, proud grin."""
    d = ImageDraw.Draw(img)
    # ear dials
    for cx in (238, 562):
        d.ellipse(box(cx - 40, 356, cx + 40, 436), fill=(226, 96, 84, 255),
                  outline=INK + (255,), width=6 * SS)
        d.ellipse(box(cx - 17, 379, cx + 17, 413), fill=(253, 220, 160, 255),
                  outline=INK + (255,), width=4 * SS)
    # head shell
    head = [(400, 196), (516, 226), (566, 330), (548, 462), (466, 530),
            (336, 532), (258, 466), (238, 332), (286, 230)]
    img.alpha_composite(shape_layer(head, (253, 240, 218)))
    clip_shade(img, head, [(330, 280, 130, 110, (255, 255, 248), 170),
                           (540, 470, 110, 110, (232, 196, 156), 150)])
    d = ImageDraw.Draw(img)
    # face screen
    screen = [(402, 262), (496, 288), (522, 372), (492, 468), (404, 492),
              (316, 470), (284, 374), (310, 290)]
    img.alpha_composite(shape_layer(screen, (52, 66, 78), width=5))
    clip_shade(img, screen, [(356, 310, 100, 70, (112, 152, 168), 130)])
    d = ImageDraw.Draw(img)
    # happy closed eyes, arched high; brows up in delight
    for cx in (356, 456):
        d.arc(box(cx - 34, 338, cx + 34, 392), start=200, end=340,
              fill=(255, 224, 150, 255), width=11 * SS)
        d.arc(box(cx - 30, 306, cx + 30, 344), start=205, end=335,
              fill=(255, 224, 150, 220), width=7 * SS)
    # open proud grin with tongue
    mouth = [(362, 414), (452, 410), (462, 440), (434, 472), (386, 472),
             (358, 442)]
    img.alpha_composite(shape_layer(mouth, (122, 52, 44), width=4))
    d = ImageDraw.Draw(img)
    d.pieslice(box(384, 432, 436, 486), start=0, end=180,
               fill=(240, 130, 128, 255))
    d.rounded_rectangle(box(368, 408, 448, 426), radius=8 * SS,
                        fill=(255, 252, 244, 255))
    # rosy cheeks on the shell
    soft_ellipse(img, 292, 448, 34, 22, (244, 140, 120), 190, blur=8)
    soft_ellipse(img, 516, 444, 34, 22, (244, 140, 120), 190, blur=8)
    # chef hat, tilted, one puff flopping over
    hat = [(300, 238), (282, 150), (330, 96), (404, 78), (470, 100),
           (536, 92), (574, 150), (540, 214), (556, 258), (470, 282),
           (352, 278), (292, 268)]
    img.alpha_composite(shape_layer(hat, (255, 252, 246)))
    clip_shade(img, hat, [(360, 130, 110, 70, (255, 255, 255), 200),
                          (540, 240, 90, 60, (226, 210, 192), 160)])
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box(296, 238, 548, 292), radius=24 * SS,
                        fill=(255, 252, 246, 255), outline=INK + (255,),
                        width=6 * SS)
    # little red neckerchief knot peeking under the chin
    knot = [(404, 528), (448, 524), (462, 562), (428, 592), (396, 564)]
    img.alpha_composite(shape_layer(knot, (226, 96, 84), width=4))


# The loaf silhouette: tall proud dome on the left, the whole right side
# sagging down in one long flop past the robot's shoulder.
LOAF = [(462, 492), (536, 398), (668, 362), (798, 414), (876, 528),
        (838, 634), (892, 762), (848, 878), (726, 896), (612, 848),
        (512, 796), (444, 688), (432, 576)]


def loaf(img):
    img.alpha_composite(shape_layer(LOAF, (216, 142, 74), width=8))
    clip_shade(img, LOAF, [
        (590, 470, 190, 120, (248, 196, 118), 130),   # baked highlight
        (860, 800, 150, 140, (150, 82, 40), 170),     # dark sagging tip
        (470, 760, 120, 130, (166, 96, 46), 140),     # shadowed left base
        (720, 420, 130, 70, (255, 222, 158), 160),
    ])
    d = ImageDraw.Draw(img)
    # scoring slashes opening pale along the dome, following the sag
    for (x, y, ang, ln) in ((548, 492, -24, 118), (664, 452, -10, 128),
                            (782, 500, 26, 112), (838, 612, 58, 96)):
        a = math.radians(ang)
        dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        for wdt, col in ((30, (166, 96, 46)), (19, (252, 226, 178))):
            d.line([p(x - dx, y - dy), p(x + dx, y + dy)],
                   fill=col + (255,), width=wdt * SS)
            for ex, ey in ((x - dx, y - dy), (x + dx, y + dy)):
                r = wdt / 2
                d.ellipse(box(ex - r, ey - r, ex + r, ey + r),
                          fill=col + (255,))
    # flour dusting settled on top of the crust
    soft_ellipse(img, 620, 428, 150, 44, (255, 250, 238), 95, blur=14)
    soft_ellipse(img, 800, 540, 70, 90, (255, 250, 238), 90, blur=14)


def arms_and_mitts(img):
    """Thin arms wrapping the loaf, ending in oversized checked mitts."""
    d = ImageDraw.Draw(img)
    # left arm reaching around the near side
    d.line([p(318, 612), p(408, 700), p(470, 726)], fill=INK + (255,),
           width=44 * SS, joint="curve")
    d.line([p(318, 612), p(408, 700), p(470, 726)],
           fill=(94, 156, 158, 255), width=30 * SS, joint="curve")
    # right arm disappearing behind the sag, mitt gripping the flop
    d.line([p(556, 600), p(700, 806), p(806, 838)], fill=INK + (255,),
           width=44 * SS, joint="curve")
    d.line([p(556, 600), p(700, 806), p(806, 838)],
           fill=(94, 156, 158, 255), width=30 * SS, joint="curve")
    for (cx, cy, flip) in ((486, 734, -1), (824, 846, 1)):
        mitt = [(cx, cy - 88), (cx + 62 * flip, cy - 70),
                (cx + 84 * flip, cy + 6), (cx + 56 * flip, cy + 76),
                (cx - 6, cy + 92), (cx - 62 * flip, cy + 60),
                (cx - 78 * flip, cy - 16), (cx - 48 * flip, cy - 74)]
        img.alpha_composite(shape_layer(mitt, (226, 96, 84), width=7))
        d = ImageDraw.Draw(img)
        # cream checks on the mitt
        for off in (-44, 0, 44):
            d.line([p(cx + off * flip, cy - 78), p(cx + off * flip, cy + 84)],
                   fill=(253, 238, 214, 120), width=7 * SS)
            d.line([p(cx - 74, cy + off), p(cx + 74, cy + off)],
                   fill=(253, 238, 214, 120), width=7 * SS)
        # thumb bump
        d.ellipse(box(cx - 34 * flip - 26, cy - 62, cx - 34 * flip + 26,
                      cy - 10), fill=(210, 82, 72, 255),
                  outline=INK + (255,), width=5 * SS)
        # cuff
        d.rounded_rectangle(box(cx - 58, cy + 66, cx + 58, cy + 104),
                            radius=16 * SS, fill=(253, 243, 222, 255),
                            outline=INK + (255,), width=5 * SS)


def flour(img, rng):
    """Flour everywhere it should be: cheek handprint, apron, floor."""
    d = ImageDraw.Draw(img)
    # white handprint smacked low on the left cheek shell
    soft_ellipse(img, 272, 456, 22, 28, (255, 252, 246), 200, blur=4)
    d = ImageDraw.Draw(img)
    for ang in (-48, -24, 0, 24, 48):
        a = math.radians(ang - 90)
        x, y = 272 + math.cos(a) * 38, 446 + math.sin(a) * 38
        d.ellipse(box(x - 8, y - 11, x + 8, y + 11),
                  fill=(255, 252, 246, 210))
    # dusting across hat band and apron (kept off the mitts so their
    # thumbs stay red instead of turning into pale discs)
    for (cx, cy, rx, ry, alpha) in ((420, 262, 120, 20, 170),
                                    (440, 640, 90, 60, 130),
                                    (640, 430, 130, 36, 130)):
        soft_ellipse(img, cx, cy, rx, ry, (255, 252, 246), alpha, blur=12)
    # speckles in the air and on the crust
    d = ImageDraw.Draw(img)
    for _ in range(64):
        cx = rng.gauss(560, 260)
        cy = rng.gauss(560, 240)
        if 0 <= cx < 1024 and 0 <= cy < 900:
            r = rng.uniform(2.0, 4.6)
            d.ellipse(box(cx - r, cy - r, cx + r, cy + r),
                      fill=(255, 252, 246, rng.randint(60, 150)))
    # flour footprints trailing in from the left
    for i, (cx, cy) in enumerate(((120, 946), (196, 972), (268, 940))):
        soft_ellipse(img, cx, cy, 34, 16, (255, 250, 240), 190, blur=5)
        for t in range(4):
            soft_ellipse(img, cx - 24 + t * 16, cy - 26, 7, 9,
                         (255, 250, 240), 190, blur=3)
    # a small spilled flour pile with a scoop, bottom right
    pile = [(896, 952), (934, 902), (982, 896), (1016, 940), (1010, 962),
            (920, 966)]
    img.alpha_composite(shape_layer(pile, (255, 250, 240), width=4))


def finish(img):
    """Gentle vignette, then downscale to the exact gate size."""
    vig = Image.new("L", (W, W), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, 1284, 1284), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(150 * SS))
    dark = Image.new("RGBA", (W, W), (70, 34, 22, 255))
    img.alpha_composite(Image.composite(
        Image.new("RGBA", (W, W), (0, 0, 0, 0)), dark, vig))
    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    rng = random.Random(20261217)
    img = background(rng)
    # ground shadow under robot and loaf
    soft_ellipse(img, 540, 928, 360, 44, (90, 46, 28), 150, blur=16)
    robot_body(img)
    robot_head(img)
    loaf(img)
    arms_and_mitts(img)
    flour(img, rng)
    out = finish(img)
    dest = (sys.argv[1] if len(sys.argv) > 1
            else os.environ.get("OUTPUT_PATH", "/output/entry.png"))
    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    out.save(dest, "PNG", optimize=True)


if __name__ == "__main__":
    main()
