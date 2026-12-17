#!/usr/bin/env python3
"""Vidéo d'invitation « LES DÉCHUS DU 31 » : générique façon télé-réalité.

Usage : python3 generate.py   ->  out/invitation_31.mp4 (1080x1920, 30 fps, ~44 s)
Les photos sont dans photos/01..10, les polices dans assets/fonts.
Tout (images, animations, musique, bruitages) est généré par ce script.
"""
import math, os, random, subprocess, sys, wave
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
BPM = 120
BEAT = 60 / BPM
INTRO_END = 5.0           # début du premier candidat
CARD = 3.0                # 6 temps par candidat
CARDS_END = INTRO_END + 10 * CARD   # 35.0
GRID_END = 38.0
DURATION = 44.0

GOLD = (255, 205, 80)
PINK = (255, 50, 140)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (235, 30, 45)

FRIENDS = [
    # nom, phrase, gag, (haut, bas) recadrage, (fx, fy) point d'intérêt
    ("Carles", "L'homme qui tabasse les flics", "STATUT : EN LIBERTÉ (POUR L'INSTANT)", (13, 2610), (0.5, 0.50)),
    ("VDM", "L'homme qui tape sur du bleu #Guindaille", "HYDRATATION : 0 %", (355, 2268), (0.42, 0.34)),
    ("Vranken", "L'homme qui ressemble à un mafiosi", "NE POSEZ PAS DE QUESTIONS", (0, 2000), (0.5, 0.50)),
    ("Bodix", "L'homme qui n'a plus de voiture", "ARRIVÉE PRÉVUE : À PIED", (170, 2622), (0.5, 0.47)),
    ("Victor", "L'homme au gros litron", "IL RAMÈNE LE SIEN", (0, 2622), (0.5, 0.45)),
    ("Matcop", "L'homme fait par l'IA", "PROMPT : « UN MEC NORMAL »", (170, 2469), (0.5, 0.50)),
    ("Raphbay", "L'homme le moins soûl de Wallonie", ("METER", 0.04, "SUSPECT"), (157, 2466), (0.5, 0.38)),
    ("Rastel", "L'homme le plus soûl de Wallonie", ("METER", 0.86, "INQUIÉTANT"), (200, 2423), (0.5, 0.38)),
    ("Tibzer", "L'homme le plus soûl de Belgique", ("METER", 1.0, "ERREUR : CAPTEUR HS"), (170, 2622), (0.5, 0.47)),
    ("Raphcat", "L'homme des jeux d'argent", "A PARIÉ SUR SON PROPRE RETARD", (0, 1987), (0.5, 0.33)),
]
PHOTOS = ["01.png", "02.png", "03.jpg", "04.png", "05.png", "06.png", "07.png", "08.png", "09.png", "10.jpg"]


# ---------------------------------------------------------------- utilitaires
def font(name, size):
    return ImageFont.truetype(os.path.join(HERE, "assets", "fonts", name), size)

ANTON = lambda s: font("Anton-Regular.ttf", s)
BEBAS = lambda s: font("BebasNeue-Regular.ttf", s)
MARKER = lambda s: font("PermanentMarker-Regular.ttf", s)

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease_out(x):
    x = clamp(x); return 1 - (1 - x) ** 3

def ease_back(x, s=1.9):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

def prog(t, t0, dur):
    return clamp((t - t0) / dur)

