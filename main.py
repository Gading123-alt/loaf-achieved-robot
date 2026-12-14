#!/usr/bin/env python3
"""Loaf Achieved: a flour-dusted kitchen robot hoists its first sourdough.

Stdlib-only procedural rasterizer. Draws one 1024x1024 PNG: a tiny earnest
robot, face and apron dusted white after losing a fight with a flour bag,
both arms hoisting a board whose lopsided loaf is sliding off the end.
Charm first, comedic timing second, clarity always: one focal point, the
hopeful face under the sagging loaf, warm uncluttered kitchen behind.
"""
import math
import os
import random
import struct
import zlib

W = H = 1024
rows = [bytearray(W * 3) for _ in range(H)]
rng = random.Random(20261214)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else int(v)


def span(y, x0, x1, color, alpha=255):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    row = rows[y]
    r, g, b = color
    if alpha >= 255:
        row[x0 * 3:(x1 + 1) * 3] = bytes((r, g, b)) * (x1 - x0 + 1)
    elif alpha > 0:
        ia = 255 - alpha
        for x in range(x0, x1 + 1):
            i = x * 3
            row[i] = (r * alpha + row[i] * ia) // 255
            row[i + 1] = (g * alpha + row[i + 1] * ia) // 255
            row[i + 2] = (b * alpha + row[i + 2] * ia) // 255


def ellipse(cx, cy, rx, ry, color, alpha=255):
    y0 = max(0, int(cy - ry))
    y1 = min(H - 1, int(cy + ry))
    for y in range(y0, y1 + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(max(0.0, 1.0 - t * t))
        span(y, cx - dx, cx + dx, color, alpha)


def ring(cx, cy, rx, ry, width, color, alpha=255, a0=0.0, a1=360.0):
    steps = max(24, int(max(rx, ry) * 2.2))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        ellipse(cx + rx * math.cos(a), cy + ry * math.sin(a),
                width, width, color, alpha)


def rrect(x0, y0, x1, y1, rad, color, alpha=255):
    for y in range(max(0, int(y0)), min(H - 1, int(y1)) + 1):
        if y < y0 + rad:
            dy = y0 + rad - y
        elif y > y1 - rad:
            dy = y - (y1 - rad)
        else:
            dy = 0
        inset = rad - math.sqrt(max(0.0, rad * rad - dy * dy)) if dy else 0
        span(y, x0 + inset, x1 - inset, color, alpha)


def poly(points, color, alpha=255):
    ys = [p[1] for p in points]
    y0 = max(0, int(min(ys)))
    y1 = min(H - 1, int(max(ys)))
    n = len(points)
    for y in range(y0, y1 + 1):
        nodes = []
        for i in range(n):
            x_a, y_a = points[i]
            x_b, y_b = points[(i + 1) % n]
            if (y_a <= y < y_b) or (y_b <= y < y_a):
                nodes.append(x_a + (y - y_a) * (x_b - x_a) / (y_b - y_a))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            span(y, nodes[i], nodes[i + 1], color, alpha)


def stroke(points, width, color, alpha=255):
    for i in range(len(points) - 1):
        x_a, y_a = points[i]
        x_b, y_b = points[i + 1]
        steps = max(2, int(math.hypot(x_b - x_a, y_b - y_a) / max(2.0, width * 0.45)))
        for s in range(steps + 1):
            t = s / steps
            ellipse(x_a + (x_b - x_a) * t, y_a + (y_b - y_a) * t,
                    width, width, color, alpha)


def bezier(p0, p1, p2, width, color, alpha=255):
    pts = []
    for i in range(33):
        t = i / 32
        u = 1 - t
        pts.append((u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0],
                    u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]))
    stroke(pts, width, color, alpha)


def capsule(x_a, y_a, x_b, y_b, width, color, alpha=255):
    stroke([(x_a, y_a), (x_b, y_b)], width, color, alpha)


def star(cx, cy, r, color, alpha=255):
    pts = []
    for i in range(8):
        a = math.pi * i / 4 - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.34
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    poly(pts, color, alpha)


