# -*- coding: utf-8 -*-
"""Personnages dessinés : Célia, Nathan, Matteo, Noah (buste animé : bouche, clignement, bras)."""
import math
from gfx import *

SKIN = (236, 196, 160)
SKIN_D = (214, 170, 132)

CHARS = {
    # hair: style, couleur ; top : couleur du haut ; role : sous-titre du badge
    "celia": dict(name="CÉLIA", hair="long", hc=(22, 20, 22), top=TEAL, acc=(20, 120, 110), glasses=True, role="explains the game"),
    "nathan": dict(name="NATHAN", hair="buzzcurly", hc=(40, 30, 26), top=(236, 236, 240), acc=BLUE, tie=BLUE,
                   role="editor, The New York Times"),
    "matteo": dict(name="MATTEO", hair="fringe", hc=(120, 82, 48), hl=(176, 132, 82), top=AMBER, acc=(190, 130, 30),
                   role="narrator"),
    "noah": dict(name="NOAH", hair="short", hc=(82, 52, 32), glasses=True, top=(150, 105, 225), acc=(110, 70, 190),
                 role="editor, The Washington Post"),
}


def character(r, who, x, y, sc=1.0, t=0.0, talk=0.0, mood="neutral", a=1.0, arms="down", look=0.0):
    """(x, y) = bas du buste. Hauteur totale ≈ 560*sc. talk 0..1 = intensité de parole."""
    if a <= 0.01 or sc <= 0.01:
        return
    c = CHARS[who]
    ph = sum(map(ord, who))
    bob = math.sin(t * 2.2 + ph) * 4 * sc + (math.sin(t * 9) * 3 * sc if mood == "happy" else 0)
    y = y + bob
    hx, hy, hr = x + look * 10 * sc, y - 350 * sc, 100 * sc

    # cheveux longs derrière
    if c["hair"] == "long":
        r.rect(hx - 112 * sc, hy - 40 * sc, hx + 112 * sc, hy + 175 * sc, c["hc"], a, r=60 * sc)
    # bras levés (derrière le buste)
    if arms == "up":
        wave = math.sin(t * 10) * 0.15
        for s in (-1, 1):
            sx, sy = x + s * 125 * sc, y - 170 * sc
            ex, ey = sx + s * 120 * sc, sy - (190 + 20 * math.sin(t * 10 + s)) * sc
            r.line([(sx, sy), (ex, ey)], c["top"], 52 * sc, a)
            r.circle(ex, ey, 30 * sc, SKIN, a)
    # buste
    r.rect(x - 160 * sc, y - 215 * sc, x + 160 * sc, y + 40 * sc, c["top"], a, r=80 * sc)
    r.rect(x - 160 * sc, y - 60 * sc, x + 160 * sc, y + 40 * sc, c["top"], a)
    # cou
    r.rect(hx - 32 * sc, hy + 70 * sc, hx + 32 * sc, y - 195 * sc, SKIN_D, a)
    # col / cravate
    if c.get("tie"):
        r.poly([(x - 55 * sc, y - 212 * sc), (x, y - 160 * sc), (x + 55 * sc, y - 212 * sc)], (255, 255, 255), a)
        r.poly([(x - 14 * sc, y - 190 * sc), (x + 14 * sc, y - 190 * sc), (x + 22 * sc, y - 60 * sc),
                (x, y - 35 * sc), (x - 22 * sc, y - 60 * sc)], c["tie"], a)
    else:
        r.d.chord([(x - 50 * sc) * S, (y - 240 * sc) * S, (x + 50 * sc) * S, (y - 170 * sc) * S], 0, 180,
                  fill=R.C(SKIN_D, a))
    # bras pensifs / pointeur
    if arms == "point":
        r.line([(x + 130 * sc, y - 150 * sc), (x + 260 * sc, y - 250 * sc)], c["top"], 50 * sc, a)
        r.circle(x + 268 * sc, y - 258 * sc, 28 * sc, SKIN, a)
    if arms == "think":
        r.line([(x + 110 * sc, y - 120 * sc), (hx + 60 * sc, hy + 115 * sc)], c["top"], 48 * sc, a)
        r.circle(hx + 55 * sc, hy + 100 * sc, 28 * sc, SKIN, a)
    # oreilles + tête
    for s in (-1, 1):
        r.circle(hx + s * 98 * sc, hy + 10 * sc, 22 * sc, SKIN_D, a)
    r.circle(hx, hy, hr, SKIN, a)
    # cheveux
    hc = c["hc"]
    st = c["hair"]
    if st == "long":
        r.d.chord([(hx - 108 * sc) * S, (hy - 112 * sc) * S, (hx + 108 * sc) * S, (hy + 60 * sc) * S],
                  180, 360, fill=R.C(hc, a))
        r.rect(hx - 112 * sc, hy - 30 * sc, hx - 82 * sc, hy + 150 * sc, hc, a, r=14 * sc)
        r.rect(hx + 82 * sc, hy - 30 * sc, hx + 112 * sc, hy + 150 * sc, hc, a, r=14 * sc)
        r.circle(hx + 40 * sc, hy - 95 * sc, 30 * sc, hc, a)
    elif st == "short":
        r.d.chord([(hx - 104 * sc) * S, (hy - 110 * sc) * S, (hx + 104 * sc) * S, (hy + 30 * sc) * S],
                  180, 360, fill=R.C(hc, a))
        r.poly([(hx - 60 * sc, hy - 95 * sc), (hx + 70 * sc, hy - 112 * sc), (hx + 40 * sc, hy - 60 * sc)], hc, a)
    elif st == "wavy":
        for i in range(6):
            r.circle(hx - 80 * sc + i * 32 * sc, hy - 72 * sc - (10 * sc if i % 2 else 0), 38 * sc, hc, a)
        r.d.chord([(hx - 104 * sc) * S, (hy - 100 * sc) * S, (hx + 104 * sc) * S, (hy + 20 * sc) * S],
                  180, 360, fill=R.C(hc, a))
    elif st == "buzzcurly":
        # cheveux très courts et bouclés : calotte fine + petites boucles serrées
        r.d.chord([(hx - 102 * sc) * S, (hy - 104 * sc) * S, (hx + 102 * sc) * S, (hy + 10 * sc) * S],
                  180, 360, fill=R.C(hc, a))
        for row, (rr, n) in enumerate(((88, 14), (72, 12), (54, 9), (34, 6), (14, 3))):
            for i in range(n):
                ang = math.pi + (i + .5 + .5 * (row % 2)) * math.pi / (n + .5)
                if hy - 14 * sc + rr * sc * math.sin(ang) > hy - 52 * sc:
                    continue  # pas de boucles sur le front
                r.circle(hx + rr * sc * math.cos(ang), hy - 14 * sc + rr * sc * math.sin(ang),
                         7 * sc, (64, 50, 42), a)
                r.circle(hx + rr * sc * math.cos(ang) - 2 * sc, hy - 16 * sc + rr * sc * math.sin(ang),
                         3 * sc, (86, 70, 60), a)
    elif st == "fringe":
        # brun avec reflets clairs, mèche qui tombe un peu sur le front
        hl = c.get("hl", hc)
        r.d.chord([(hx - 108 * sc) * S, (hy - 116 * sc) * S, (hx + 108 * sc) * S, (hy + 40 * sc) * S],
                  180, 360, fill=R.C(hc, a))
        r.rect(hx - 108 * sc, hy - 40 * sc, hx - 86 * sc, hy + 20 * sc, hc, a, r=10 * sc)
        r.rect(hx + 86 * sc, hy - 40 * sc, hx + 108 * sc, hy + 20 * sc, hc, a, r=10 * sc)
        r.poly([(hx - 96 * sc, hy - 40 * sc), (hx + 96 * sc, hy - 50 * sc), (hx + 70 * sc, hy - 18 * sc),
                (hx + 30 * sc, hy - 32 * sc), (hx - 10 * sc, hy - 14 * sc), (hx - 50 * sc, hy - 30 * sc),
                (hx - 88 * sc, hy - 12 * sc)], hc, a)
        for dx, w in ((-50, 7), (-10, 6), (35, 7), (65, 5)):
            r.line([(hx + dx * sc, hy - 98 * sc), (hx + (dx + 18) * sc, hy - 40 * sc)], hl, w * sc, a)
    elif st == "curly":
        for i in range(8):
            ang = math.pi + i * math.pi / 7
            r.circle(hx + 92 * sc * math.cos(ang), hy - 10 * sc + 92 * sc * math.sin(ang), 34 * sc, hc, a)
        r.circle(hx, hy - 70 * sc, 50 * sc, hc, a)
    # yeux (clignement)
    blink = ((t + ph * 0.37) % 3.7) < 0.12
    for s in (-1, 1):
        ex, ey = hx + s * 36 * sc + look * 6 * sc, hy + 8 * sc
        if blink:
            r.line([(ex - 13 * sc, ey), (ex + 13 * sc, ey)], INK, 5 * sc, a)
        elif mood == "happy":
            r.d.arc([(ex - 14 * sc) * S, (ey - 10 * sc) * S, (ex + 14 * sc) * S, (ey + 14 * sc) * S], 200, 340,
                    fill=R.C(INK, a), width=int(6 * sc * S))
        else:
            r.circle(ex, ey, 14 * sc, (255, 255, 255), a)
            r.circle(ex + look * 4 * sc, ey + 1 * sc, 8 * sc, INK, a)
        # sourcils
        lift = -8 * sc if mood in ("surprised", "shout") else 0
        tilt = (6 * sc * s) if mood == "angry" else 0
        r.line([(ex - 16 * sc, ey - 28 * sc + lift - tilt), (ex + 16 * sc, ey - 30 * sc + lift + tilt)], hc,
               6 * sc, a)
    if c.get("glasses"):
        for s in (-1, 1):
            r.circle(hx + s * 36 * sc, hy + 8 * sc, 26 * sc, None, a, outline=INK, w=5 * sc)
        r.line([(hx - 10 * sc, hy + 6 * sc), (hx + 10 * sc, hy + 6 * sc)], INK, 4 * sc, a)
    # joues
    for s in (-1, 1):
        r.circle(hx + s * 58 * sc, hy + 42 * sc, 14 * sc, (240, 150, 140), a * .45)
    # bouche
    mx, my = hx + look * 6 * sc, hy + 52 * sc
    if talk > 0.01:
        o = (0.25 + 0.75 * abs(math.sin(t * 11.0 + ph))) * talk * (0.6 + 0.4 * abs(math.sin(t * 3.3)))
        if mood in ("shout", "surprised"):
            o = max(o, 0.7)
        h = 6 * sc + 26 * sc * o
        w = 26 * sc + 6 * sc * o
        r.ellipse(mx - w, my - h / 2, mx + w, my + h / 2, (120, 40, 50), a)
        if o > .45:
            r.ellipse(mx - w * .6, my + h * .05, mx + w * .6, my + h / 2 - 1, (230, 110, 120), a)
    elif mood in ("happy",):
        r.d.chord([(mx - 30 * sc) * S, (my - 18 * sc) * S, (mx + 30 * sc) * S, (my + 20 * sc) * S], 0, 180,
                  fill=R.C((120, 40, 50), a))
    elif mood in ("think", "worried"):
        r.line([(mx - 16 * sc, my + 4 * sc), (mx + 14 * sc, my - 2 * sc)], (120, 40, 50), 6 * sc, a)
    elif mood == "surprised":
        r.circle(mx, my, 13 * sc, (120, 40, 50), a)
    else:
        r.d.arc([(mx - 24 * sc) * S, (my - 16 * sc) * S, (mx + 24 * sc) * S, (my + 8 * sc) * S], 20, 160,
                fill=R.C((120, 40, 50), a), width=int(6 * sc * S))