def text_layer(text, fnt, fill, stroke=0, stroke_fill=BLACK, shadow=True, pad=30):
    box = fnt.getbbox(text, stroke_width=stroke)
    w, h = box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    org = (pad - box[0], pad - box[1])
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((org[0] + 8, org[1] + 10), text, font=fnt, fill=(0, 0, 0, 200),
                                stroke_width=stroke, stroke_fill=(0, 0, 0, 200))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8)))
        d = ImageDraw.Draw(im)
    d.text(org, text, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im

def wrap(text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if fnt.getlength(trial) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    return lines

def tape(text, fnt, fg, bg, maxw=900, angle=-2.5, padx=34, pady=18):
    lines = wrap(text, fnt, maxw)
    asc, desc = fnt.getmetrics()
    lh = asc + desc
    tw = int(max(fnt.getlength(l) for l in lines))
    w, h = tw + 2 * padx, lh * len(lines) + 2 * pady
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((20, 20, 20 + w, 20 + h), radius=14, fill=bg)
    for i, l in enumerate(lines):
        d.text((20 + padx + (tw - fnt.getlength(l)) / 2, 20 + pady + i * lh), l, font=fnt, fill=fg)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)

def stamp(text, fnt, color, angle=-8):
    box = fnt.getbbox(text)
    w, h = box[2] - box[0] + 60, box[3] - box[1] + 44
    im = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((10, 10, 10 + w, 10 + h), outline=color, width=8)
    d.text((10 + 30 - box[0], 10 + 22 - box[1]), text, font=fnt, fill=color)
    return im.rotate(angle, resample=Image.BICUBIC, expand=True)

def paste(base, layer, cx, cy, scale=1.0, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    L = layer
    if abs(scale - 1) > 1e-3:
        L = L.resize((max(1, int(L.width * scale)), max(1, int(L.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.05:
        L = L.rotate(rot, resample=Image.BILINEAR, expand=True)
    if alpha < 0.999:
        a = L.getchannel("A").point(lambda v: int(v * alpha))
        L = L.copy(); L.putalpha(a)
    base.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2))) if (
        0 <= int(cx - L.width / 2) and 0 <= int(cy - L.height / 2)
        and int(cx - L.width / 2) + L.width <= base.width and int(cy - L.height / 2) + L.height <= base.height
    ) else _paste_clip(base, L, int(cx - L.width / 2), int(cy - L.height / 2))

def _paste_clip(base, L, x, y):
    tmp = Image.new("RGBA", base.size, (0, 0, 0, 0))
    tmp.paste(L, (x, y))
    base.alpha_composite(tmp)

def prep_photo(path, crop, focus):
    im = Image.open(path).convert("RGB")
    im = im.crop((0, crop[0], im.width, crop[1]))
    tw, th = im.width, im.height
    target = W / H
    if tw / th > target:                      # trop large : on coupe en largeur
        nw = int(th * target)
        x0 = int(clamp(focus[0] * tw - nw / 2, 0, tw - nw))
        im = im.crop((x0, 0, x0 + nw, th))
    else:                                      # trop haut : on coupe en hauteur
        nh = int(tw / target)
        y0 = int(clamp(focus[1] * th - nh / 2, 0, th - nh))
        im = im.crop((0, y0, tw, y0 + nh))
    return im.resize((int(W * 1.3), int(H * 1.3)), Image.LANCZOS)

def photo_frame(big, s, dx=0, dy=0):
    """s >= 1 : facteur de zoom par rapport au cadre plein écran."""
    cw, ch = big.width / (1.3 * s) * 1.0, big.height / (1.3 * s)
    cx = big.width / 2 + dx; cy = big.height / 2 + dy
    cx = clamp(cx, cw / 2, big.width - cw / 2); cy = clamp(cy, ch / 2, big.height - ch / 2)
    return big.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, H), Image.BILINEAR)


# ---------------------------------------------------------------- éléments
A = {}

def build_assets():
    A["photos"] = [prep_photo(os.path.join(HERE, "photos", p), f[3], f[4]) for p, f in zip(PHOTOS, FRIENDS)]
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = np.zeros((H, W, 4), np.uint8)
    ys = np.linspace(0, 1, H)
    alpha = np.clip((ys - 0.45) / 0.4, 0, 1) ** 1.4 * 235
    top = np.clip((0.12 - ys) / 0.12, 0, 1) * 150
    g[..., 3] = np.maximum(alpha, top)[:, None].astype(np.uint8)
    A["grad"] = Image.fromarray(g, "RGBA")
    A["bug"] = text_layer("LES DÉCHUS DU 31", BEBAS(56), GOLD, shadow=False, pad=6)
    rec = text_layer("EN DIRECT", BEBAS(48), RED, shadow=False, pad=6)
    A["rec"] = Image.new("RGBA", (rec.width + 44, rec.height), (0, 0, 0, 0))
    ImageDraw.Draw(A["rec"]).ellipse((6, rec.height / 2 - 14, 34, rec.height / 2 + 14), fill=RED)
    A["rec"].alpha_composite(rec, (44, 0))
    A["cards"] = []
    for i, (name, phrase, gag, _, _) in enumerate(FRIENDS):
        c = {}
        c["num"] = text_layer(f"CANDIDAT N°{i + 1:02d}", BEBAS(64), BLACK, shadow=False, pad=14)
        bg = Image.new("RGBA", c["num"].size, PINK + (255,)); bg.alpha_composite(c["num"]); c["num"] = bg
        c["name"] = text_layer(name.upper(), ANTON(200 if len(name) < 8 else 180), GOLD, stroke=6, stroke_fill=(40, 20, 0))
        c["phrase"] = tape(phrase, MARKER(62), WHITE, (20, 20, 20, 235), maxw=880)
        if isinstance(gag, tuple):
            c["meter"] = gag
            c["meter_label"] = text_layer("TAUX D'ALCOOL", BEBAS(58), WHITE, pad=8)
            c["meter_verdict"] = stamp(gag[2], BEBAS(66), RED if gag[1] >= 1 else GOLD, angle=-6)
        else:
            c["gag"] = stamp(gag, BEBAS(62), GOLD, angle=-5)
        A["cards"].append(c)
    # intro
    A["i1"] = [text_layer(w_, ANTON(150), WHITE, pad=20) for w_ in ["2026", "TOUCHE", "À SA FIN."]]
    A["i2"] = [text_layer(w_, ANTON(118), WHITE, pad=20) for w_ in ["ET ILS N'ONT", "TOUJOURS", "RIEN APPRIS."]]
    A["t_les"] = text_layer("LES", ANTON(150), WHITE, stroke=4)
    A["t_dechus"] = text_layer("DÉCHUS", ANTON(290), GOLD, stroke=8, stroke_fill=(60, 30, 0))
    A["t_du31"] = text_layer("DU 31", ANTON(220), PINK, stroke=8, stroke_fill=(50, 0, 20))
    A["t_sub"] = tape("la saison que personne n'a demandée", MARKER(56), BLACK, GOLD + (255,), maxw=900, angle=3)
    # grille + final
    tiles = []
    tw_, th_ = W // 2 - 16, (H - 240) // 5 - 16
    for p, fy in zip(A["photos"], [0.42, 0.30, 0.45, 0.45, 0.40, 0.45, 0.42, 0.40, 0.45, 0.36]):
        ch = int(p.width * th_ / tw_); y0 = int(p.height * fy - ch / 2)
        tiles.append(p.crop((0, y0, p.width, y0 + ch)).resize((tw_, th_), Image.LANCZOS))
    A["tiles"] = tiles
    A["g_cast"] = tape("LE CASTING EST COMPLET", ANTON(96), BLACK, GOLD + (255,), maxw=1000, angle=-3)
    A["g_helas"] = text_layer("(malheureusement)", MARKER(80), WHITE, stroke=3)
    A["f_rdv"] = text_layer("RENDEZ-VOUS LE", BEBAS(110), WHITE)
    A["f_date"] = text_layer("31 DÉCEMBRE", ANTON(200), GOLD, stroke=7, stroke_fill=(60, 30, 0))
    A["f_hour"] = text_layer("DÈS 19H", ANTON(220), WHITE, stroke=6)
    A["f_where"] = tape("CHEZ MOI", ANTON(150), WHITE, PINK + (255,), maxw=1000, angle=-3)
    A["f_infos"] = text_layer("infos à suivre...", MARKER(72), WHITE)
    A["f_stamp"] = stamp("EXCUSES REFUSÉES D'AVANCE", BEBAS(84), RED, angle=-9)
    A["f_tag"] = text_layer("BONNE ANNÉE QUAND MÊME", BEBAS(70), GOLD, pad=8)


# ---------------------------------------------------------------- particules
def confetti(base, t, seed, n=40, colors=(GOLD, PINK, WHITE)):
    d = ImageDraw.Draw(base)
    rnd = random.Random(seed)
    for _ in range(n):
        x0 = rnd.uniform(0, W); sp = rnd.uniform(120, 340); ph = rnd.uniform(0, 30)
        sz = rnd.uniform(8, 20); col = rnd.choice(colors); sw = rnd.uniform(1, 3)
        y = (ph * sp + t * sp) % (H + 100) - 50
        x = x0 + math.sin(t * sw + ph) * 50
        flip = abs(math.cos(t * 5 * sw + ph))
        d.rectangle((x, y, x + sz, y + sz * 0.5 * flip + 2), fill=col + (220,))

def sparkles(base, t, seed, n=30):
    d = ImageDraw.Draw(base)
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        ph, f = rnd.uniform(0, 6.28), rnd.uniform(2, 5)
        a = max(0, math.sin(t * f + ph)); r = 4 + 14 * a
        if a < 0.05: continue
        c = GOLD + (int(255 * a),)
        d.polygon([(x, y - r * 2), (x + r * 0.4, y), (x, y + r * 2), (x - r * 0.4, y)], fill=c)
        d.polygon([(x - r * 2, y), (x, y + r * 0.4), (x + r * 2, y), (x, y - r * 0.4)], fill=c)

FIREWORKS = [(38.0, 260, 420, GOLD), (38.6, 820, 360, PINK), (39.4, 540, 260, WHITE), (40.2, 200, 640, PINK),
             (40.9, 880, 700, GOLD), (41.6, 520, 380, GOLD), (42.3, 240, 300, WHITE), (42.8, 840, 420, PINK)]

def fireworks(base, t):
    d = ImageDraw.Draw(base)
    for k, (t0, x0, y0, col) in enumerate(FIREWORKS):
        u = t - t0
        if not 0 <= u < 1.6: continue
        rnd = random.Random(k)
        for j in range(70):
            ang = rnd.uniform(0, 6.283); v = rnd.uniform(250, 520)
            x = x0 + math.cos(ang) * v * u * (1 - u * 0.3)
            y = y0 + math.sin(ang) * v * u * (1 - u * 0.3) + 260 * u * u
            a = clamp(1 - u / 1.6); r = 3 + 4 * a
            d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))