def puff(cx, cy, scale, alpha=210):
    for dx, dy, r in ((-0.62, 0.10, 0.52), (-0.25, -0.28, 0.62),
                      (0.22, -0.34, 0.70), (0.62, 0.02, 0.55),
                      (0.0, 0.22, 0.66)):
        ellipse(cx + dx * scale, cy + dy * scale, r * scale, r * scale * 0.78,
                (255, 252, 244), alpha)
    ellipse(cx - scale * 0.18, cy - scale * 0.30, scale * 0.42,
            scale * 0.26, (255, 255, 255), min(255, alpha + 30))


def speckles(cx, cy, rx, ry, count, color, alpha, rmax=4):
    for _ in range(count):
        a = rng.uniform(0, math.tau)
        d = math.sqrt(rng.uniform(0, 1))
        r = rng.uniform(1.2, rmax)
        ellipse(cx + rx * d * math.cos(a), cy + ry * d * math.sin(a),
                r, r * 0.75, color, alpha)


# ---------------------------------------------------------------- kitchen
def kitchen():
    top = (250, 216, 160)
    bot = (226, 154, 96)
    for y in range(H):
        t = y / H
        span(y, 0, W - 1, tuple(clamp(top[i] + (bot[i] - top[i]) * t)
                                for i in range(3)))
    # warm radial glow behind the robot
    for r, a in ((520, 26), (430, 30), (340, 34), (255, 38)):
        ellipse(512, 500, r, r * 0.92, (255, 238, 190), a)
    # faint wall tiles
    for x in range(64, W, 128):
        for y in range(0, 800, 4):
            span(y, x, x + 2, (255, 240, 210), 46)
    for y in range(96, 800, 128):
        span(y, 0, W - 1, (255, 240, 210), 46)
        span(y + 1, 0, W - 1, (255, 240, 210), 46)
    # window, upper left, morning light
    rrect(58, 66, 318, 372, 26, (146, 92, 58))
    rrect(76, 84, 300, 354, 18, (255, 224, 168))
    for y in range(84, 355):
        t = (y - 84) / 270
        span(y, 80, 296, (clamp(255 - 18 * t), clamp(232 - 44 * t),
                          clamp(176 - 40 * t)))
    ellipse(150, 150, 52, 52, (255, 246, 205), 235)
    ellipse(150, 150, 86, 86, (255, 240, 190), 90)
    ellipse(238, 300, 92, 42, (196, 128, 84), 150)
    ellipse(120, 322, 96, 38, (178, 112, 74), 150)
    span(84, 182, 194, (146, 92, 58))
    for y in range(84, 355):
        span(y, 182, 194, (146, 92, 58))
    span(212, 76, 300, (146, 92, 58))
    span(213, 76, 300, (146, 92, 58))
    span(214, 76, 300, (146, 92, 58))
    span(215, 76, 300, (146, 92, 58))
    # curtain
    poly([(76, 84), (150, 84), (118, 250), (84, 354), (76, 354)],
         (214, 96, 84), 235)
    poly([(300, 84), (252, 84), (282, 354), (300, 354)], (214, 96, 84), 235)
    for i in range(5):
        bezier((92 + i * 12, 92), (104 + i * 8, 220), (90 + i * 7, 344),
               3, (176, 70, 62), 160)
    # light shaft from the window
    poly([(300, 120), (760, 430), (700, 700), (300, 354)],
         (255, 244, 200), 34)
    # shelf with jars, upper right
    rrect(688, 238, 968, 262, 8, (146, 92, 58))
    rrect(688, 238, 968, 248, 6, (176, 116, 72))
    for jx, jw, jh, jc in ((712, 58, 92, (238, 196, 120)),
                           (788, 48, 74, (196, 220, 196)),
                           (852, 62, 104, (244, 214, 176))):
        rrect(jx, 238 - jh, jx + jw, 238, 12, jc, 235)
        rrect(jx + 4, 238 - jh - 16, jx + jw - 4, 238 - jh + 4, 7,
              (168, 84, 62))
        ellipse(jx + jw * 0.32, 238 - jh * 0.55, 7, jh * 0.30,
                (255, 255, 255), 120)
    # little plant on the shelf
    poly([(928, 238), (964, 238), (956, 196), (936, 196)], (196, 104, 72))
    for lx, ly, lr in ((922, 168, 20), (946, 148, 24), (970, 168, 20),
                       (934, 182, 17), (960, 182, 17)):
        ellipse(lx, ly, lr, lr * 1.25, (92, 150, 92), 240)
        ellipse(lx - 5, ly - 8, lr * 0.45, lr * 0.6, (128, 184, 116), 200)
    # pendant lamp, top right corner
    capsule(884, 0, 884, 66, 4, (110, 70, 48))
    poly([(838, 122), (930, 122), (902, 62), (866, 62)], (52, 116, 116))
    ellipse(884, 128, 30, 14, (255, 226, 150))
    ellipse(884, 150, 92, 62, (255, 232, 170), 52)
    # bunting across the top, kept to the edges
    for i, bx in enumerate(range(352, 700, 58)):
        by = 34 + 16 * math.sin(i * 1.1)
        cols = [(214, 96, 84), (244, 184, 92), (92, 160, 152),
                (240, 150, 140)]
        poly([(bx, by), (bx + 44, by + 4), (bx + 22, by + 52)],
             cols[i % 4], 225)
    bezier((340, 30), (512, 66), (692, 30), 3, (146, 92, 58), 200)


