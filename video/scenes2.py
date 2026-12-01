# -*- coding: utf-8 -*-
"""Plans animés de la version 2 (anglais, 4 personnages). f(r, t, d, m)."""
import math
from gfx import *
from characters import character, name_tag, bubble, CHARS
from scenes import sheet_layer

SCENES = {}
NOCHAR = set()   # plans où le personnage qui parle est déjà dessiné dans la scène


def scene(name, bg="dark", nochar=False):
    def deco(f):
        SCENES[name] = (f, bg)
        if nochar:
            NOCHAR.add(name)
        return f
    return deco


def M(m, i):
    return m[i][0] if i < len(m) else m[-1][0] + m[-1][1]


def frac(m, i, f):
    i = min(i, len(m) - 1)
    return m[i][0] + m[i][1] * f * 0.7   # textes affichés plus tôt -> plus de temps pour les lire


def kb(r, t, d, z0=1.0, z1=1.06, cx=960, cy=540):
    r.cam["z"] = lerp(z0, z1, t / max(d, .1)) + 0.07 * (1 - eout(prog(t, 0, .35)))
    r.cam["cx"], r.cam["cy"] = cx, cy


def talk(r, who):
    return r.ctx["talk"].get(who, 0.0)


def T(r):
    return r.ctx["T"]


def pres(r, x, y, sc=1.0, a=1.0, angry=False, t=0.0):
    """Le président : silhouette costume sombre, drapeau sur le revers."""
    person(r, x, y, sc, (60, 66, 88), a)
    r.rect(x - 8 * sc, y + 10 * sc, x + 8 * sc, y + 80 * sc, RED, a)
    if angry:
        for k in range(3):
            ph = (t * 1.5 + k / 3) % 1
            r.circle(x + (k - 1) * 40 * sc, y - 130 * sc - ph * 90 * sc, (10 + 16 * ph) * sc, (200, 200, 200),
                     a * (1 - ph) * .7)


# ====================================================================== INTRODUCTION
@scene("v_title")
def v_title(r, t, d, m):
    kb(r, t, d, 1.0, 1.08)
    dust(r, t, 60)
    s = "MARCH 1971"
    n = int(prog(t, 0.0, 0.8) * len(s) + 0.999)
    r.text(960, 480, s[:n], ("black", 240), WHITE)
    w = r.tw(s, ("black", 240))
    p = eout(prog(t, 0.9, 1.6))
    r.rect(960 - w / 2, 615, 960 - w / 2 + w * p, 627, RED)
    r.text(960, 700, "THE PENTAGON PAPERS", ("semi", 44), GREY, eout(prog(t, 1.2, 1.8)))


@scene("v_nathan_intro", "desk", nochar=True)
def v_nathan_intro(r, t, d, m):
    kb(r, t, d, 1.0, 1.05, 900, 520)
    # mur du bureau + une encadrée
    r.rect(0, 0, 1920, 700, (46, 34, 26), .6)
    r.rect(1080, 120, 1660, 600, (90, 62, 40), 1, r=10)
    newspaper(r, 1110, 150, 520, 420, "The New York Times", "", 1)
    r.rect(0, 760, 1920, 1080, (40, 27, 18), 1)
    r.rect(0, 752, 1920, 768, (90, 62, 40), 1)
    p = eout(prog(t, 0, .6))
    character(r, "nathan", 620, 830 + (1 - p) * 300, 1.1, T(r), talk(r, "nathan"))
    name_tag(r, "nathan", 140, 860, eout(prog(t, .5, 1.0)))
    chip(r, 1370, 680, "YOU = THE EDITOR", AMBER, eout(prog(t, frac(m, 0, .3), frac(m, 0, .5))), 38)


@scene("v_pages")
def v_pages(r, t, d, m):
    kb(r, t, d, 1.02, 1.1, 900, 520)
    dust(r, t)
    pr = eout(prog(t, .2, d * .7))
    n = int(lerp(0, 7000, pr))
    nsheets = 1 + int(pr * 22)
    for k in range(nsheets):
        yy = 800 - k * 16
        off = (k * 37) % 13 - 6
        r.rect(260 + off, yy - 16, 700 + off, yy, PAPER, 1, outline=PAPERD, w=2)
    top = 800 - nsheets * 16
    r.poly([(260, top), (700, top), (660, top - 260), (300, top - 260)], PAPER, 1, outline=PAPERD, w=2)
    r.text(480, top - 150, "TOP SECRET", ("mono", 34), RED)
    r.text(1150, 380, f"{n:,}", ("black", 220), WHITE)
    r.text(1150, 530, "SECRET PAGES", ("black", 80), AMBER)
    q = eout(prog(t, frac(m, 0, .55), frac(m, 0, .7)))
    chip(r, 1150, 660, "THE VIETNAM WAR", RED, q, 42, WHITE)