# ---------------------------------------------------------------- scènes
def scene_intro(t):
    img = Image.new("RGBA", (W, H), (8, 6, 14, 255))
    if t < 1.5:
        for k, L in enumerate(A["i1"]):
            p = prog(t, k * 0.3, 0.2)
            paste(img, L, W / 2, 700 + k * 190, scale=1.6 - 0.6 * ease_out(p), alpha=p)
    elif t < 3.0:
        for k, L in enumerate(A["i2"]):
            p = prog(t, 1.5 + k * 0.3, 0.2)
            paste(img, L, W / 2, 720 + k * 170, scale=1.6 - 0.6 * ease_out(p), alpha=p)
    else:
        u = t - 3.0
        shake = 18 * max(0, 1 - u / 0.3)
        sx, sy = random.Random(int(t * 60)).uniform(-shake, shake), random.Random(int(t * 61)).uniform(-shake, shake)
        bg = Image.new("RGBA", (W, H), (20, 8, 30, 255))
        img = bg
        sparkles(img, t, 7, 40)
        confetti(img, u, 3, 50)
        paste(img, A["t_les"], W / 2 + sx, 600 + sy, scale=ease_back(prog(u, 0, 0.3)))
        paste(img, A["t_dechus"], W / 2 + sx, 830 + sy, scale=ease_back(prog(u, 0.08, 0.35)))
        paste(img, A["t_du31"], W / 2 + sx, 1080 + sy, scale=ease_back(prog(u, 0.25, 0.35)), rot=-4)
        paste(img, A["t_sub"], W / 2, 1320, scale=ease_back(prog(u, 0.8, 0.3)))
        fl = 1 - prog(u, 0, 0.18)
        if fl > 0:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * fl))))
    return img