def counter():
    # counter top and front
    poly([(0, 856), (W, 856), (W, 896), (0, 896)], (196, 130, 80))
    for y in range(896, H):
        t = (y - 896) / 128
        span(y, 0, W - 1, (clamp(158 - 34 * t), clamp(100 - 24 * t),
                           clamp(60 - 16 * t)))
    span(856, 0, W - 1, (232, 172, 112))
    span(857, 0, W - 1, (232, 172, 112))
    for i in range(26):
        y = 866 + rng.uniform(0, 140)
        x = rng.uniform(0, 760)
        bezier((x, y), (x + 110, y + rng.uniform(-5, 5)),
               (x + 240, y + rng.uniform(-4, 4)), 2, (120, 74, 42), 110)
    for x in range(128, W, 256):
        for y in range(906, H, 4):
            span(y, x, x + 3, (110, 68, 40), 130)


# ---------------------------------------------------------------- robot
TEAL = (52, 128, 128)
TEAL_D = (36, 94, 98)
CREAM = (246, 233, 210)
FACE = (24, 62, 62)


def arms():
    # raised arms OUTSIDE the head silhouette so the hoist reads at a glance
    capsule(356, 736, 250, 392, 36, TEAL_D)
    capsule(356, 736, 250, 392, 28, TEAL)
    capsule(668, 736, 792, 348, 36, TEAL_D)
    capsule(668, 736, 792, 348, 28, TEAL)
    ellipse(288, 566, 42, 42, TEAL_D)
    ellipse(288, 566, 33, 33, TEAL)
    ellipse(744, 546, 42, 42, TEAL_D)
    ellipse(744, 546, 33, 33, TEAL)
    ellipse(288, 566, 14, 14, (244, 184, 92))
    ellipse(744, 546, 14, 14, (244, 184, 92))
    capsule(356, 736, 250, 392, 9, (110, 184, 176), 120)
    capsule(668, 736, 792, 348, 9, (110, 184, 176), 120)
    # flour smears up both arms: it lost the fight, and shows it
    speckles(292, 510, 32, 130, 46, (255, 252, 244), 200, 7)
    speckles(742, 490, 32, 130, 46, (255, 252, 244), 200, 7)