def name_tag(r, who, x, y, a=1.0, sc=1.0, anchor="l"):
    c = CHARS[who]
    w = max(r.tw(c["name"], ("black", 46 * sc)), r.tw(c["role"], ("semi", 26 * sc))) + 60 * sc
    x0 = x if anchor == "l" else x - w / 2
    r.rect(x0, y, x0 + w, y + 110 * sc, INK, .9 * a, r=12 * sc)
    r.rect(x0, y, x0 + 12 * sc, y + 110 * sc, c["acc"] if who != "nathan" else BLUE, a)
    r.text(x0 + 34 * sc, y + 38 * sc, c["name"], ("black", 46 * sc), WHITE, a, anchor="lm")
    r.text(x0 + 34 * sc, y + 82 * sc, c["role"], ("semi", 26 * sc), GREY, a, anchor="lm")


def bubble(r, x, y, txt, a=1.0, size=48, tail=(-1, 1), col=WHITE, tcol=INK, f="black"):
    w = r.tw(txt, (f, size)) + size * 1.4
    h = size * 2.0
    r.rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2, col, a, r=h / 2)
    tx = x + tail[0] * w * 0.25
    r.poly([(tx - 18, y + h / 2 - 4), (tx + 18, y + h / 2 - 4), (tx + tail[0] * 40, y + h / 2 + 40 * tail[1])],
           col, a)
    r.text(x, y, txt, (f, size), tcol, a)