def scene_card(i, u, t):
    c = A["cards"][i]
    punch = ease_out(prog(u, 0, 0.35))
    s = 1.22 - 0.17 * punch + 0.05 * (u / CARD)
    if i == 2:                                 # Vranken : photo déjà en gros plan
        s = 1.0 + (s - 1.0) * 0.25
    shake = 14 * max(0, 1 - u / 0.25)
    rnd = random.Random(int(t * 90))
    dx, dy = rnd.uniform(-shake, shake), rnd.uniform(-shake, shake)
    if u > CARD - 0.12:                        # whip vers la gauche
        dx += (u - (CARD - 0.12)) / 0.12 * 300
    img = photo_frame(A["photos"][i], s, dx, dy).convert("RGBA")
    img.alpha_composite(A["grad"])
    # habillage
    paste(img, A["bug"], 40 + A["bug"].width / 2, 70)
    if int(t * 2) % 2 == 0:
        paste(img, A["rec"], W - 40 - A["rec"].width / 2, 72)
    pn = ease_out(prog(u, 0.12, 0.25))
    paste(img, c["num"], -300 + pn * (300 + 50 + c["num"].width / 2), 1120)
    pn = ease_back(prog(u, 0.18, 0.35))
    paste(img, c["name"], -600 + pn * (600 + W / 2), 1270)
    paste(img, c["phrase"], W / 2, 1480, scale=ease_back(prog(u, 0.5, 0.3)))
    if "gag" in c:
        p = prog(u, 1.15, 0.18)
        paste(img, c["gag"], W / 2, 1720, scale=2.2 - 1.2 * ease_out(p), alpha=p)
    else:
        _, target, _ = c["meter"]
        p = prog(u, 0.8, 0.12)
        paste(img, c["meter_label"], 70 + c["meter_label"].width / 2, 1650, alpha=p)
        d = ImageDraw.Draw(img)
        x0, x1, y0, y1 = 70, W - 70, 1690, 1750
        if p > 0:
            d.rounded_rectangle((x0, y0, x1, y1), radius=12, outline=WHITE, width=5, fill=(0, 0, 0, 160))
            fill = ease_out(prog(u, 0.9, 0.8)) * target
            if target >= 1 and u > 1.7:        # ça déborde
                fill = 1.0
            col = (80, 220, 90) if target < 0.3 else (GOLD if target < 1 else RED)
            if target >= 1 and u > 1.7 and int(t * 8) % 2:
                col = WHITE
            if fill > 0.01:
                d.rounded_rectangle((x0 + 8, y0 + 8, x0 + 8 + (x1 - x0 - 16) * fill, y1 - 8), radius=8, fill=col)
            pct = "∞ %" if target >= 1 and u > 1.7 else f"{int(fill * 100)} %"
            fnt = BEBAS(58)
            d.text((x1 - fnt.getlength(pct), y0 - 62), pct, font=fnt, fill=WHITE)
        pv = prog(u, 1.75, 0.18)
        paste(img, c["meter_verdict"], W / 2, 1830, scale=2.2 - 1.2 * ease_out(pv), alpha=pv)
        if target >= 1 and u > 1.7:            # Tibzer : alarme rouge
            a = 70 if int(t * 8) % 2 else 0
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 0, 0, a)))
    fl = 1 - prog(u, 0, 0.14)
    if fl > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * fl))))
    return img

