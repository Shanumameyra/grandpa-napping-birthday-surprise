#!/usr/bin/env python3
"""Grandpa napping through his own birthday surprise.

One deterministic, offline illustration drawn with Pillow at 3x and
downscaled to 1024x1024. The calm sleeper sits dead centre; everyone
around him is frozen halfway between shouting "surprise" and shushing.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont

S = 3  # supersampling factor
W = H = 1024
OUT = "/output/entry.png"

INK = (62, 39, 35)
CREAM = (255, 243, 219)


def sc(v):
    return int(round(v * S))


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * S, H * S), CREAM)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ell(self, x0, y0, x1, y1, fill, outline=None, width=4):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=sc(width) if outline else 1)

    def circ(self, cx, cy, r, fill, outline=None, width=4):
        self.ell(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def rr(self, x0, y0, x1, y1, rad, fill, outline=None, width=4):
        self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(rad),
                                 fill=fill, outline=outline,
                                 width=sc(width) if outline else 1)

    def rect(self, x0, y0, x1, y1, fill):
        self.d.rectangle(box(x0, y0, x1, y1), fill=fill)

    def poly(self, seq, fill, outline=None, width=4):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=sc(width), joint="curve")

    def line(self, seq, fill, width=5):
        self.d.line(pts(seq), fill=fill, width=sc(width), joint="curve")

    def arc(self, x0, y0, x1, y1, a0, a1, fill, width=5):
        self.d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=None, width=4):
        self.d.pieslice(box(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=sc(width) if outline else 1)

    def font(self, size):
        for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                     "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
                     "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"):
            try:
                return ImageFont.truetype(path, sc(size))
            except OSError:
                continue
        return ImageFont.load_default()

    def text(self, cx, cy, s, size, fill):
        f = self.font(size)
        self.d.text((sc(cx), sc(cy)), s, font=f, fill=fill, anchor="mm",
                    stroke_width=sc(1), stroke_fill=fill)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def background(c):
    # Warm wall, gently darker toward the floor.
    for y in range(0, 780, 4):
        c.rect(0, y, W, y + 5, lerp((255, 236, 199), (252, 205, 155), y / 780))
    # Floorboards.
    c.rect(0, 780, W, H, (176, 113, 70))
    for y in range(812, H, 42):
        c.line([(0, y), (W, y)], (146, 88, 52), 3)
    for x in range(60, W, 190):
        c.line([(x, 780), (x - 70, H)], (156, 96, 58), 3)
    c.rect(0, 768, W, 784, (226, 170, 116))
    # Big soft rug under the chair.
    c.ell(120, 800, 904, 1006, (196, 74, 74), INK, 4)
    c.ell(168, 824, 856, 982, (232, 132, 96))
    c.ell(228, 848, 796, 958, (244, 183, 124))
    # Framed family photo on the wall, slightly crooked.
    c.poly([(70, 300), (196, 286), (206, 404), (80, 418)], (120, 76, 48), INK, 4)
    c.poly([(88, 314), (182, 304), (188, 390), (96, 400)], (190, 226, 232))
    c.circ(118, 348, 17, (244, 183, 132), INK, 3)
    c.circ(152, 340, 20, (198, 132, 92), INK, 3)
    c.poly([(96, 400), (112, 366), (140, 400)], (70, 130, 180))
    c.poly([(132, 398), (152, 360), (186, 392)], (214, 84, 84))
    # Window glow on the right wall.
    c.rr(806, 286, 966, 486, 14, (255, 250, 226), (150, 104, 66), 6)
    c.line([(886, 286), (886, 486)], (150, 104, 66), 5)
    c.line([(806, 386), (966, 386)], (150, 104, 66), 5)
    c.circ(848, 332, 24, (255, 205, 84))
    c.ell(896, 330, 952, 356, (255, 255, 255, 200))
    c.ell(822, 416, 884, 440, (255, 255, 255, 180))


def bunting(c):
    cols = [(226, 74, 74), (245, 166, 35), (45, 160, 160),
            (84, 120, 220), (236, 110, 170), (110, 190, 90)]
    for (x0, y0, x1, y1, sag) in ((18, 46, 512, 18, 92), (512, 18, 1006, 52, 96)):
        prev = None
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            if prev:
                c.line([prev, (x, y)], (120, 80, 55), 3)
            prev = (x, y)
        for i in range(9):
            t = (i + 0.5) / 9
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            c.poly([(x - 27, y), (x + 27, y + 4), (x, y + 58)],
                   cols[i % len(cols)], INK, 3)


def balloon(c, cx, cy, rx, ry, col, string_to):
    # Wavy string first, then the balloon.
    seq = []
    for i in range(25):
        t = i / 24
        x = cx + (string_to[0] - cx) * t + math.sin(t * 9) * 9 * (1 - t)
        y = cy + ry + (string_to[1] - cy - ry) * t
        seq.append((x, y))
    c.line(seq, (110, 80, 70), 3)
    c.ell(cx - rx, cy - ry, cx + rx, cy + ry, col, INK, 4)
    c.poly([(cx - 9, cy + ry - 2), (cx + 9, cy + ry - 2), (cx, cy + ry + 15)], col, INK, 3)
    c.ell(cx - rx * 0.55, cy - ry * 0.62, cx - rx * 0.12, cy - ry * 0.18,
          (255, 255, 255, 150))


def party_hat(c, cx, cy, w, h, col, stripe, tilt=0):
    tip = (cx + tilt, cy - h)
    c.poly([(cx - w / 2, cy), (cx + w / 2, cy), tip], col, INK, 4)
    for t in (0.34, 0.62):
        lx = cx - w / 2 + (tip[0] - (cx - w / 2)) * t
        rx = cx + w / 2 + (tip[0] - (cx + w / 2)) * t
        y = cy - h * t
        c.line([(lx, y), (rx, y)], stripe, 9)
    c.circ(tip[0], tip[1], 13, (255, 255, 255), INK, 3)


def wide_eyes(c, cx, cy, gap, look=6):
    for sgn in (-1, 1):
        ex = cx + sgn * gap
        c.ell(ex - 15, cy - 17, ex + 15, cy + 17, (255, 255, 255), INK, 3)
        c.circ(ex + look, cy + 3, 6.5, INK)
        c.circ(ex + look + 2, cy, 2.2, (255, 255, 255))
        # Raised, alarmed eyebrows.
        c.arc(ex - 17, cy - 42, ex + 17, cy - 12, 195, 345, INK, 5)


def blush(c, cx, cy, gap):
    for sgn in (-1, 1):
        c.ell(cx + sgn * gap - 17, cy - 10, cx + sgn * gap + 17, cy + 10,
              (244, 130, 120, 130))


def arm(c, seq, col, w=34):
    c.line(seq, INK, w + 9)
    c.line(seq, col, w)


def hand(c, cx, cy, skin, r=17):
    c.circ(cx, cy, r, skin, INK, 3.5)


def daughter_with_cake(c):
    skin = (198, 132, 92)
    dress = (214, 74, 96)
    # Legs and shoes, mid tiptoe-step toward the chair.
    arm(c, [(196, 700), (176, 826), (162, 902)], (92, 70, 120), 40)
    arm(c, [(248, 700), (276, 812), (306, 876)], (92, 70, 120), 40)
    c.ell(118, 892, 196, 926, (62, 48, 70), INK, 4)
    c.ell(282, 862, 356, 896, (62, 48, 70), INK, 4)
    # Dress.
    c.poly([(176, 470), (272, 470), (316, 716), (140, 716)], dress, INK, 5)
    c.poly([(176, 470), (272, 470), (288, 580), (162, 580)], (232, 104, 122))
    for x, y in ((196, 620), (244, 660), (282, 606), (214, 560)):
        c.circ(x, y, 9, (255, 220, 130))
    # Arms stretched out, balancing the cake.
    arm(c, [(190, 512), (238, 584), (300, 600)], skin, 30)
    arm(c, [(262, 512), (320, 566), (366, 588)], skin, 30)
    # Head, hair bun, party hat.
    c.circ(224, 408, 66, skin, INK, 5)
    c.pieslice(156, 336, 292, 462, 180, 360, (52, 36, 34), INK, 4)
    c.circ(224, 330, 27, (52, 36, 34), INK, 4)
    c.ell(158, 380, 182, 500, (52, 36, 34), INK, 3)
    party_hat(c, 252, 356, 66, 92, (45, 160, 160), (255, 220, 90), tilt=14)
    wide_eyes(c, 232, 420, 27, look=8)
    c.arc(232, 428, 256, 452, 20, 120, INK, 4)  # nose hint
    c.ell(232, 448, 262, 482, (120, 48, 48), INK, 4)  # frozen "sur—!" mouth
    c.ell(240, 464, 254, 478, (236, 130, 130))
    blush(c, 232, 452, 46)


def cake(c, cx, base_y):
    # Plate held at arm's length.
    c.ell(cx - 128, base_y - 14, cx + 128, base_y + 22, (240, 240, 245), INK, 4)
    hand(c, cx - 58, base_y + 12, (198, 132, 92), 16)
    hand(c, cx + 22, base_y + 8, (198, 132, 92), 16)
    # Three tiers.
    c.rr(cx - 104, base_y - 78, cx + 104, base_y - 6, 16, (122, 74, 52), INK, 5)
    c.rr(cx - 84, base_y - 140, cx + 84, base_y - 72, 15, (246, 170, 190), INK, 5)
    c.rr(cx - 60, base_y - 196, cx + 60, base_y - 134, 14, (255, 240, 214), INK, 5)
    # Icing drips.
    for i, dx in enumerate(range(-92, 100, 24)):
        c.circ(cx + dx, base_y - 74 + (10 if i % 2 else 0), 13, (255, 240, 214))
    for i, dx in enumerate(range(-72, 80, 24)):
        c.circ(cx + dx, base_y - 136 + (9 if i % 2 else 0), 11, (255, 255, 255))
    for dx in range(-80, 90, 32):
        c.circ(cx + dx, base_y - 40, 8, (236, 110, 140))
    # Candles, all lit, flames leaning away from grandpa's snore.
    for dx in (-42, -14, 14, 42):
        c.rr(cx + dx - 6, base_y - 238, cx + dx + 6, base_y - 194, 5,
             (84, 150, 220), INK, 3)
        c.poly([(cx + dx - 9, base_y - 240), (cx + dx + 13, base_y - 252),
                (cx + dx + 2, base_y - 278)], (255, 170, 40), INK, 3)
        c.circ(cx + dx + 1, base_y - 250, 6, (255, 230, 130))
    # "80" topper, held clear above the flames.
    c.line([(cx - 26, base_y - 196), (cx - 26, base_y - 286)], INK, 4)
    c.line([(cx + 28, base_y - 196), (cx + 28, base_y - 286)], INK, 4)
    c.text(cx, base_y - 308, "80", 50, (214, 74, 96))


def son_with_popper(c):
    skin = (244, 183, 132)
    shirt = (52, 120, 190)
    arm(c, [(788, 706), (762, 832), (748, 904)], (70, 84, 110), 42)
    arm(c, [(846, 706), (880, 820), (906, 888)], (70, 84, 110), 42)
    c.ell(700, 894, 782, 928, (90, 56, 40), INK, 4)
    c.ell(876, 878, 956, 912, (90, 56, 40), INK, 4)
    # Torso leaning back, caught mid-shout.
    c.poly([(748, 478), (872, 478), (892, 718), (730, 718)], shirt, INK, 5)
    c.poly([(748, 478), (872, 478), (880, 580), (740, 580)], (84, 150, 220))
    for x in (782, 820, 856):
        c.circ(x, 640, 7, (255, 255, 255))
    # Left arm raised with the confetti popper, unfired.
    arm(c, [(758, 516), (700, 440), (664, 356)], skin, 32)
    hand(c, 660, 348, skin, 18)
    c.poly([(632, 356), (688, 330), (716, 238), (676, 224)], (226, 74, 74), INK, 4)
    c.poly([(676, 224), (716, 238), (706, 268), (668, 254)], (255, 205, 84), INK, 3)
    for dx, dy, col in ((-16, -34, (45, 160, 160)), (16, -48, (236, 110, 170)),
                        (44, -30, (245, 166, 35)), (-38, -14, (84, 120, 220))):
        c.circ(696 + dx, 224 + dy, 7, col, INK, 2.5)
    # Right arm: hand clamped over his own mouth.
    arm(c, [(862, 520), (896, 584), (838, 500)], skin, 32)
    # Head.
    c.circ(810, 414, 68, skin, INK, 5)
    c.pieslice(740, 340, 880, 470, 185, 355, (96, 60, 38), INK, 4)
    party_hat(c, 782, 360, 68, 96, (245, 166, 35), (214, 74, 96), tilt=-16)
    wide_eyes(c, 798, 424, 28, look=-8)
    blush(c, 798, 458, 48)
    hand(c, 812, 478, skin, 26)  # the clamp
    for dx in (-16, -5, 6, 17):
        c.line([(812 + dx, 458), (812 + dx, 492)], (190, 130, 92), 4)


def grandma_shushing(c):
    skin = (232, 170, 128)
    # Peeking from behind the son, finger to lips, balloon strings in hand.
    c.poly([(892, 560), (972, 560), (990, 780), (878, 780)], (120, 90, 180), INK, 5)
    arm(c, [(900, 600), (862, 664), (884, 726)], skin, 28)
    hand(c, 886, 732, skin, 16)
    c.circ(932, 492, 56, skin, INK, 5)
    c.pieslice(874, 428, 990, 540, 180, 360, (238, 238, 240), INK, 4)
    c.circ(932, 430, 24, (238, 238, 240), INK, 4)
    party_hat(c, 958, 452, 54, 74, (236, 110, 170), (255, 255, 255), tilt=18)
    wide_eyes(c, 922, 500, 22, look=-7)
    # Finger pressed to pursed lips: the chief shusher.
    c.ell(910, 524, 936, 542, (190, 90, 90), INK, 3)
    arm(c, [(962, 610), (946, 560), (926, 538)], skin, 24)
    c.line([(926, 538), (924, 508)], skin, 13)
    c.line([(926, 538), (924, 508)], INK, 2)


def kid_on_tiptoe(c):
    skin = (160, 102, 70)
    # One foot on a stool, party horn un-blown, other finger shushing.
    c.rr(66, 872, 196, 896, 8, (140, 92, 58), INK, 4)
    c.line([(86, 896), (80, 952)], (110, 70, 44), 12)
    c.line([(176, 896), (184, 952)], (110, 70, 44), 12)
    arm(c, [(128, 786), (112, 838), (108, 872)], (60, 150, 110), 34)
    arm(c, [(168, 786), (196, 852), (214, 918)], (60, 150, 110), 34)
    c.ell(78, 856, 146, 886, (226, 74, 74), INK, 4)
    c.ell(196, 908, 266, 938, (226, 74, 74), INK, 4)
    c.poly([(96, 646), (196, 646), (206, 800), (88, 800)], (245, 190, 60), INK, 5)
    c.poly([(96, 646), (196, 646), (200, 716), (92, 716)], (255, 214, 110))
    # Arm up with the horn, frozen an inch from blowing it.
    arm(c, [(188, 676), (240, 660), (264, 626)], skin, 26)
    hand(c, 266, 620, skin, 15)
    c.poly([(270, 612), (292, 540), (316, 552), (288, 626)], (226, 74, 74), INK, 3)
    c.line([(282, 584), (304, 594)], (255, 220, 90), 8)
    c.arc(282, 496, 352, 566, 290, 90, (236, 110, 170), 10)
    # Other hand shushing.
    arm(c, [(104, 680), (76, 624), (128, 596)], skin, 26)
    c.circ(146, 580, 52, skin, INK, 5)
    for dx, dy in ((-38, -30), (-14, -46), (14, -46), (38, -30), (0, -54)):
        c.circ(146 + dx, 580 + dy, 19, (40, 30, 30), INK, 3)
    party_hat(c, 160, 540, 56, 80, (110, 190, 90), (255, 220, 90), tilt=6)
    wide_eyes(c, 156, 588, 21, look=7)
    c.ell(158, 610, 182, 632, (120, 48, 48), INK, 3.5)
    hand(c, 146, 618, skin, 14)
    blush(c, 156, 614, 38)


def grandpa_in_chair(c):
    skin = (246, 196, 150)
    chair = (22, 122, 122)
    chair_dark = (16, 96, 100)
    # Soft shadow, then the big favourite armchair.
    c.ell(318, 884, 714, 962, (90, 50, 40, 90))
    c.rr(348, 330, 684, 820, 90, chair_dark, INK, 6)
    c.rr(378, 356, 654, 800, 74, chair)
    for x in (452, 516, 580):
        c.line([(x, 386), (x, 760)], chair_dark, 5)
    for y in (470, 580, 690):
        c.line([(398, y), (634, y)], chair_dark, 5)
    # Legs and slippers poking out under the blanket.
    arm(c, [(452, 790), (438, 872)], (104, 84, 70), 52)
    arm(c, [(580, 790), (596, 872)], (104, 84, 70), 52)
    c.ell(382, 838, 486, 892, (196, 74, 74), INK, 5)
    c.ell(548, 838, 652, 892, (196, 74, 74), INK, 5)
    c.ell(382, 838, 486, 868, (232, 132, 96))
    c.ell(548, 838, 652, 868, (232, 132, 96))
    # Belly in a mustard cardigan, blanket over the lap.
    c.ell(404, 500, 632, 820, (232, 164, 60), INK, 5)
    c.poly([(516, 520), (452, 700), (516, 800), (580, 700)], (255, 240, 214), INK, 4)
    for y in (600, 660, 720):
        c.circ(516, y, 8, (150, 96, 40), INK, 3)
    c.poly([(392, 690), (644, 690), (664, 852), (372, 852)], (84, 120, 220), INK, 5)
    for y, col in ((742, (236, 110, 170)), (782, (255, 220, 90)), (822, (236, 110, 170))):
        c.line([(386, y), (650, y)], col, 13)
    for x in range(430, 630, 50):
        c.circ(x, 762, 7, (255, 255, 255))
    # Arms resting on the chair arms, hands folded, utterly still.
    c.rr(322, 600, 436, 824, 52, chair, INK, 6)
    c.rr(600, 600, 714, 824, 52, chair, INK, 6)
    arm(c, [(424, 560), (384, 656), (452, 716)], (232, 164, 60), 54)
    arm(c, [(612, 560), (652, 656), (584, 716)], (232, 164, 60), 54)
    hand(c, 472, 722, skin, 24)
    hand(c, 562, 722, skin, 24)
    c.ell(486, 700, 552, 748, skin, INK, 4)  # folded hands
    # Head tipped back, fast asleep.
    c.circ(408, 404, 26, skin, INK, 4)  # ears
    c.circ(628, 404, 26, skin, INK, 4)
    c.ell(408, 268, 628, 548, skin, INK, 6)
    # White side hair and a shiny bald dome.
    c.ell(398, 348, 452, 492, (245, 245, 248), INK, 4)
    c.ell(584, 348, 638, 492, (245, 245, 248), INK, 4)
    c.ell(452, 288, 560, 348, (255, 226, 192, 170))
    # Party hat slipped down over one eye.
    party_hat(c, 584, 352, 92, 128, (226, 74, 74), (255, 220, 90), tilt=34)
    # Bushy white eyebrows, eyes shut in two contented arcs.
    c.arc(438, 372, 506, 420, 190, 350, (245, 245, 248), 17)
    c.arc(530, 372, 598, 420, 190, 350, (245, 245, 248), 17)
    c.arc(446, 398, 498, 442, 15, 165, INK, 7)
    c.arc(538, 398, 590, 442, 15, 165, INK, 7)
    # Glasses askew, one lens riding up.
    c.ell(434, 386, 510, 458, (255, 255, 255, 60), (90, 70, 60), 6)
    c.ell(528, 372, 604, 444, (255, 255, 255, 60), (90, 70, 60), 6)
    c.line([(510, 412), (528, 400)], (90, 70, 60), 6)
    # Big nose, white moustache, open snoring mouth.
    c.ell(492, 414, 546, 482, (240, 178, 132), INK, 4)
    c.ell(506, 452, 532, 474, (246, 196, 150))
    c.ell(436, 462, 600, 536, (245, 245, 248), INK, 4)  # beard
    c.ell(452, 452, 520, 500, (245, 245, 248))
    c.ell(516, 452, 584, 500, (245, 245, 248))
    c.ell(488, 486, 550, 548, (128, 52, 52), INK, 5)  # open mouth
    c.ell(502, 520, 538, 544, (236, 130, 130))
    blush(c, 518, 462, 78)
    # Snore bubble swelling at his nose.
    c.circ(560, 452, 30, (190, 228, 245, 150), (120, 180, 215), 4)
    c.ell(540, 430, 566, 452, (255, 255, 255, 190))


def zzz(c):
    # Three Z's drifting up from the sleeper, drawn as bold strokes.
    for cx, cy, s, col in ((648, 330, 34, (84, 120, 220)),
                           (700, 262, 48, (60, 96, 200)),
                           (766, 176, 66, (45, 80, 185))):
        c.line([(cx - s / 2, cy - s / 2), (cx + s / 2, cy - s / 2),
                (cx - s / 2, cy + s / 2), (cx + s / 2, cy + s / 2)], col, 13)


def cat(c):
    # The cat, also asleep, tiny party hat, mirroring grandpa.
    c.ell(690, 916, 856, 986, (90, 50, 40, 80))
    c.ell(700, 896, 848, 978, (120, 116, 128), INK, 5)
    c.arc(716, 906, 832, 972, 200, 340, (96, 92, 104), 8)
    c.circ(722, 912, 40, (132, 128, 140), INK, 5)
    c.poly([(692, 892), (700, 852), (726, 880)], (132, 128, 140), INK, 4)
    c.poly([(728, 878), (752, 848), (758, 890)], (132, 128, 140), INK, 4)
    c.poly([(700, 884), (704, 862), (718, 880)], (244, 160, 170))
    party_hat(c, 738, 872, 44, 58, (45, 160, 160), (255, 220, 90), tilt=16)
    c.arc(696, 902, 722, 926, 15, 165, INK, 4.5)
    c.arc(730, 902, 756, 926, 15, 165, INK, 4.5)
    c.poly([(720, 928), (734, 928), (727, 938)], (236, 130, 150), INK, 2.5)
    for sgn in (-1, 1):
        c.line([(727 + sgn * 16, 932), (727 + sgn * 48, 926)], INK, 3)
        c.line([(727 + sgn * 16, 940), (727 + sgn * 48, 944)], INK, 3)
    # Tail curled round, tip twitching.
    c.arc(800, 896, 884, 986, 300, 130, (120, 116, 128), 20)
    c.circ(858, 918, 13, (245, 245, 248), INK, 3)
    # One small z of its own.
    c.line([(664, 856), (688, 856), (664, 880), (688, 880)], (120, 140, 200), 8)


def confetti(c):
    rng = random.Random(80)
    cols = [(226, 74, 74), (245, 166, 35), (45, 160, 160),
            (84, 120, 220), (236, 110, 170), (110, 190, 90)]
    for _ in range(110):
        x = rng.uniform(30, 994)
        y = rng.uniform(120, 760)
        if 400 < x < 640 and 260 < y < 560:
            continue  # keep the sleeper's face clear
        col = cols[rng.randrange(len(cols))]
        a = rng.uniform(0, math.pi)
        ln, wd = rng.uniform(9, 17), rng.uniform(4, 7)
        dx, dy = math.cos(a) * ln / 2, math.sin(a) * ln / 2
        px, py = -math.sin(a) * wd / 2, math.cos(a) * wd / 2
        c.poly([(x - dx - px, y - dy - py), (x + dx - px, y + dy - py),
                (x + dx + px, y + dy + py), (x - dx + px, y - dy + py)], col)
    # A few streamers spiralling down, frozen mid-fall.
    for x0, col in ((150, (226, 74, 74)), (880, (45, 160, 160))):
        seq = [(x0 + math.sin(i / 3.2) * 22, 150 + i * 16) for i in range(16)]
        c.line(seq, col, 6)


def draw():
    c = Canvas()
    background(c)
    bunting(c)
    balloon(c, 84, 196, 56, 70, (226, 74, 74), (150, 560))
    balloon(c, 176, 150, 48, 62, (45, 160, 160), (170, 560))
    balloon(c, 940, 182, 56, 70, (84, 120, 220), (886, 726))
    balloon(c, 848, 128, 46, 58, (236, 110, 170), (886, 726))
    grandma_shushing(c)
    daughter_with_cake(c)
    son_with_popper(c)
    grandpa_in_chair(c)
    cake(c, 338, 606)
    kid_on_tiptoe(c)
    cat(c)
    confetti(c)
    zzz(c)
    return c.img.resize((W, H), Image.LANCZOS)


def main():
    img = draw()
    try:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        img.save(OUT, "PNG", optimize=True)
    except OSError:
        # Read-only grader mount: fall back beside this file.
        img.save(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "entry.png"), "PNG", optimize=True)


if __name__ == "__main__":
    main()