def body():
    ellipse(512, 780, 196, 168, TEAL_D)
    ellipse(512, 768, 188, 160, TEAL)
    ellipse(452, 700, 92, 74, (110, 184, 176), 110)
    # neck ring
    rrect(452, 622, 572, 668, 18, (244, 184, 92))
    rrect(452, 622, 572, 640, 14, (250, 206, 122))
    # apron, flour-dusted, red gingham trim
    poly([(408, 676), (616, 676), (656, 918), (368, 918)], (252, 246, 232))
    poly([(408, 676), (616, 676), (628, 740), (396, 740)], (244, 234, 214))
    for x in range(392, 650, 36):
        capsule(x, 700, x - 14, 912, 4, (226, 110, 96), 52)
    for y in range(716, 916, 36):
        span(y, 380, 644, (226, 110, 96), 44)
        span(y + 1, 380, 644, (226, 110, 96), 44)
    # apron straps and bow
    capsule(428, 682, 462, 628, 11, (226, 110, 96))
    capsule(596, 682, 562, 628, 11, (226, 110, 96))
    ellipse(372, 724, 26, 15, (226, 110, 96))
    ellipse(652, 724, 26, 15, (226, 110, 96))
    ellipse(512, 676, 30, 20, (214, 96, 84))
    # pocket with a tiny wheat sprig
    rrect(452, 756, 572, 848, 14, (244, 234, 214))
    rrect(452, 756, 572, 776, 10, (226, 110, 96), 200)
    capsule(512, 840, 512, 790, 4, (196, 150, 74))
    for i in range(4):
        ellipse(496, 832 - i * 13, 13, 7, (228, 178, 92))
        ellipse(528, 832 - i * 13, 13, 7, (228, 178, 92))
    # flour handprints and smears on the apron: the battle, remembered
    speckles(452, 724, 56, 52, 44, (255, 255, 255), 205, 8)
    speckles(592, 820, 52, 44, 36, (255, 255, 255), 195, 7)
    for dx, dy in ((-15, -20), (0, -26), (15, -20), (-22, -5), (22, -5)):
        ellipse(440 + dx, 718 + dy, 7, 12, (255, 255, 255), 220)
    ellipse(440, 728, 22, 18, (255, 255, 255), 220)
    # chest light, glowing with pride
    ellipse(512, 712, 17, 17, (255, 214, 110))
    ellipse(512, 712, 30, 30, (255, 214, 110), 80)
    ellipse(506, 706, 6, 6, (255, 255, 255), 230)


def head():
    # ear knobs
    for ex in (276, 748):
        ellipse(ex, 512, 52, 64, TEAL_D)
        ellipse(ex, 512, 42, 54, TEAL)
        ellipse(ex, 512, 20, 28, (244, 184, 92))
        ellipse(ex - 6, 492, 8, 12, (255, 240, 200), 180)
    # bent side antenna poking out past the left ear, flour on its tip
    bezier((292, 452), (228, 420), (196, 452), 8, TEAL_D)
    ellipse(192, 456, 20, 20, (226, 110, 96))
    ellipse(185, 448, 7, 7, (255, 220, 205), 220)
    puff(192, 432, 36, 190)
    # shell
    ellipse(512, 512, 240, 202, (214, 192, 158))
    ellipse(512, 504, 240, 202, CREAM)
    ellipse(512, 560, 226, 150, (232, 210, 176), 120)
    ellipse(408, 392, 110, 62, (255, 252, 240), 150)
    # flour cap along the top of the head
    for dx, r in ((-150, 52), (-84, 66), (-12, 74), (62, 66), (132, 52)):
        ellipse(512 + dx, 330 - abs(dx) * 0.16, r, r * 0.52,
                (255, 252, 244), 235)
    speckles(512, 348, 190, 42, 70, (255, 255, 255), 220, 7)
    # face screen
    ellipse(512, 522, 192, 156, (16, 44, 46))
    ellipse(512, 514, 192, 156, FACE)
    ellipse(512, 470, 168, 108, (34, 88, 88), 130)
    ellipse(420, 428, 78, 40, (120, 200, 190), 70)
    # rivets
    for a in range(0, 360, 45):
        ellipse(512 + 222 * math.cos(math.radians(a)),
                504 + 186 * math.sin(math.radians(a)), 7, 7,
                (196, 164, 120))
    # wide hopeful eye, looking up at the loaf
    ellipse(428, 500, 54, 68, (255, 176, 64), 90)
    ellipse(428, 500, 44, 58, (255, 196, 84))
    ellipse(438, 484, 24, 34, (96, 52, 28))
    ellipse(448, 466, 11, 15, (255, 255, 255))
    ellipse(424, 512, 6, 8, (255, 240, 210), 220)
    # the other eye squinting shut with pride
    bezier((548, 512), (596, 458), (648, 508), 15, (255, 176, 64), 90)
    bezier((548, 512), (596, 458), (648, 508), 11, (255, 204, 96))
    # brows: one up in hope, one down in effort
    bezier((384, 420), (428, 398), (474, 416), 8, (255, 220, 150), 230)
    bezier((552, 428), (598, 414), (644, 430), 8, (255, 220, 150), 230)
    # cheeks
    ellipse(372, 578, 40, 22, (244, 140, 120), 175)
    ellipse(652, 578, 40, 22, (244, 140, 120), 175)
    # open proud smile with one tooth
    ellipse(512, 596, 52, 42, (146, 62, 52))
    ellipse(512, 618, 34, 20, (240, 130, 118))
    rrect(488, 562, 516, 588, 6, (255, 252, 244))
    ellipse(512, 566, 58, 22, FACE)
    bezier((458, 580), (512, 636), (566, 580), 7, (255, 220, 170), 220)
    # flour dust on the face itself: forehead smear, cheek patch, nose dot
    ellipse(398, 414, 46, 22, (255, 252, 244), 165)
    ellipse(642, 544, 28, 16, (255, 252, 244), 115)
    ellipse(512, 548, 16, 11, (255, 252, 244), 230)
    speckles(512, 500, 176, 140, 80, (255, 255, 255), 170, 5)