@scene("v_truth")
def v_truth(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    r.rect(330, 120, 1590, 800, PAPER, 1, r=6)
    r.text(960, 190, "UNITED STATES – VIETNAM RELATIONS, 1945–1967", ("mono", 32), DARK)
    lines = ["THE GOVERNMENT", "HAS NOT ALWAYS", "TOLD THE TRUTH", "ABOUT THE WAR."]
    for i, s in enumerate(lines):
        y = 320 + i * 112
        col = RED if i == 2 else DARK
        r.text(960, y, s, ("black", 82), col)
        p = eout(prog(t, .4 + i * (d * .15), .9 + i * (d * .15)))
        if p < 1:
            r.rect(960 - 560 + 1120 * p, y - 48, 960 + 560, y + 48, (12, 12, 12), 1)
    stamp(r, "CLASSIFIED", 1380, 760, t, -1, RED, 50, -12)


@scene("v_decision", "desk", nochar=True)
def v_decision(r, t, d, m):
    kb(r, t, d, 1.0, 1.06, 900, 560)
    r.rect(0, 760, 1920, 1080, (40, 27, 18), 1)
    character(r, "nathan", 640, 900, 1.15, T(r), talk(r, "nathan"), "think", arms="think")
    # bulle de pensée
    for i in range(3):
        p = eback(prog(t, .3 + i * .12, .6 + i * .12))
        r.circle(900 + i * 70, 380 - i * 55, (14 + i * 10) * p, WHITE)
    p = eback(prog(t, frac(m, 0, .45), frac(m, 0, .6)))
    r.rect(1120 - 360 * p, 120, 1120 + 360 * p + 120, 330, WHITE, 1, r=60)
    r.text(1180, 225, "PUBLISH?", ("black", 100 * max(p, .01)), INK)
    chip(r, 1280, 520, "A BIG DECISION", AMBER, eout(prog(t, .2, .6)), 44)


@scene("v_dilemma")
def v_dilemma(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    hl = 1 if t < M(m, 1) else 2
    for side, (x, title, col, sub) in enumerate(((500, "PUBLISH", TEAL, "The public has the right to know"),
                                                 (1380, "THE RISK", RED, "Lawsuit · money · stopped"))):
        q = eback(prog(t, (0 if side == 0 else M(m, 1)), (0 if side == 0 else M(m, 1)) + .5))
        if q <= .01:
            continue
        act = (hl == side + 1)
        dim = 1 if act else .4
        w, h = 760 * q, 560 * q
        r.rect(x - w / 2, 480 - h / 2, x + w / 2, 480 + h / 2, col, .16 * dim, outline=col, w=5, oa=dim, r=30)
        r.text(x, 330, "ON ONE HAND" if side == 0 else "ON THE OTHER HAND", ("bold", 30), GREY, dim * q)
        r.text(x, 410, title, ("black", 100 * max(q, .01)), WHITE, dim)
        r.text(x, 650, sub, ("semi", 36 * max(q, .01)), col, dim)
        if side == 0:
            # œil / vérité : loupe
            r.circle(x - 20, 530, 50 * q, None, dim, outline=WHITE, w=12)
            r.line([(x + 15, 565), (x + 70, 620)], WHITE, 16, dim * q)
        else:
            ta = M(m, 1)
            gavel(r, x - 160, 600, lerp(-2.0, -.6, eout(prog(t, ta + .4, ta + .8))), .5, AMBER, dim)
            coins(r, x + 40, 590, 3, dim, .6)
            # panneau stop
            p2 = eback(prog(t, frac(m, 1, .7), frac(m, 1, .8)))
            r.poly([(x + 230 + 50 * p2 * math.cos(math.pi / 8 + k * math.pi / 4),
                     540 + 50 * p2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], RED, dim)
            r.text(x + 230, 540, "STOP", ("black", 26 * max(p2, .01)), WHITE, dim)


@scene("v_what", nochar=True)
def v_what(r, t, d, m):
    kb(r, t, d, 1.0, 1.08)
    character(r, "nathan", 420, 1000, 1.0, T(r), talk(r, "nathan"), "worried", look=.6)
    title_lines(r, t, 0, ["SO…", "WHAT DO YOU DO?"], 1150, 400, ("black", 120), WHITE, cols=[GREY, WHITE])


@scene("v_lets_publish_nyt", "amber", nochar=True)
def v_lets_publish_nyt(r, t, d, m):
    r.cam["z"] = 1.0 + .08 * (1 - eout(prog(t, 0, .4)))
    character(r, "nathan", 430, 1000, 1.05, T(r), talk(r, "nathan"), "happy", arms="up")
    bubble(r, 560, 260, "LET'S PUBLISH!", eback(prog(t, .1, .4)), 64)
    p = eout(prog(t, .2, .7))
    newspaper(r, 960, 240 + (1 - p) * 700, 760, 640, "The New York Times", "VIETNAM ARCHIVE", p,
              sub="June 13, 1971")
    stamp(r, "PUBLISHED", 1340, 800, t, .9, TEAL, 70, -10)


# ---------------------------------------------------------------- Matteo raconte
@scene("v_furious", "red", nochar=True)
def v_furious(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    k = max(0, 1 - t / .5)
    r.cam["sx"] += math.sin(t * 80) * 12 * k
    character(r, "matteo", 360, 1000, .95, T(r), talk(r, "matteo"), "surprised")
    name_tag(r, "matteo", 120, 120, eout(prog(t, .3, .7)))
    pres(r, 1300, 560, 2.0, 1, angry=True, t=t)
    p = eback(prog(t, .1, .5))
    r.text(1300, 870, "FURIOUS!", ("black", 130 * max(p, .01)), WHITE)


@scene("v_nixon")
def v_nixon(r, t, d, m):
    kb(r, t, d, 1.0, 1.06, 900, 520)
    # pupitre présidentiel
    pres(r, 640, 480, 1.9, 1, angry=True, t=t)
    r.poly([(440, 620), (840, 620), (800, 900), (480, 900)], (70, 50, 40), 1)
    r.circle(640, 740, 70, (200, 170, 90), 1)
    r.circle(640, 740, 54, (70, 50, 40), 1)
    r.text(640, 740, "★", ("bold", 50), (200, 170, 90))
    r.rect(400, 920, 880, 1000, INK, .9, r=10)
    r.text(640, 960, "PRESIDENT RICHARD NIXON", ("black", 34), WHITE)
    p = eback(prog(t, frac(m, 0, .35), frac(m, 0, .5)))
    if p > .01:
        bubble(r, 1300, 300, "STOP THE NEWSPAPERS!", p, 60, tail=(-1, 1))


@scene("v_court_nyt")
def v_court_nyt(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    court(r, 520, 520, .85, eout(prog(t, 0, .5)))
    r.text(520, 760, "COURT", ("black", 54), WHITE, eout(prog(t, .2, .6)))
    r.arrow(860, 460, 1060, 460, RED, 10, 1, p=eout(prog(t, .4, .9)))
    newspaper(r, 1100, 180, 640, 540, "The New York Times", "", 1, grey=t > frac(m, 0, .6))
    tb = frac(m, 0, .6)
    gavel(r, 1820, 760, lerp(-2.2, -2.85, eout(prog(t, tb - .2, tb))), .9, AMBER)
    stamp(r, "STOPPED", 1420, 450, t, tb, RED, 100, -12)


@scene("v_but_then")
def v_but_then(r, t, d, m):
    r.cam["z"] = 1.0 + .03 * t
    g = 1 if (int(t * 12) % 5 == 0) else 0
    r.cam["rgb"] = 12 if g or t < .3 else 3
    r.cam["sx"] += (math.sin(t * 50) * 14) if g else 0
    title_lines(r, t, 0, ["BUT THEN…"], 960, 420, ("black", 190), WHITE)
    r.text(960, 610, "something interesting happens", ("semi", 54), AMBER, eout(prog(t, .5, 1.0)))


@scene("v_post")
def v_post(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    newspaper(r, 140, 200, 600, 500, "The New York Times", "", 1, grey=True)
    stamp(r, "STOPPED", 440, 460, t, -1, RED, 66, -14)
    p = eout(prog(t, .2, .8))
    newspaper(r, 1120, 200 + (1 - p) * 600, 640, 520, "The Washington Post", "", p)
    a = eout(prog(t, frac(m, 0, .5), frac(m, 0, .7)))
    doc_sheet(r, 850, 340, 170, 220, a=a, title="TOP SECRET")
    r.arrow(1030, 450, 1110, 450, AMBER, 8, a, p=a)
    r.text(935, 610, "SAME DOCS", ("black", 36), AMBER, a)
    stamp(r, "PUBLISHES TOO", 1440, 800, t, frac(m, 0, .75), TEAL, 56, -6)


@scene("v_post_knows")
def v_post_knows(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    newspaper(r, 160, 220, 560, 470, "The Washington Post", "", 1)
    # œil qui regarde
    p = eout(prog(t, .2, .6))
    r.ellipse(820, 380, 1040, 500, WHITE, p)
    r.circle(930 + 20 * math.sin(t * 2), 440, 40, INK, p)
    r.arrow(1060, 440, 1180, 440, AMBER, 8, p, p=p)
    newspaper(r, 1200, 220, 560, 470, "The New York Times", "", p, grey=True)
    court(r, 1480, 870, .35, p, RED)
    q = eout(prog(t, frac(m, 0, .5), frac(m, 0, .7)))
    r.text(960, 800, "IT KNOWS EXACTLY WHAT HAPPENED", ("black", 52), WHITE, q)


@scene("v_risk")
def v_risk(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    calendar(r, 480, 480, 18, "June", 1971, t, 0)
    p = eout(prog(t, .2, .8))
    newspaper(r, 880, 140 + (1 - p) * 700, 760, 640, "The Washington Post", "VIETNAM ARCHIVE", p,
              sub="June 18, 1971")
    stamp(r, "TAKES THE RISK", 1260, 720, t, d * .4, AMBER, 62, -8)


@scene("v_noah_intro", "desk", nochar=True)
def v_noah_intro(r, t, d, m):
    kb(r, t, d, 1.0, 1.05, 960, 540)
    r.rect(0, 0, 1920, 700, (46, 34, 26), .6)
    r.rect(1080, 120, 1660, 600, (90, 62, 40), 1, r=10)
    newspaper(r, 1110, 150, 520, 420, "The Washington Post", "", 1)
    r.rect(0, 760, 1920, 1080, (40, 27, 18), 1)
    second = len(m) > 1 and t >= M(m, 1)
    p = eout(prog(t, 0, .6))
    character(r, "noah", 620, 830 + (1 - p) * 300, 1.1, T(r), talk(r, "noah"),
              "happy" if second and t > frac(m, 1, .5) else "neutral",
              arms="up" if second and t > frac(m, 1, .5) else "down")
    name_tag(r, "noah", 140, 860, eout(prog(t, .5, 1.0)))
    if not second:
        bubble(r, 1370, 690, "WHY STAY SILENT?", eback(prog(t, .2, .5)), 52)
    else:
        a = eback(prog(t, M(m, 1), M(m, 1) + .4))
        bubble(r, 1370, 690, "THE PUBLIC DESERVES THE TRUTH", a, 42) if t < frac(m, 1, .5) else \
            bubble(r, 1370, 690, "LET'S PUBLISH!", eback(prog(t, frac(m, 1, .5), frac(m, 1, .5) + .3)), 64)


# ====================================================================== CORPS — Célia
@scene("v_wait", nochar=True)
def v_wait(r, t, d, m):
    r.cam["z"] = 1.0 + .1 * (1 - eout(prog(t, 0, .3)))
    # effet arrêt sur image : bandes
    for k in range(12):
        r.rect(0, k * 90, 1920, k * 90 + 2, WHITE, .05)
    character(r, "celia", 700, 1060, 1.25, T(r), talk(r, "celia"), "surprised", arms="point")
    name_tag(r, "celia", 120, 120, eout(prog(t, .3, .7)))
    p = eback(prog(t, .05, .35))
    r.text(1400, 450, "WAIT!", ("black", 220 * max(p, .01)), AMBER)


def qcard(r, t, d, n, l1, l2, l3, col):
    kb(r, t, d, 1.0, 1.05)
    p = eback(prog(t, 0, .45))
    r.circle(320, 470, 150 * p, col, 1)
    r.text(320, 470, f"?{n}", ("black", 140 * max(p, .01)), INK)
    title_lines(r, t, .2, [l1, l2, l3], 540, 350, ("black", 80), WHITE, gap=1.2, anchor="lm",
                cols=[WHITE, col, WHITE])


@scene("v_q1")
def v_q1(r, t, d, m):
    qcard(r, t, d, 1, "Why would newspapers", "publish", "if they could face a lawsuit?", AMBER)


@scene("v_q2")
def v_q2(r, t, d, m):
    qcard(r, t, d, 2, "Why would the President", "sue them", "if he could lose in court?", RED)


@scene("v_both_sides")
def v_both_sides(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    for i, (x, nm, col) in enumerate(((520, "NEWSPAPERS", BLUE), (1400, "THE PRESIDENT", RED))):
        p = eback(prog(t, i * .25, .5 + i * .25))
        if i == 0:
            newspaper(r, x - 150, 180, 300, 250, "Newspapers", "", p, lines=True)
        else:
            pres(r, x, 330, 1.1, p)
        r.text(x, 490, nm, ("black", 52), col, p)
        g = eback(prog(t, frac(m, 0, .45) + i * .1, frac(m, 0, .6) + i * .1))
        l = eback(prog(t, frac(m, 0, .7) + i * .1, frac(m, 0, .85) + i * .1))
        r.rect(x - 260, 560, x + 260, 650, TEAL, .2 * g, outline=TEAL, w=4, oa=g, r=20)
        r.text(x, 605, "+  SOMETHING TO GAIN", ("black", 36 * max(g, .01)), TEAL)
        r.rect(x - 260, 680, x + 260, 770, RED, .2 * l, outline=RED, w=4, oa=l, r=20)
        r.text(x, 725, "−  SOMETHING TO LOSE", ("black", 36 * max(l, .01)), RED)


@scene("v_seq_game")
def v_seq_game(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    title_lines(r, t, .1, ["A SEQUENTIAL", "GAME"], 960, 330, ("black", 140), WHITE, gap=1.0, cols=[WHITE, AMBER])
    for i in range(4):
        p = eback(prog(t, .8 + i * .2, 1.1 + i * .2))
        x = 600 + i * 240
        r.circle(x, 720, 55 * p, [BLUE, RED, TEAL, RED][i])
        r.text(x, 720, str(i + 1), ("black", 50 * max(p, .01)), WHITE)
        if i < 3:
            r.arrow(x + 65, 720, x + 175, 720, GREY, 6, p, head=18, p=p)


@scene("v_chess")
def v_chess(r, t, d, m):
    kb(r, t, d, 1.0, 1.04, 760, 520)
    N, cs, x0, y0 = 6, 100, 260, 200
    for i in range(N):
        for j in range(N):
            r.rect(x0 + i * cs, y0 + j * cs, x0 + (i + 1) * cs, y0 + (j + 1) * cs,
                   (232, 222, 200) if (i + j) % 2 == 0 else (120, 90, 60), 1)
    # coups alternés : pièce bleue puis rouge
    moves = [("b", (1, 4), (1, 2)), ("r", (4, 1), (4, 3)), ("b", (2, 5), (3, 3)), ("r", (3, 0), (2, 2)),
             ("b", (0, 5), (0, 3)), ("r", (5, 1), (5, 2))]
    step = d / (len(moves) + 1)
    pieces = {"b1": [1, 4], "r1": [4, 1], "b2": [2, 5], "r2": [3, 0], "b3": [0, 5], "r3": [5, 1]}
    order = ["b1", "r1", "b2", "r2", "b3", "r3"]
    turn = 0
    for k, (c, a, b) in enumerate(moves):
        p = einout(prog(t, (k + .5) * step, (k + .5) * step + .6))
        key = order[k]
        pieces[key] = [lerp(a[0], b[0], p), lerp(a[1], b[1], p)]
        if t >= (k + .5) * step:
            turn = k
    for key, (i, j) in pieces.items():
        cx, cy = x0 + (i + .5) * cs, y0 + (j + .5) * cs
        col = BLUE if key[0] == "b" else RED
        r.circle(cx, cy - 18, 20, col)
        r.poly([(cx - 16, cy - 2), (cx + 16, cy - 2), (cx + 30, cy + 32), (cx - 30, cy + 32)], col)
    who = "NEWSPAPER" if turn % 2 == 0 else "PRESIDENT"
    col = BLUE if turn % 2 == 0 else RED
    r.text(1300, 330, "ONE AFTER ANOTHER", ("black", 64), WHITE, eout(prog(t, 0, .5)))
    r.text(1300, 460, "TURN:", ("bold", 40), GREY, 1)
    r.rect(1100, 500, 1500, 600, col, .9, r=50)
    r.text(1300, 550, who, ("black", 48), WHITE)
    r.text(1300, 700, "…knowing what the other", ("semi", 40), AMBER, eout(prog(t, frac(m, 0, .7), frac(m, 0, .85))))
    r.text(1300, 750, "has already played", ("semi", 40), AMBER, eout(prog(t, frac(m, 0, .7), frac(m, 0, .85))))


@scene("v_question")
def v_question(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    if t < M(m, 1):
        p = eback(prog(t, 0, .4))
        r.text(960, 470, "OUR QUESTION", ("black", 150 * max(p, .01)), WHITE)
        return
    t1 = t - M(m, 1)
    title_lines(r, t, M(m, 1), ["HOW CERTAIN MUST THEY BE", "OF WINNING IN COURT…"], 960, 140, ("black", 64),
                WHITE, gap=1.2, cols=[WHITE, AMBER])
    # jauge
    cx, cy, rad = 960, 610, 210
    a = eout(prog(t1, .3, .8))
    r.d.arc([(cx - rad) * S, (cy - rad) * S, (cx + rad) * S, (cy + rad) * S], 180, 360, fill=R.C(DGREY, a),
            width=int(40 * S))
    v = .5 + .45 * math.sin(t1 * 2.2)
    r.d.arc([(cx - rad) * S, (cy - rad) * S, (cx + rad) * S, (cy + rad) * S], 180, 180 + 180 * v,
            fill=R.C(AMBER, a), width=int(40 * S))
    ang = math.pi + math.pi * v
    r.line([(cx, cy), (cx + (rad - 50) * math.cos(ang), cy + (rad - 50) * math.sin(ang))], WHITE, 10, a)
    r.circle(cx, cy, 22, WHITE, a)
    r.text(cx, cy + 70, "? %", ("black", 60), WHITE, a)
    q = eout(prog(t, frac(m, 1, .6), frac(m, 1, .75)))
    r.rect(360, 780, 1560, 890, WHITE, .08 * q, r=24)
    r.text(960, 835, "…so that: NEWSPAPERS PUBLISH  +  NIXON SUES", ("black", 44), TEAL, q)


@scene("v_see_how", "teal", nochar=True)
def v_see_how(r, t, d, m):
    r.cam["z"] = 1.0 + .05 * (1 - eout(prog(t, 0, .4)))
    character(r, "celia", 520, 1040, 1.1, T(r), talk(r, "celia"), "happy", arms="point")
    title_lines(r, t, .1, ["LET'S SEE", "HOW IT WORKS!"], 1300, 400, ("black", 110), WHITE, cols=[WHITE, AMBER])


# ---------------------------------------------------------------- arbre du jeu
NODES = {"T": (230, 560, "TIMES", BLUE), "N1": (650, 420, "NIXON", RED),
         "P": (1070, 300, "POST", TEAL), "N2": (1490, 200, "NIXON", RED)}
EDGES = [("T", "N1", "publish", 1, True), ("T", (650, 720), "stay silent", 1, False),
         ("N1", "P", "sue", 2, True), ("N1", (1070, 540), "don't sue", 2, False),
         ("P", "N2", "publish", 3, True), ("P", (1490, 420), "stay silent", 3, False),
         ("N2", (1820, 120), "sue", 4, True), ("N2", (1820, 300), "don't sue", 4, False)]
ORDER = ["T", "N1", "P", "N2"]


def pos(k):
    return k if isinstance(k, tuple) else NODES[k][:2]


def tree(r, t, reveal, back=0.0, eq=0.0, think=0.0):
    for a, b, lab, lv, main in EDGES:
        q = eout(clamp(reveal - lv + 1))
        if q <= 0:
            continue
        (x0, y0), (x1, y1) = pos(a), pos(b)
        col = WHITE if main else GREY
        w = 6
        if eq > 0 and main:
            col = mixc(col, TEAL if "publish" in lab else RED, eq); w = 6 + 8 * eq
        r.line([(x0, y0), (lerp(x0, x1, q), lerp(y0, y1, q))], col, w, .9)
        if q > .6:
            r.text((x0 + x1) / 2, (y0 + y1) / 2 - 28, lab, ("semi", 30), col, eout((q - .6) / .4))
        if isinstance(b, tuple) and q >= 1:
            r.circle(x1, y1, 12, col, 1)
    for i, k in enumerate(ORDER):
        q = eback(clamp(reveal - i))
        if q <= 0:
            continue
        x, y, nm, col = NODES[k]
        r.circle(x, y, 70 * q, col)
        r.text(x, y, nm, ("black", 26 * max(q, .01)), WHITE)
        r.circle(x - 56 * q, y - 56 * q, 22 * q, WHITE)
        r.text(x - 56 * q, y - 56 * q, str(i + 1), ("black", 26 * max(q, .01)), INK)
    if back > 0:
        path = [(1820, 120)] + [NODES[k][:2] for k in reversed(ORDER)]
        seg = back * (len(path) - 1)
        i = min(int(seg), len(path) - 2)
        f = seg - i
        px, py = lerp(path[i][0], path[i + 1][0], f), lerp(path[i][1], path[i + 1][1], f)
        for j in range(i + 1):
            r.line([path[j], path[j + 1] if j < i else (px, py)], AMBER, 14, .85)
        r.circle(px, py, 26, AMBER)
        r.circle(px, py, 40 + 10 * math.sin(t * 10), AMBER, .25)
        r.arrow(1500, 700, 1500 - 900 * eout(back), 700, AMBER, 10, 1)
        r.text(1500, 655, "START FROM THE END", ("black", 40), AMBER, anchor="rm")
    if think > 0:
        for k, txt in (("T", "what will Nixon do?"), ("N1", "what will the Post do?"), ("P", "what will Nixon do?")):
            x, y, _, _ = NODES[k]
            bx, by = x + 40, y + 150
            r.rect(bx - 10, by - 34, bx + r.tw(txt, ("bold", 28)) + 30, by + 34, WHITE, .95 * think, r=30)
            r.circle(x + 20, y + 95, 10, WHITE, think)
            r.text(bx + 10, by, txt, ("bold", 28), INK, think, anchor="lm")


@scene("v_tree")
def v_tree(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    reveal = 0.0
    for i in range(4):
        if i < len(m):
            reveal = max(reveal, i + eout(prog(t, M(m, i), M(m, i) + .9)))
    tree(r, t, reveal)
    caps = ["The Times moves first", "Then the President", "Then the Post", "And the President again"]
    k = max(i for i in range(len(m)) if t >= M(m, i) or i == 0)
    r.text(960, 880, caps[min(k, 3)].upper(), ("black", 52), AMBER, eout(prog(t, M(m, k), M(m, k) + .4)))


def scale_scene(r, t, d, m, who_draw, left, right, lcol, rcol, title, tilt_to):
    kb(r, t, d, 1.0, 1.04)
    r.text(960, 110, title, ("black", 60), WHITE, eout(prog(t, 0, .4)))
    tilt = math.sin(t * 2.2) * .12 * (1 - prog(t, d * .5, d * .7)) + tilt_to * eout(prog(t, d * .5, d * .8))
    balance(r, 960, 300, tilt, left, right, lcol, rcol)
    who_draw()


@scene("v_compare_np")
def v_compare_np(r, t, d, m):
    def icon():
        newspaper(r, 120, 380, 260, 220, "Newspaper", "", 1)
    scale_scene(r, t, d, m, icon, "REWARD", "LAWSUIT COST", TEAL, RED, "EACH NEWSPAPER COMPARES", 0)
    r.poly(star_pts(620, 330, 50, 22), AMBER)


@scene("v_compare_pres")
def v_compare_pres(r, t, d, m):
    def icon():
        pres(r, 240, 520, 1.1)
    scale_scene(r, t, d, m, icon, "BENEFITS", "COSTS", TEAL, RED, "THE PRESIDENT COMPARES TOO", 0)


@scene("v_two_courts")
def v_two_courts(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    r.text(960, 120, "TWO COURTS", ("black", 80), WHITE, eout(prog(t, 0, .4)))
    for i, (x, nm, sub, ta) in enumerate(((540, "COURT", "for the Times", frac(m, 0, .35)),
                                         (1380, "SUPREME COURT", "for the Post", frac(m, 0, .6)))):
        p = eout(prog(t, ta, ta + .6))
        court(r, x, 520 + (1 - p) * 60, .75 if i == 0 else .95, p)
        r.text(x, 760, nm, ("black", 54), AMBER if i else WHITE, p)
        r.text(x, 820, sub, ("semi", 38), GREY, p)


@scene("v_fifty")
def v_fifty(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    r.text(560, 140, "NOBODY COULD PREDICT THE JUDGES", ("black", 44), WHITE, eout(prog(t, 0, .4)))
    for i in range(9):
        p = eout(prog(t, .1 + i * .06, .5 + i * .06))
        x = 160 + i * 100
        person(r, x, 420, .5, (30, 30, 36), p)
        r.rect(x - 42, 410, x + 42, 470, (30, 30, 36), p)
        r.text(x, 290 - 10 * math.sin(t * 4 + i), "?", ("black", 44), AMBER, p)
    # pièce qui tourne
    ta = frac(m, 0, .5)
    p = eout(prog(t, ta, ta + .5))
    spin = abs(math.cos(t * 6)) if t < ta + 2.2 else 1
    cx, cy, rad = 1450, 470, 220
    r.ellipse(cx - rad * spin * p, cy - rad * p, cx + rad * spin * p, cy + rad * p, AMBER, p)
    r.ellipse(cx - (rad - 24) * spin * p, cy - (rad - 24) * p, cx + (rad - 24) * spin * p, cy + (rad - 24) * p,
              (226, 160, 40), p)
    if spin > .5:
        r.text(cx, cy, "50%", ("black", 110 * spin * max(p, .01)), INK)
    r.text(cx, 760, "chance that the government wins", ("semi", 38), WHITE, eout(prog(t, ta + .8, ta + 1.3)))
    r.text(cx, 815, "EACH CASE", ("black", 44), AMBER, eout(prog(t, ta + 1, ta + 1.5)))
    r.rect(160 - 60, 560, 960, 640, WHITE, .07 * eout(prog(t, ta, ta + .5)), r=16)
    r.text(530, 600, "ASSUMPTION: 50 / 50", ("black", 44), WHITE, eout(prog(t, ta, ta + .5)))


# ---------------------------------------------------------------- Matteo résout
@scene("v_solve")
def v_solve(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    p = eout(prog(t, 0, .5))
    r.rect(560, 330, 572, 330 + 300 * p, AMBER)
    title_lines(r, t, .15, ["SOLVING", "THE GAME"], 620, 420, ("black", 120), WHITE, anchor="lm", gap=1.0)
    title_lines(r, t, .5, ["step by step"], 620, 620, ("semi", 50), AMBER, anchor="lm")


@scene("v_backward")
def v_backward(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    tree(r, t, 4, eout(prog(t, .3, d - .3)))


@scene("v_bi_title")
def v_bi_title(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    th = eout(prog(t, frac(m, 0, .4), frac(m, 0, .55)))
    tree(r, t, 4, 1.0 if th < 1 else 1.0, think=th)
    p = eback(prog(t, 0, .4))
    r.rect(560, 800, 1360, 930, AMBER, .95 * min(1, p), r=24)
    r.text(960, 865, "BACKWARD INDUCTION", ("black", 64 * max(p, .01)), INK)


def bar(r, x, y, val, maxv, col, label, a=1.0, w=1100, h=90, vtxt=None):
    r.rect(x, y, x + w, y + h, DGREY, .5 * a, r=12)
    if val > .002:
        r.rect(x, y, x + max(h * .3, w * val / maxv), y + h, col, a, r=12)
    r.text(x, y - 40, label, ("black", 40), col, a, anchor="lm")
    if vtxt:
        r.text(x + max(0, w * val / maxv) + 24, y + h / 2, vtxt, ("black", 44), WHITE, a, anchor="lm")


@scene("v_pres_gain")
def v_pres_gain(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    pres(r, 260, 520, 1.3)
    g = eout(prog(t, .3, 1.4))
    bar(r, 560, 330, 18 * g, 20, AMBER, "WHAT NIXON GAINS IF HE WINS", 1, w=1150, h=110)
    c = eout(prog(t, .9, 1.6))
    bar(r, 560, 620, 2 * c, 20, RED, "WHAT A TRIAL COSTS HIM", c, w=1150, h=70)


@scene("v_sue_both")
def v_sue_both(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    # pile ou face 50/50
    p = eout(prog(t, 0, .5))
    r.d.pieslice([(260 - 160) * S, (420 - 160) * S, (260 + 160) * S, (420 + 160) * S], -90, 90, fill=R.C(TEAL, p))
    r.d.pieslice([(260 - 160) * S, (420 - 160) * S, (260 + 160) * S, (420 + 160) * S], 90, 270, fill=R.C(RED, p))
    r.text(330, 420, "WIN", ("black", 32), INK, p)
    r.text(190, 420, "LOSE", ("black", 32), INK, p)
    r.text(260, 640, "EQUAL CHANCE", ("black", 40), WHITE, p)
    for i, (nm, ta) in enumerate((("The New York Times", frac(m, 0, .55)), ("The Washington Post", frac(m, 0, .75)))):
        x = 700 + i * 600
        newspaper(r, x, 220, 500, 420, nm, "", 1)
        gavel(r, x + 560, 650, lerp(-2.0, -2.75, eout(prog(t, ta - .2, ta))), .7, AMBER)
        stamp(r, "SUED", x + 250, 430, t, ta, RED, 80, -10)
    r.text(1250, 800, "HE TAKES BOTH TO COURT", ("black", 56), WHITE, eout(prog(t, frac(m, 0, .8), frac(m, 0, .95))))


@scene("v_np_compare")
def v_np_compare(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    g = eout(prog(t, frac(m, 0, .35), frac(m, 0, .55)))
    c = eout(prog(t, frac(m, 0, .65), frac(m, 0, .85)))
    bar(r, 400, 300, 18 * g, 20, AMBER, "REWARD FROM PUBLISHING", 1, w=1150, h=120, vtxt="BIG" if g > .9 else None)
    bar(r, 400, 580, 2 * c, 20, RED, "LEGAL RISK", c, w=1150, h=80, vtxt="small" if c > .9 else None)
    if len(m) > 1:
        stamp(r, "PUBLISH ANYWAY", 960, 820, t, M(m, 1) + .2, TEAL, 80, -5)


@scene("v_equilibrium")
def v_equilibrium(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    tree(r, t, 4, eq=eout(prog(t, .3, 1.2)))
    q = eout(prog(t, frac(m, 0, .4), frac(m, 0, .6)))
    r.text(960, 870, "BOTH PUBLISH  ·  BOTH ARE SUED", ("black", 60), WHITE, q)


@scene("v_real_story", "teal")
def v_real_story(r, t, d, m):
    r.cam["z"] = 1.0 + .08 * (1 - eout(prog(t, 0, .4)))
    newspaper(r, 300, 220, 520, 440, "The New York Times", "", 1)
    newspaper(r, 1100, 220, 520, 440, "The Washington Post", "", 1)
    checkmark(r, 960, 440, 160, AMBER, 1, prog(t, .2, .7))
    p = eback(prog(t, .4, .8))
    r.text(960, 800, "JUST LIKE THE REAL STORY!", ("black", 90 * max(p, .01)), WHITE)


# ====================================================================== RÉSULTATS
@scene("v_always")
def v_always(r, t, d, m):
    kb(r, t, d, 1.0, 1.08)
    p = eback(prog(t, 0, .4))
    r.text(960, 400, "ALWAYS", ("black", 200 * max(p, .01)), WHITE)
    r.text(960, 600, "THE SAME?", ("black", 160 * max(p, .01)), AMBER)


SITS = [("1", "CHANCE OF WINNING", BLUE), ("2", "SIZE OF THE STORY", AMBER), ("3", "COST OF LAWSUITS", RED)]


@scene("v_three")
def v_three(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    r.text(960, 150, "3 SITUATIONS TESTED", ("black", 76), WHITE, eout(prog(t, 0, .4)))
    for i, (n, nm, col) in enumerate(SITS):
        p = eback(prog(t, .3 + i * .25, .7 + i * .25))
        if p <= .02:
            continue
        x = 420 + i * 540
        r.rect(x - 230 * p, 290, x + 230 * p, 760, col, .15, outline=col, w=4, r=30)
        r.text(x, 460, n, ("black", 200 * p), col)
        r.text(x, 660, nm, ("black", 36 * p), WHITE)


def sitcard(r, t, d, k, l1, l2):
    n, nm, col = SITS[k]
    kb(r, t, d, 1.0, 1.05)
    p = eout(prog(t, 0, .4))
    r.rect(0, 250, 1920 * p, 330, col, 1)
    r.text(200, 290, f"SITUATION {n}  ·  {nm}", ("black", 48), INK, p, anchor="lm")
    title_lines(r, t, .3, [l1, l2], 200, 500, ("black", 96), WHITE, gap=1.2, anchor="lm", cols=[WHITE, col])


@scene("v_sit1")
def v_sit1(r, t, d, m):
    sitcard(r, t, d, 0, "What if the government", "is much more likely to win?")


GX0, GX1, GY0, GY1, VMAX = 230, 1330, 800, 230, 22.0


def gx(p): return GX0 + (GX1 - GX0) * p
def gy(v): return GY0 - (GY0 - GY1) * v / VMAX


def graph(r, t, G, C, p=None, zones=1.0, thr=1.0, note=None, note_a=0.0, appear=1.0, rng=0.0):
    a = appear
    r.line([(GX0, GY0), (GX1 + 30, GY0)], GREY, 4, a)
    r.line([(GX0, GY0), (GX0, GY1 - 40)], GREY, 4, a)
    for v, s in ((0, "0%"), (.5, "50%"), (1, "100%")):
        r.text(gx(v), GY0 + 34, s, ("semi", 28), GREY, a)
    r.text((GX0 + GX1) / 2, GY0 + 82, "government's chance of winning in court →", ("semi", 30), GREY, a)
    ps = clamp(1 - C / G) if G > 0 else 0
    if zones > 0:
        r.rect(gx(0), GY1 - 30, gx(ps), GY0, TEAL, .13 * zones * a)
        r.rect(gx(ps), GY1 - 30, gx(1), GY0, RED, .18 * zones * a)
        if ps > .15:
            r.text((gx(0) + gx(ps)) / 2, GY1, "PUBLISH", ("black", 46), TEAL, zones * a)
        if ps < .85:
            r.text((gx(ps) + gx(1)) / 2, GY1, "STAY SILENT", ("black", 40), RED, zones * a)
        else:
            r.text(gx(1) + 10, GY1 - 75, "STAY SILENT", ("black", 34), RED, zones * a, anchor="rm")
    if rng > 0:
        y = GY0 + 130
        r.rect(gx(0), y - 22, gx(0) + (gx(ps) - gx(0)) * rng, y + 22, AMBER, 1, r=22)
        r.text((gx(0) + gx(ps)) / 2, y + 60, "A VERY WIDE RANGE", ("black", 40), AMBER, rng)
    r.line([(gx(0), gy(G)), (gx(1), gy(0))], AMBER, 9, a)
    r.line([(gx(0), gy(C)), (gx(1), gy(C))], RED, 7, a)
    r.text(1420, 300, "EXPECTED REWARD", ("black", 38), AMBER, a, anchor="lm")
    r.text(1420, 342, "= (1 − chance) × reward", ("semi", 28), AMBER, a, anchor="lm")
    r.text(1420, 420, "LAWSUIT COST", ("black", 38), RED, a, anchor="lm")
    r.text(1420, 462, f"reward = {G:.0f}   cost = {C:.0f}", ("semi", 28), GREY, a, anchor="lm")
    if thr > 0:
        x = gx(ps)
        r.line([(x, GY0), (x, GY1 - 30)], WHITE, 4, thr * a)
        r.circle(x, gy(C), 14, WHITE, thr * a)
        r.text(1420, 550, f"LIMIT ≈ {ps * 100:.0f}%", ("black", 50), WHITE, thr * a, anchor="lm")
    if p is not None:
        x = gx(p); v = (1 - p) * G
        r.line([(x, GY0), (x, gy(v))], AMBER, 3, a * .7)
        r.circle(x, gy(v), 18, AMBER, a)
        r.circle(x, gy(v), 30 + 6 * math.sin(t * 8), AMBER, .3 * a)
        r.rect(x - 52, GY0 - 62, x + 52, GY0 - 18, INK, .8 * a, r=10)
        r.text(x, GY0 - 40, f"{p * 100:.0f}%", ("black", 30), WHITE, a)
    if note and note_a > 0:
        r.rect(1400, 640, 1880, 760, WHITE, .1 * note_a, r=18)
        r.text(1640, 700, note, ("black", 36), WHITE, note_a)


@scene("v_sit1_graph")
def v_sit1_graph(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    p = lerp(.5, .97, einout(prog(t, .5, M(m, 1) + m[1][1] * .5 if len(m) > 1 else d)))
    th = eout(prog(t, M(m, 1), M(m, 1) + .6)) if len(m) > 1 else 0
    graph(r, t, 20, 1, p, zones=eout(prog(t, 0, .6)), thr=th, appear=eout(prog(t, 0, .5)),
          note="more careful" if t < M(m, 1) else "almost certain to lose", note_a=eout(prog(t, .5, .9)))


@scene("v_sit1_lesson")
def v_sit1_lesson(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    p1 = eback(prog(t, frac(m, 0, .3), frac(m, 0, .45)))
    p2 = eback(prog(t, frac(m, 0, .65), frac(m, 0, .8)))
    r.rect(260, 260, 1660, 440, TEAL, .15 * min(p1, 1), outline=TEAL, w=4, oa=min(p1, 1), r=30)
    checkmark(r, 380, 350, 90, TEAL, min(p1, 1), prog(t, frac(m, 0, .3), frac(m, 0, .5)))
    r.text(480, 350, "TAKING RISKS", ("black", 80 * max(p1, .01)), WHITE, anchor="lm")
    r.rect(260, 520, 1660, 700, RED, .15 * min(p2, 1), outline=RED, w=4, oa=min(p2, 1), r=30)
    if p2 > .05:
        cross(r, 380, 610, 80, RED, min(p2, 1))
    r.text(480, 610, "UNLIMITED RISKS", ("black", 80 * max(p2, .01)), WHITE, anchor="lm")


@scene("v_sit2")
def v_sit2(r, t, d, m):
    sitcard(r, t, d, 1, "What if the story", "is less important?")


@scene("v_small_reward")
def v_small_reward(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    g = lerp(18, 2.4, eout(prog(t, .3, 1.4)))
    bar(r, 400, 330, g, 20, AMBER, "REWARD FROM PUBLISHING", 1, w=1150, h=110)
    if len(m) > 1:
        c = eout(prog(t, M(m, 1), M(m, 1) + .8))
        bar(r, 400, 610, lerp(1, 1, c), 20, RED, "LAWSUIT RISK", c, w=1150, h=110)
        # loupe sur le risque : devient grand par rapport au gain
        q = eback(prog(t, frac(m, 1, .4), frac(m, 1, .6)))
        r.text(960, 840, "RISK ≈ REWARD  →  THE RISK NOW MATTERS", ("black", 50), RED, min(q, 1))


@scene("v_sit2_graph")
def v_sit2_graph(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    G = lerp(20, 2.4, eout(prog(t, .2, 1.4)))
    graph(r, t, G, 1, .65, zones=1, thr=1, note="moderate risk → silence", note_a=eout(prog(t, 1.2, 1.6)))


@scene("v_big_small")
def v_big_small(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    p = eout(prog(t, 0, .5))
    newspaper(r, 180, 180, 640, 520, "Big story", "BREAKING!", p)
    q = eout(prog(t, frac(m, 0, .55), frac(m, 0, .7)))
    newspaper(r, 1230, 330, 380, 310, "Small story", "", q)
    checkmark(r, 500, 790, 90, TEAL, p, prog(t, .4, .9))
    r.text(500, 880, "WORTH THE RISK", ("black", 48), TEAL, p)
    r.text(1420, 790, "?", ("black", 110), AMBER, q)
    r.text(1420, 880, "MAYBE NOT", ("black", 48), AMBER, q)


@scene("v_sit3")
def v_sit3(r, t, d, m):
    sitcard(r, t, d, 2, "What if lawsuits", "become more expensive?")


@scene("v_costs")
def v_costs(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    p2 = eout(prog(t, M(m, 1), M(m, 1) + 1.0)) if len(m) > 1 else 0
    tilt = lerp(.3, 0, p2) * eout(prog(t, .3, 1.2))
    balance(r, 960, 300, tilt, "GOVERNMENT", "NEWSPAPERS", RED, BLUE, sc=1.0)
    r.text(960 + 340 * math.cos(tilt), 300 + 340 * math.sin(tilt) + 70, "$$$", ("black", 40), WHITE,
           eout(prog(t, .3, .6)))
    r.text(960 - 340 * math.cos(tilt), 300 - 340 * math.sin(tilt) + 70, "$$$", ("black", 40), WHITE, p2)
    res_a = eout(prog(t, frac(m, 0, .6), frac(m, 0, .75))) * (1 - p2)
    r.text(960, 880, "→ NEWSPAPERS STAY SILENT", ("black", 56), RED, res_a)
    if len(m) > 1 and t >= M(m, 1):
        q = eout(prog(t, frac(m, 1, .5), frac(m, 1, .7)))
        r.text(960, 880, "EXPENSIVE FOR THE GOVERNMENT TOO?", ("black", 54), AMBER, q)


@scene("v_not_worth")
def v_not_worth(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    pres(r, 520, 520, 1.6, 1)
    gavel(r, 1080, 620, -2.3, .9, AMBER)
    p = eback(prog(t, .5, .8))
    if p > .02:
        cross(r, 1000, 450, 260 * min(p, 1.1), RED, 1)
    r.text(1250, 780, "SUING IS NOT WORTH IT", ("black", 64), WHITE, eout(prog(t, .7, 1.1)))


@scene("v_freely", "teal")
def v_freely(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    for k in range(10):
        tk = t - k * .25
        if tk < 0:
            continue
        x = 960 + (k - 4.5) * 160 + math.sin(tk + k) * 30
        y = 950 - tk * 260 + (k % 3) * 40
        r.paste_layer(sheet_layer(), x, y, ang=(k * 33 + tk * 40) % 360, sc=1.3, a=clamp(1.5 - tk * .3))
    p = eback(prog(t, .3, .7))
    r.text(960, 420, "NO THREAT", ("black", 120 * max(p, .01)), WHITE, stroke=8)
    r.text(960, 580, "PUBLISH FREELY", ("black", 120 * max(p, .01)), AMBER, stroke=8)


# ====================================================================== CONCLUSION
DLG_POS = {"celia": 330, "nathan": 760, "matteo": 1160, "noah": 1590}
DLG_KW = ["WHY PUBLISH?", "TOO IMPORTANT TO IGNORE", "REWARDS > RISKS", "WHY SUE?",
          "STILL SOMETHING TO GAIN", "AND IN REAL LIFE?"]


@scene("v_dialogue", nochar=True)
def v_dialogue(r, t, d, m):
    kb(r, t, d, 1.0, 1.02, 960, 560)
    k = max(i for i in range(len(m)) if t >= M(m, i) or i == 0)
    speakers = ["celia", "nathan", "matteo", "noah", "nathan", "celia"]
    cur = speakers[min(k, len(speakers) - 1)]
    x0 = DLG_POS[cur]
    r.d.ellipse([(x0 - 260) * S, 940 * S, (x0 + 260) * S, 1020 * S], fill=R.C(AMBER, .18))
    for who, x in DLG_POS.items():
        on = who == cur
        p = eout(prog(t, .1 * list(DLG_POS).index(who), .5 + .1 * list(DLG_POS).index(who)))
        mood = "neutral" if on else ("think" if k in (0, 3, 5) else "neutral")
        character(r, who, x, 990 + (1 - p) * 300, .78 if on else .7, T(r), talk(r, who), mood,
                  look=(-.6 if x > x0 else .6) if not on else 0)
        r.text(x, 1045, CHARS[who]["name"], ("black", 34), AMBER if on else GREY, p * (1 if on else .7))
    a = eback(prog(t, M(m, k), M(m, k) + .35))
    bx = clamp(x0, 420, 1500)
    bubble(r, bx, 330, DLG_KW[min(k, 5)], min(a, 1), 54, tail=(-1 if x0 < bx else 1 if x0 > bx else 0, 1))


@scene("v_verdict")
def v_verdict(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    calendar(r, 330, 470, 30, "June", 1971, t, 0, .8)
    p = eout(prog(t, frac(m, 0, .25), frac(m, 0, .4)))
    court(r, 1100, 380, .7, p, WHITE)
    q = eback(prog(t, frac(m, 0, .45), frac(m, 0, .55)))
    r.text(1100, 640, "SUPREME COURT", ("black", 60 * max(q, .01)), AMBER)
    stamp(r, "FOR THE NEWSPAPERS", 1100, 800, t, frac(m, 0, .75), TEAL, 64, -4)


@scene("v_press_won", "amber", nochar=True)
def v_press_won(r, t, d, m):
    r.cam["z"] = 1.0 + .1 * (1 - eout(prog(t, 0, .4)))
    rng = np.random.default_rng(5)
    for k in range(80):
        x = rng.uniform(0, 1920); sp = rng.uniform(150, 350); ph = rng.uniform(0, 6)
        y = (rng.uniform(-400, 0) + t * sp) % 1200 - 60
        col = [TEAL, RED, BLUE, WHITE, AMBER][k % 5]
        r.poly(rpoly(x + 20 * math.sin(t * 3 + ph), y, 18, 10, t * 4 + ph), col, .9)
    for who, x in DLG_POS.items():
        character(r, who, x, 1080, .72, T(r), talk(r, who), "happy", arms="up")
    p = eback(prog(t, .1, .5))
    r.text(960, 250, "THE PRESS WON!", ("black", 150 * max(p, .01)), WHITE)


@scene("v_lesson")
def v_lesson(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    p = eout(prog(t, 0, .4))
    r.text(960, 200, "NOT ONLY BECAUSE THEY WERE", ("black", 54), WHITE, p)
    r.text(960, 360, "BRAVE", ("black", 170), AMBER, p)
    s = eout(prog(t, frac(m, 0, .7), frac(m, 0, .85)))
    if s > 0:
        w = r.tw("BRAVE", ("black", 170))
        r.rect(960 - w / 2 - 20, 355, 960 - w / 2 - 20 + (w + 40) * s, 375, RED)
    if len(m) > 1:
        q = eback(prog(t, M(m, 1), M(m, 1) + .4))
        r.text(960, 560, "+", ("black", 90), WHITE, min(q, 1))
        stamp(r, "RATIONAL", 960, 730, t, M(m, 1) + .2, TEAL, 120, -4)


@scene("v_range")
def v_range(r, t, d, m):
    end = m[-1][0] + m[-1][1] + .4
    if t > end:
        # carton de fin : les 4 personnages saluent
        te = t - end
        kb(r, t, d, 1.0, 1.0)
        p = eout(prog(te, 0, .6))
        title_lines(r, te, .1, ["THE PENTAGON PAPERS", "a game theory story"], 960, 230, ("black", 90), WHITE,
                    cols=[WHITE, AMBER])
        for who, x in DLG_POS.items():
            character(r, who, x, 1080 + (1 - p) * 300, .7, T(r), 0, "happy", arms="up")
        return
    kb(r, t, d, 1.0, 1.02)
    if t < M(m, 1):
        p = eback(prog(t, 0, .4))
        r.text(960, 400, "WHEN WAS THE REAL STORY", ("black", 80 * max(p, .01)), WHITE)
        r.text(960, 520, "THE LOGICAL RESULT?", ("black", 80 * max(p, .01)), AMBER)
        return
    graph(r, t, 20, 1, None, zones=1, thr=1, rng=eout(prog(t, frac(m, 1, .5), frac(m, 1, .8))))


# ====================================================================== PLANS FUSIONNÉS (moins de coupes)
def has(m, i):
    return len(m) > i


@scene("v_nathan_intro", "desk", nochar=True)
def v_nathan_intro_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.05, 900, 520)
    r.rect(0, 0, 1920, 700, (46, 34, 26), .6)
    r.rect(1080, 120, 1660, 600, (90, 62, 40), 1, r=10)
    newspaper(r, 1110, 150, 520, 420, "The New York Times", "", 1)
    r.rect(0, 760, 1920, 1080, (40, 27, 18), 1)
    r.rect(0, 752, 1920, 768, (90, 62, 40), 1)
    # « MARCH 1971 » tapé lettre par lettre
    s = "MARCH 1971"
    n = int(prog(t, 0.0, 0.7) * len(s) + 0.999)
    r.text(120, 150, s[:n], ("black", 130), WHITE, anchor="lm")
    w = r.tw(s, ("black", 130))
    r.rect(120, 225, 120 + w * eout(prog(t, .8, 1.4)), 235, RED)
    p = eout(prog(t, 0, .6))
    character(r, "nathan", 620, 830 + (1 - p) * 300, 1.1, T(r), talk(r, "nathan"))
    if has(m, 1):
        name_tag(r, "nathan", 140, 860, eout(prog(t, M(m, 1), M(m, 1) + .5)))
        chip(r, 1370, 680, "YOU = THE EDITOR", AMBER, eout(prog(t, frac(m, 1, .2), frac(m, 1, .4))), 38)


@scene("v_dilemma")
def v_dilemma_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    hl = 1 if t < M(m, 1) else (2 if not has(m, 2) or t < M(m, 2) else 3)
    for side, (x, title, col, sub) in enumerate(((500, "PUBLISH", TEAL, "The public has the right to know"),
                                                 (1380, "THE RISK", RED, "Lawsuit · money · stopped"))):
        ta = 0 if side == 0 else M(m, 1)
        q = eback(prog(t, ta, ta + .5))
        if q <= .01:
            continue
        dim = 1 if (hl == side + 1 or hl == 3) else .4
        w, h = 760 * q, 560 * q
        r.rect(x - w / 2, 480 - h / 2, x + w / 2, 480 + h / 2, col, .16 * dim, outline=col, w=5, oa=dim, r=30)
        r.text(x, 330, "ON ONE HAND" if side == 0 else "ON THE OTHER HAND", ("bold", 30), GREY, dim * q)
        r.text(x, 410, title, ("black", 100 * max(q, .01)), WHITE, dim)
        r.text(x, 650, sub, ("semi", 36 * max(q, .01)), col, dim)
        if side == 0:
            r.circle(x - 20, 530, 50 * q, None, dim, outline=WHITE, w=12)
            r.line([(x + 15, 565), (x + 70, 620)], WHITE, 16, dim * q)
        else:
            gavel(r, x - 160, 600, lerp(-2.0, -.6, eout(prog(t, ta + .4, ta + .8))), .5, AMBER, dim)
            coins(r, x + 40, 590, 3, dim, .6)
            p2 = eback(prog(t, frac(m, 1, .6), frac(m, 1, .75)))
            r.poly([(x + 230 + 50 * p2 * math.cos(math.pi / 8 + k * math.pi / 4),
                     540 + 50 * p2 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)], RED, dim)
            r.text(x + 230, 540, "STOP", ("black", 26 * max(p2, .01)), WHITE, dim)
    if hl == 3:
        p = eback(prog(t, M(m, 2), M(m, 2) + .4))
        r.rect(560, 830, 1360, 930, WHITE, .95 * min(p, 1), r=50)
        r.text(960, 880, "SO… WHAT DO YOU DO?", ("black", 60 * max(p, .01)), INK)


@scene("v_furious", "red", nochar=True)
def v_furious_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.05)
    k = max(0, 1 - t / .5)
    r.cam["sx"] += math.sin(t * 80) * 12 * k
    character(r, "matteo", 360, 1000, .95, T(r), talk(r, "matteo"), "surprised")
    name_tag(r, "matteo", 120, 120, eout(prog(t, .3, .7)))
    pres(r, 1300, 600, 2.0, 1, angry=True, t=t)
    p = eback(prog(t, .1, .5))
    r.text(1300, 900, "FURIOUS!", ("black", 120 * max(p, .01)), WHITE)
    if has(m, 1):
        q = eback(prog(t, M(m, 1), M(m, 1) + .4))
        if q > .01:
            bubble(r, 1300, 170, "STOP THE NEWSPAPERS!", min(q, 1), 56)
            chip(r, 1300, 280, "PRESIDENT RICHARD NIXON", WHITE, eout(prog(t, M(m, 1) + .3, M(m, 1) + .7)), 28)


@scene("v_post")
def v_post_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    newspaper(r, 140, 200, 600, 500, "The New York Times", "", 1, grey=True)
    stamp(r, "STOPPED", 440, 460, t, -1, RED, 66, -14)
    p = eout(prog(t, .2, .8))
    newspaper(r, 1120, 200 + (1 - p) * 600, 640, 520, "The Washington Post", "", p)
    second = has(m, 1) and t >= M(m, 1)
    sw = eout(prog(t, M(m, 1), M(m, 1) + .4)) if has(m, 1) else 0
    a = eout(prog(t, frac(m, 0, .4), frac(m, 0, .6))) * (1 - sw)
    doc_sheet(r, 850, 340, 170, 220, a=a, title="TOP SECRET")
    r.arrow(1030, 450, 1110, 450, AMBER, 8, a, p=a)
    r.text(935, 610, "SAME DOCS", ("black", 36), AMBER, a)
    if second:
        r.ellipse(830, 390, 1040, 500, WHITE, sw)
        r.circle(880 + 10 * math.sin(t * 2), 445, 38, INK, sw)
        r.arrow(820, 445, 760, 445, AMBER, 8, sw, p=sw)
        r.text(440, 790, "IT KNOWS WHAT HAPPENED", ("black", 40), WHITE, sw)
    stamp(r, "PUBLISHES TOO", 1440, 800, t, frac(m, 0, .7), TEAL, 56, -6)


def qrow(r, t, ta, y, n, l1, l2, col):
    p = eback(prog(t, ta, ta + .45))
    if p <= .01:
        return
    r.circle(300, y, 110 * p, col, 1)
    r.text(300, y, f"?{n}", ("black", 100 * max(p, .01)), INK)
    title_lines(r, t, ta + .15, [l1, l2], 470, y - 45, ("black", 64), WHITE, gap=1.3, anchor="lm", cols=[WHITE, col])


@scene("v_questions")
def v_questions(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    qrow(r, t, 0, 300, 1, "Why would newspapers publish", "if they could face a lawsuit?", AMBER)
    if has(m, 1):
        qrow(r, t, M(m, 1), 640, 2, "Why would the President sue", "if he could lose in court?", RED)


@scene("v_chess")
def v_chess_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.03, 820, 520)
    N, cs, x0, y0 = 6, 100, 200, 220
    for i in range(N):
        for j in range(N):
            r.rect(x0 + i * cs, y0 + j * cs, x0 + (i + 1) * cs, y0 + (j + 1) * cs,
                   (232, 222, 200) if (i + j) % 2 == 0 else (120, 90, 60), 1)
    moves = [((1, 4), (1, 2)), ((4, 1), (4, 3)), ((2, 5), (3, 3)), ((3, 0), (2, 2)), ((0, 5), (0, 3)),
             ((5, 1), (5, 2))]
    order = ["b1", "r1", "b2", "r2", "b3", "r3"]
    pieces = {"b1": [1, 4], "r1": [4, 1], "b2": [2, 5], "r2": [3, 0], "b3": [0, 5], "r3": [5, 1]}
    step = d / 7
    turn = 0
    for k, (a, b) in enumerate(moves):
        p = einout(prog(t, (k + .5) * step, (k + .5) * step + .6))
        pieces[order[k]] = [lerp(a[0], b[0], p), lerp(a[1], b[1], p)]
        if t >= (k + .5) * step:
            turn = k
    for key, (i, j) in pieces.items():
        cx, cy = x0 + (i + .5) * cs, y0 + (j + .5) * cs
        col = BLUE if key[0] == "b" else RED
        r.circle(cx, cy - 18, 20, col)
        r.poly([(cx - 16, cy - 2), (cx + 16, cy - 2), (cx + 30, cy + 32), (cx - 30, cy + 32)], col)
    title_lines(r, t, 0, ["A SEQUENTIAL", "GAME"], 1290, 230, ("black", 84), AMBER, gap=1.05)
    sec = has(m, 1)
    a = eout(prog(t, M(m, 1), M(m, 1) + .5)) if sec else 0
    r.text(1290, 470, "ONE AFTER ANOTHER", ("black", 52), WHITE, a)
    col = BLUE if turn % 2 == 0 else RED
    r.rect(1090, 540, 1490, 630, col, .9 * a, r=45)
    r.text(1290, 585, "NEWSPAPER'S TURN" if turn % 2 == 0 else "PRESIDENT'S TURN", ("black", 36), WHITE, a)
    if sec:
        q = eout(prog(t, frac(m, 1, .6), frac(m, 1, .8)))
        r.text(1290, 700, "…knowing what the other", ("semi", 38), AMBER, q)
        r.text(1290, 748, "has already played", ("semi", 38), AMBER, q)


@scene("v_compare_np")
def v_compare_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    sec = has(m, 1) and t >= M(m, 1)
    sw = eout(prog(t, M(m, 1), M(m, 1) + .4)) if has(m, 1) else 0
    title = "THE PRESIDENT COMPARES TOO" if sec else "EACH NEWSPAPER COMPARES"
    r.text(960, 110, title, ("black", 60), WHITE, eout(prog(t, 0, .4)) if not sec else sw)
    tilt = math.sin(t * 2.2) * .12
    if sec:
        balance(r, 960, 300, tilt, "BENEFITS", "COSTS", TEAL, RED, a=sw)
        pres(r, 240, 520, 1.1, sw)
    else:
        balance(r, 960, 300, tilt, "REWARD", "LAWSUIT COST", TEAL, RED)
        newspaper(r, 120, 380, 260, 220, "Newspaper", "", 1)


@scene("v_solve_tree")
def v_solve_tree(r, t, d, m):
    kb(r, t, d, 1.0, 1.02)
    back = eout(prog(t, M(m, 1) + .2, M(m, 2) - .2)) if has(m, 2) else (eout(prog(t, M(m, 1), d)) if has(m, 1) else 0)
    th = eout(prog(t, frac(m, 2, .3), frac(m, 2, .45))) if has(m, 2) else 0
    tree(r, t, 4, back, think=th)
    p = eback(prog(t, 0, .4)) * (1 - eout(prog(t, M(m, 1), M(m, 1) + .3)) if has(m, 1) else 1)
    if p > .01:
        r.rect(560, 790, 1360, 920, WHITE, .95 * min(p, 1), r=24)
        r.text(960, 855, "SOLVING THE GAME · step by step", ("black", 48 * max(p, .01)), INK)
    if has(m, 2) and t >= M(m, 2):
        q = eback(prog(t, M(m, 2), M(m, 2) + .4))
        r.rect(560, 800, 1360, 930, AMBER, .95 * min(q, 1), r=24)
        r.text(960, 865, "BACKWARD INDUCTION", ("black", 64 * max(q, .01)), INK)


@scene("v_equilibrium")
def v_equilibrium_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    tree(r, t, 4, eq=eout(prog(t, .3, 1.2)))
    real = has(m, 1) and t >= M(m, 1)
    q = eout(prog(t, frac(m, 0, .3), frac(m, 0, .5))) * (1 - (eout(prog(t, M(m, 1), M(m, 1) + .3)) if has(m, 1) else 0))
    r.text(960, 870, "BOTH PUBLISH  ·  BOTH ARE SUED", ("black", 60), WHITE, q)
    if real:
        p = eback(prog(t, M(m, 1), M(m, 1) + .4))
        r.rect(460, 800, 1460, 940, TEAL, .95 * min(p, 1), r=30)
        checkmark(r, 560, 870, 70, WHITE, min(p, 1), prog(t, M(m, 1), M(m, 1) + .5))
        r.text(1010, 870, "JUST LIKE THE REAL STORY!", ("black", 56 * max(p, .01)), WHITE)


@scene("v_always")
def v_always_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.04)
    mv = eout(prog(t, M(m, 1), M(m, 1) + .5)) if has(m, 1) else 0
    p = eback(prog(t, 0, .4))
    y1, s1 = lerp(400, 110, mv), lerp(200, 70, mv)
    r.text(960, y1, "ALWAYS THE SAME?" if mv > .5 else "ALWAYS", ("black", s1 * max(p, .01)), WHITE if mv <= .5 else AMBER)
    if mv <= .5:
        r.text(960, 600, "THE SAME?", ("black", 160 * max(p, .01)), AMBER, 1 - mv * 2)
    if has(m, 1):
        for i, (n, nm, col) in enumerate(SITS):
            q = eback(prog(t, M(m, 1) + .3 + i * .25, M(m, 1) + .7 + i * .25))
            if q <= .02:
                continue
            x = 420 + i * 540
            r.rect(x - 230 * q, 260, x + 230 * q, 730, col, .15, outline=col, w=4, r=30)
            r.text(x, 430, n, ("black", 200 * q), col)
            r.text(x, 630, nm, ("black", 36 * q), WHITE)


# dialogue : sans les prénoms en bas (place pour les sous-titres)
_old_dialogue = SCENES["v_dialogue"][0]


@scene("v_dialogue", nochar=True)
def v_dialogue_m(r, t, d, m):
    kb(r, t, d, 1.0, 1.02, 960, 540)
    k = max(i for i in range(len(m)) if t >= M(m, i) or i == 0)
    speakers = ["celia", "nathan", "matteo", "noah", "nathan", "celia"]
    cur = speakers[min(k, len(speakers) - 1)]
    x0 = DLG_POS[cur]
    r.d.ellipse([(x0 - 240) * S, 860 * S, (x0 + 240) * S, 930 * S], fill=R.C(AMBER, .2))
    for who, x in DLG_POS.items():
        on = who == cur
        idx = list(DLG_POS).index(who)
        p = eout(prog(t, .1 * idx, .5 + .1 * idx))
        character(r, who, x, 900 + (1 - p) * 300, .74 if on else .66, T(r), talk(r, who),
                  "neutral" if on else ("think" if k in (0, 3, 5) else "neutral"),
                  look=(-.6 if x > x0 else .6) if not on else 0)
        r.rect(x - 70, 905, x + 70, 945, AMBER if on else DGREY, p * (1 if on else .8), r=20)
        r.text(x, 925, CHARS[who]["name"], ("black", 24), INK if on else WHITE, p)
    a = eback(prog(t, M(m, k), M(m, k) + .35))
    bx = clamp(x0, 420, 1500)
    bubble(r, bx, 250, DLG_KW[min(k, 5)], min(a, 1), 54, tail=(-1 if x0 < bx else 1 if x0 > bx else 0, 1))


# ====================================================================== SANS GRAPHIQUE NI CHIFFRES
def chance_bar(r, t, pos, red_from=.93, a=1.0, y=380, zones=1.0, marker=True, title=True):
    """Barre « chances que le gouvernement gagne » : de NO CHANCE à ALMOST CERTAIN, sans chiffres."""
    x0, x1, h = 260, 1660, 64
    X = lambda p: x0 + (x1 - x0) * p
    if title:
        r.text(960, y - 225, "GOVERNMENT'S CHANCE OF WINNING IN COURT", ("black", 42), WHITE, a)
    r.rect(x0, y - h / 2, x1, y + h / 2, DGREY, a, r=h / 2)
    if zones > 0:
        r.rect(x0, y - h / 2, X(red_from), y + h / 2, TEAL, a * zones, r=h / 2)
        r.rect(X(red_from) - 10, y - h / 2, x1, y + h / 2, RED, a * zones, r=h / 2)
    for p, s in ((0, "NO CHANCE"), (.5, "EVEN"), (1, "ALMOST CERTAIN")):
        r.text(X(p), y + 80, s, ("bold", 30), GREY, a, anchor="lm" if p == 0 else "rm" if p == 1 else "mm")
    if marker:
        x = X(pos)
        r.poly([(x - 26, y - h / 2 - 40), (x + 26, y - h / 2 - 40), (x, y - h / 2 - 6)], WHITE, a)
        court(r, x, y - h / 2 - 105, .17, a, WHITE)


def verdict_card(r, word, col, a=1.0, y=720, sub=None):
    if a <= .01:
        return
    w = r.tw(word, ("black", 80)) + 260
    r.rect(960 - w / 2, y - 85, 960 + w / 2, y + 85, col, .18 * a, outline=col, w=5, oa=a, r=30)
    newspaper(r, 960 - w / 2 + 30, y - 60, 130, 120, "News", "", a, lines=True, grey=(col == RED))
    r.text(960 - w / 2 + 200, y - (12 if sub else 0), word, ("black", 80), col, a, anchor="lm")
    if sub:
        r.text(960 - w / 2 + 204, y + 50, sub, ("semi", 30), WHITE, a, anchor="lm")


@scene("v_sit1_graph")
def v_sit1_nochart(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    # 0 : « more careful » (le curseur glisse vers LIKELY)   1 : « almost certain » -> ne publie pas
    p = lerp(.5, .8, einout(prog(t, .3, 1.6)))
    if has(m, 1):
        p = lerp(p, .97, einout(prog(t, M(m, 1), M(m, 1) + 1.2)))
    chance_bar(r, t, p, a=eout(prog(t, 0, .4)))
    if p < .93:
        k = prog(p, .5, .8)
        verdict_card(r, "PUBLISH" if k < .5 else "MORE CAREFUL", TEAL if k < .5 else AMBER, eout(prog(t, .2, .6)))
    else:
        q = eback(prog(t, M(m, 1) + 1.0, M(m, 1) + 1.4))
        verdict_card(r, "STAY SILENT", RED, min(q, 1), sub="losing is almost certain")


@scene("v_sit2_graph")
def v_sit2_nochart(r, t, d, m):
    kb(r, t, d, 1.0, 1.03)
    r.text(960, 110, "A SMALL STORY vs A MODERATE RISK", ("black", 56), WHITE, eout(prog(t, 0, .4)))
    tilt = lerp(0, .28, eback(prog(t, .6, 1.5)))           # le risque l'emporte
    balance(r, 960, 290, tilt, "SMALL REWARD", "LAWSUIT RISK", AMBER, RED)
    # petit gain / risque modéré dans les plateaux
    lx, ly = 960 - 340 * math.cos(tilt), 290 - 340 * math.sin(tilt)
    rx, ry = 960 + 340 * math.cos(tilt), 290 + 340 * math.sin(tilt)
    r.poly(star_pts(lx, ly + 90, 26, 11), AMBER)
    gavel(r, rx - 40, ry + 110, -.5, .32, AMBER)
    stamp(r, "STAY SILENT", 960, 840, t, 1.6, RED, 70, -5)


@scene("v_range")
def v_range_nochart(r, t, d, m):
    end = m[-1][0] + m[-1][1] + .4
    if t > end:
        te = t - end
        kb(r, t, d, 1.0, 1.0)
        p = eout(prog(te, 0, .6))
        title_lines(r, te, .1, ["THE PENTAGON PAPERS", "a game theory story"], 960, 230, ("black", 90), WHITE,
                    cols=[WHITE, AMBER])
        for who, x in DLG_POS.items():
            character(r, who, x, 1080 + (1 - p) * 300, .7, T(r), 0, "happy", arms="up")
        return
    kb(r, t, d, 1.0, 1.02)
    if not has(m, 1) or t < M(m, 1):
        p = eback(prog(t, 0, .4))
        r.text(960, 400, "WHEN WAS THE REAL STORY", ("black", 80 * max(p, .01)), WHITE)
        r.text(960, 520, "THE LOGICAL RESULT?", ("black", 80 * max(p, .01)), AMBER)
        return
    t1 = t - M(m, 1)
    z = eout(prog(t1, .2, 1.4))
    chance_bar(r, t, .5, a=1, y=430, zones=z, marker=False)
    x0, x1 = 260, 260 + 1400 * .93
    # accolade sur la zone verte
    a = eout(prog(t1, 1.0, 1.5))
    r.line([(x0 + 20, 560), (x0 + 20, 590), (x1 - 20, 590), (x1 - 20, 560)], AMBER, 6, a)
    r.text((x0 + x1) / 2, 650, "A VERY WIDE RANGE", ("black", 70), AMBER, a)
    q = eout(prog(t1, 1.6, 2.1))
    r.text((x0 + x1) / 2, 740, "newspapers publish  +  Nixon sues  =  the real story", ("semi", 38), WHITE, q)