def scene_grid(t):
    u = t - CARDS_END
    img = Image.new("RGBA", (W, H), (12, 6, 20, 255))
    tw, th = A["tiles"][0].size
    for k, tile in enumerate(A["tiles"]):
        p = prog(u, k * 0.1, 0.2)
        if p <= 0: continue
        col, row = k % 2, k // 2
        cx = 8 + col * (W // 2) + tw / 2 + 8
        cy = 120 + row * ((H - 240) // 5) + th / 2 + 8
        paste(img, tile.convert("RGBA"), cx, cy, scale=1.6 - 0.6 * ease_out(p), alpha=p)
    if u > 1.1:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(120 * prog(u, 1.1, 0.2)))))
    paste(img, A["g_cast"], W / 2, 880, scale=ease_back(prog(u, 1.15, 0.3)))
    paste(img, A["g_helas"], W / 2, 1080, scale=ease_back(prog(u, 1.9, 0.3)), rot=4)
    fl = 1 - prog(u, 0, 0.14)
    if fl > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * fl))))
    return img

def scene_final(t):
    u = t - GRID_END
    img = Image.new("RGBA", (W, H), (10, 6, 22, 255))
    sparkles(img, t, 11, 45)
    fireworks(img, t)
    confetti(img, u, 5, 35)
    paste(img, A["f_rdv"], W / 2, 480, alpha=prog(u, 0, 0.2))
    paste(img, A["f_date"], W / 2, 680, scale=ease_back(prog(u, 0.2, 0.35)))
    paste(img, A["f_hour"], W / 2, 920, scale=ease_back(prog(u, 0.9, 0.35)))
    paste(img, A["f_where"], W / 2, 1190, scale=ease_back(prog(u, 1.5, 0.35)))
    paste(img, A["f_infos"], W / 2, 1400, alpha=prog(u, 2.2, 0.4))
    p = prog(u, 3.0, 0.18)
    paste(img, A["f_stamp"], W / 2, 1590, scale=2.4 - 1.4 * ease_out(p), alpha=p)
    paste(img, A["f_tag"], W / 2, 1800, alpha=prog(u, 4.0, 0.4))
    fl = 1 - prog(u, 0, 0.14)
    if fl > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * fl))))
    fade = prog(t, DURATION - 0.6, 0.6)
    if fade > 0:
        img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fade))))
    return img