def loaf_and_board():
    # board, tilted and wider than the loaf: the loaf is already winning
    poly([(168, 338), (862, 272), (874, 318), (180, 388)], (128, 78, 44))
    poly([(168, 338), (862, 272), (866, 292), (174, 360)], (196, 138, 84))
    poly([(174, 360), (866, 292), (874, 318), (180, 388)], (164, 106, 62))
    for i in range(4):
        bezier((210, 352 - i * 3), (520, 312 - i * 3), (830, 284 - i * 2),
               2, (130, 82, 46), 130)
    ellipse(196, 360, 15, 11, (110, 68, 40))
    # hands gripping under the board, fingers curled over the front edge
    for hx, hy in ((248, 384), (814, 336)):
        ellipse(hx, hy, 42, 36, TEAL_D)
        ellipse(hx, hy - 4, 36, 30, TEAL)
        for f in (-24, -8, 8, 24):
            ellipse(hx + f, hy - 30, 11, 16, TEAL)
            ellipse(hx + f, hy - 38, 8, 8, (255, 252, 244), 200)
        speckles(hx, hy, 30, 24, 22, (255, 252, 244), 210, 6)
    # the lopsided loaf: tall proud dome, sagging droop sliding right
    ellipse(508, 238, 222, 108, (168, 102, 52))
    ellipse(500, 226, 222, 108, (206, 140, 72))
    ellipse(398, 198, 122, 96, (222, 158, 84))
    ellipse(398, 184, 108, 82, (236, 176, 98))
    ellipse(698, 262, 96, 80, (196, 128, 64))
    ellipse(734, 316, 48, 62, (206, 140, 72))
    ellipse(740, 362, 32, 40, (196, 128, 64))
    ellipse(458, 164, 138, 58, (248, 198, 122), 170)
    ellipse(520, 304, 196, 40, (146, 86, 42), 150)
    # scoring slashes, opening pale
    for sx, sy, ex, ey in ((322, 188, 414, 146), (444, 168, 544, 134),
                           (564, 186, 656, 160)):
        bezier((sx, sy), ((sx + ex) / 2, sy - 30), (ex, ey), 9,
               (250, 226, 178))
        bezier((sx, sy), ((sx + ex) / 2, sy - 30), (ex, ey), 4,
               (255, 242, 208))
    # flour dusting on the crust
    speckles(492, 190, 196, 78, 130, (255, 248, 232), 190, 7)
    speckles(548, 252, 204, 64, 96, (150, 90, 44), 170, 5)
    ellipse(380, 150, 76, 30, (255, 250, 238), 180)
    # crumbs escaping off the sliding end
    for cx, cy, r in ((828, 392, 13), (856, 448, 10), (812, 492, 8),
                      (872, 520, 7), (796, 560, 6)):
        ellipse(cx, cy, r, r * 0.8, (222, 158, 84))
        ellipse(cx - r * 0.3, cy - r * 0.3, r * 0.45, r * 0.35,
                (248, 198, 122))
    # pride sparkles around the loaf
    star(232, 168, 30, (255, 214, 110))
    star(806, 150, 24, (255, 214, 110))
    star(700, 92, 18, (255, 226, 150))
    star(300, 92, 16, (255, 226, 150))
    # flour cloud bursting off the board's low end, clear of the hands
    puff(196, 300, 44, 170)
    puff(884, 268, 40, 160)