def render(frame):
    t = frame / FPS
    if t < INTRO_END:
        img = scene_intro(t)
    elif t < CARDS_END:
        i = int((t - INTRO_END) // CARD)
        img = scene_card(i, t - INTRO_END - i * CARD, t)
    elif t < GRID_END:
        img = scene_grid(t)
    else:
        img = scene_final(t)
    return img.convert("RGB").tobytes()


# ---------------------------------------------------------------- musique
SR = 44100

def synth_audio(path):
    n = int(SR * DURATION)
    out = np.zeros(n)
    rng = np.random.default_rng(1)
    tt = np.arange(n) / SR

    def add(sig, t0, gain=1.0):
        i0 = int(t0 * SR)
        if i0 >= n: return
        m = min(len(sig), n - i0)
        out[i0:i0 + m] += sig[:m] * gain

    def env(length, decay):
        x = np.arange(int(length * SR)) / SR
        return np.exp(-x / decay)

    def lowpass(x, a):
        y = np.empty_like(x); acc = 0.0
        for k in range(len(x)):
            acc += a * (x[k] - acc); y[k] = acc
        return y

    # sons de base
    kl = 0.35; x = np.arange(int(kl * SR)) / SR
    kick = np.sin(2 * np.pi * (45 * x + (110 / 25) * (1 - np.exp(-x * 25)))) * np.exp(-x / 0.12)
    clap = rng.normal(0, 1, int(0.2 * SR)); clap = np.diff(clap, prepend=0) * env(0.2, 0.05) * 0.5
    hat = np.diff(rng.normal(0, 1, int(0.06 * SR)), prepend=0) * env(0.06, 0.015) * 0.25
    noise_long = rng.normal(0, 1, int(1.2 * SR))
    boom_x = np.arange(int(1.2 * SR)) / SR
    boom = np.sin(2 * np.pi * (38 * boom_x + 3 * (1 - np.exp(-boom_x * 8)))) * np.exp(-boom_x / 0.35)
    imp = boom + np.diff(rng.normal(0, 1, len(boom_x)), prepend=0) * np.exp(-boom_x / 0.06) * 0.4

    def whoosh(length=0.45):
        m = int(length * SR); w_ = noise_long[:m].copy()
        e = np.linspace(0, 1, m) ** 2.5
        w_ = lowpass(w_, 0.05) * 3 + np.diff(w_, prepend=0) * 0.15 * e
        return w_ * e * 0.6

    def saw(f, length):
        x = np.arange(int(length * SR)) / SR
        s = 0
        for det in (-0.12, 0, 0.12):
            ph = (x * f * (2 ** (det / 12))) % 1
            s = s + (2 * ph - 1)
        return s / 3

    NOTE = lambda m: 440 * 2 ** ((m - 69) / 12)
    # A mineur - F - C - G (une mesure de 2 s chacune)
    prog_ = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]

    beat_t = np.arange(0, DURATION, BEAT)
    drums_on = lambda bt: (3.0 <= bt < 28.5) or (29.0 <= bt < 42.5)
    for k, bt in enumerate(beat_t):
        if drums_on(bt):
            add(kick, bt, 0.9)
            if k % 2 == 1: add(clap, bt, 0.55)
            add(hat, bt + BEAT / 2, 0.6)
            if k % 4 == 3: add(hat, bt + BEAT * 0.75, 0.4)
    # basse et accords
    for bar in range(int(DURATION / (4 * BEAT)) + 1):
        t0 = bar * 4 * BEAT
        root, chord = prog_[bar % 4]
        for q in range(8):
            ts = t0 + q * BEAT / 2
            if q % 2 == 1 and (3.0 <= ts < 28.5 or 29.0 <= ts < 42.5):
                b = saw(NOTE(root - 12), BEAT / 2 * 0.9) * env(BEAT / 2 * 0.9, 0.12)
                add(lowpass(b, 0.08), ts, 0.55)
        for q in (1.5, 2.5, 3.5):              # stabs
            ts = t0 + q * BEAT
            if 3.0 <= ts < 28.5 or 29.0 <= ts < 42.5:
                st = sum(saw(NOTE(m), 0.22) for m in chord) * env(0.22, 0.08)
                add(lowpass(st, 0.25), ts, 0.16)
    # intro : nappe filtrée + roulement + montée
    pad = np.zeros(int(3.0 * SR))
    for m in (57, 60, 64, 69):
        pad += saw(NOTE(m), 3.0)
    pad = lowpass(pad, 0.03) * np.linspace(0.2, 1, len(pad)) * 0.35
    add(pad, 0.0)
    riser = lowpass(rng.normal(0, 1, int(1.5 * SR)), 0.3) * np.linspace(0, 1, int(1.5 * SR)) ** 2 * 0.25
    add(riser, 1.5)
    for k in range(16):                         # roulement de caisse claire qui accélère
        add(clap, 2.0 + 1.0 * (1 - (1 - k / 16) ** 1.5) * 0.98, 0.25 + 0.03 * k)
    for t0 in (0.0, 0.3, 0.6, 1.5, 1.8, 2.1):  # impacts sur les mots
        add(kick, t0, 0.5)
    add(imp, 3.0, 1.0)
    # candidats : woosh + impact + tampon
    for i in range(10):
        t0 = INTRO_END + i * CARD
        add(whoosh(), t0 - 0.45, 0.8)
        add(imp, t0, 0.9 if i != 8 else 1.3)
        if FRIENDS[i][2] is not None and not isinstance(FRIENDS[i][2], tuple):
            add(kick[:int(0.12 * SR)], t0 + 1.2, 0.5); add(clap, t0 + 1.2, 0.4)
        else:
            add(kick[:int(0.12 * SR)], t0 + 1.8, 0.5); add(clap, t0 + 1.8, 0.4)
    # alarme Tibzer
    t0 = INTRO_END + 8 * CARD + 1.75
    x = np.arange(int(1.2 * SR)) / SR
    alarm = np.sign(np.sin(2 * np.pi * np.where((x * 4) % 1 < 0.5, 880, 660) * x)) * 0.07
    add(alarm, t0)
    # grille + final
    add(whoosh(), CARDS_END - 0.45, 0.8); add(imp, CARDS_END, 1.0)
    for k in range(10):
        add(kick[:int(0.08 * SR)], CARDS_END + k * 0.1, 0.35)
    add(whoosh(), GRID_END - 0.45, 0.8); add(imp, GRID_END, 1.2)
    for t0, *_ in FIREWORKS:
        add(np.diff(rng.normal(0, 1, int(0.5 * SR)), prepend=0) * env(0.5, 0.12) * 0.25, t0)
    add(imp, GRID_END + 3.0, 0.8)
    add(imp, 42.5, 1.1)
    tail = sum(saw(NOTE(m), 1.5) for m in (57, 64, 69, 72)) * env(1.5, 0.5)
    add(lowpass(tail, 0.1), 42.5, 0.25)

    # sidechain léger + normalisation
    duck = np.ones(n)
    for bt in beat_t:
        if drums_on(bt):
            i0 = int(bt * SR); m = min(int(0.2 * SR), n - i0)
            duck[i0:i0 + m] = np.minimum(duck[i0:i0 + m], 1 - 0.35 * np.exp(-np.arange(m) / SR / 0.06))
    out *= duck
    out = np.tanh(out * 1.2)
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.89
    st = np.stack([out, np.roll(out, 90) * 0.97], 1)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- main
def main():
    outdir = os.path.join(HERE, "out"); os.makedirs(outdir, exist_ok=True)
    wav = os.path.join(outdir, "musique.wav")
    mp4 = os.path.join(outdir, "invitation_31.mp4")
    print("Musique…"); synth_audio(wav)
    nframes = int(DURATION * FPS)
    only = [int(a) for a in sys.argv[1:]]
    if only:                                    # aperçu de quelques images : python3 generate.py 120 300
        build_assets()
        for f in only:
            Image.frombytes("RGB", (W, H), render(f)).save(os.path.join(outdir, f"frame_{f:04d}.png"))
        return
    print("Images…")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                           "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", mp4],
                          stdin=subprocess.PIPE)
    with Pool(os.cpu_count(), initializer=build_assets) as pool:
        for k, buf in enumerate(pool.imap(render, range(nframes), chunksize=8)):
            ff.stdin.write(buf)
            if k % 150 == 0: print(f"  {k}/{nframes}")
    ff.stdin.close(); ff.wait()
    print("OK ->", mp4)

if __name__ == "__main__":
    main()