def props():
    # the defeated flour bag, tipped over on the counter, still spilling
    poly([(96, 872), (128, 742), (238, 726), (282, 812), (252, 872)],
         (238, 222, 196))
    poly([(128, 742), (238, 726), (252, 776), (140, 792)], (226, 110, 96))
    poly([(140, 792), (252, 776), (262, 812), (146, 826)], (250, 240, 220))
    ellipse(196, 800, 34, 26, (214, 96, 84), 220)
    capsule(196, 822, 196, 786, 4, (255, 240, 210))
    for i in range(3):
        ellipse(184, 814 - i * 10, 10, 6, (255, 240, 210))
        ellipse(208, 814 - i * 10, 10, 6, (255, 240, 210))
    ellipse(292, 868, 86, 22, (255, 252, 244), 235)
    ellipse(252, 852, 52, 18, (255, 255, 255), 235)
    speckles(300, 856, 110, 26, 70, (255, 255, 255), 220, 6)
    puff(150, 706, 52, 180)
    # mixing bowl with a spoon, lower right
    poly([(742, 812), (936, 812), (900, 896), (778, 896)], (52, 128, 128))
    poly([(742, 812), (936, 812), (928, 842), (750, 842)], (36, 94, 98))
    ellipse(839, 812, 97, 20, (250, 240, 220))
    ellipse(839, 808, 78, 15, (255, 252, 244))
    capsule(884, 806, 946, 726, 9, (196, 138, 84))
    ellipse(952, 716, 20, 26, (196, 138, 84))
    ellipse(952, 716, 12, 17, (222, 170, 112))
    speckles(839, 856, 70, 34, 40, (255, 252, 244), 190, 6)
    # two eggs waiting their turn
    for ex in (700, 742):
        ellipse(ex, 884, 24, 30, (250, 238, 220))
        ellipse(ex - 7, 872, 8, 12, (255, 255, 255), 220)


def atmosphere():
    # drifting flour motes in the window light
    for _ in range(240):
        x = rng.uniform(40, 984)
        y = rng.uniform(40, 900)
        r = rng.uniform(1.5, 5.5)
        ellipse(x, y, r, r, (255, 252, 244), rng.randint(60, 190))
    puff(150, 590, 54, 140)
    puff(884, 600, 50, 130)


def finish():
    # gentle grain and vignette, deterministic
    noise = rng.randbytes(W * H)
    for y in range(H):
        row = rows[y]
        dy = (y - 500) / 720
        base = y * W
        for x in range(W):
            dx = (x - 512) / 720
            vig = 1.0 - 0.16 * max(0.0, dx * dx + dy * dy - 0.28)
            grain = (noise[base + x] - 128) // 76
            i = x * 3
            row[i] = clamp(row[i] * vig + grain)
            row[i + 1] = clamp(row[i + 1] * vig + grain)
            row[i + 2] = clamp(row[i + 2] * vig + grain)


def write_png(path):
    raw = b"".join(b"\x00" + bytes(row) for row in rows)
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))
    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(raw, 9)) +
           chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)
    os.chmod(path, 0o644)


def main():
    kitchen()
    arms()
    body()
    head()
    loaf_and_board()
    counter()
    props()
    atmosphere()
    finish()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
