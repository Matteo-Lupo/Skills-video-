# -*- coding: utf-8 -*-
"""Bande son v2 : musique rythmée générée + bruitages calés sur les animations (sans voix).
python3 audio2.py  ->  pentagon_papers_final.mp4 + pistes séparées (musique, bruitages, mix)"""
import os, sys, math, wave, subprocess
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2
from scenes2 import M, frac

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("WORK", os.path.join(HERE, "build"))
RNG = np.random.default_rng(11)
BPM = 100
BEAT = 60 / BPM


# ====================================================================== outils
def tt(n): return np.arange(n) / SR
def nz(n): return RNG.standard_normal(n).astype(np.float32)


def band(x, lo, hi):
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x)).astype(np.float32)


def norm(x, peak=1.0):
    return (x / (np.abs(x).max() + 1e-9) * peak).astype(np.float32)


def stereo(x, pan=0.0):
    l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    return np.stack([x * l * 1.414, x * r * 1.414], 1).astype(np.float32)


def add(buf, t0, s, gain=1.0, pan=0.0):
    if s.ndim == 1:
        s = stereo(s, pan)
    i = int(round(t0 * SR))
    if i < 0:
        s = s[-i:]; i = 0
    if i >= len(buf):
        return
    n = min(len(s), len(buf) - i)
    buf[i:i + n] += s[:n] * gain


def nf(m): return 440.0 * 2 ** ((m - 69) / 12)


# ====================================================================== batterie / instruments
def mk_kick():
    n = int(.45 * SR); t = tt(n)
    f = 45 + 110 * np.exp(-t * 35)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    s[:200] += nz(200) * np.linspace(.6, 0, 200)
    return norm(np.tanh(s * 2.2), .95)


def mk_snare():
    n = int(.3 * SR); t = tt(n)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 28)
    noise = band(nz(n), 1500, 9000) * np.exp(-t * 16)
    return norm(body * .6 + noise * 1.4, .8)


def mk_clap():
    n = int(.35 * SR); t = tt(n)
    e = np.zeros(n)
    for k in range(3):
        a = int(k * .011 * SR); e[a:] += np.exp(-(t[: n - a]) * 70)
    e += np.exp(-t * 14) * .6
    return norm(band(nz(n), 900, 6000) * e, .75)


def mk_hat(open_=False):
    n = int((.32 if open_ else .06) * SR); t = tt(n)
    return norm(band(nz(n), 7000, 16000) * np.exp(-t * (11 if open_ else 70)), .5)


def mk_crash():
    n = int(2.2 * SR); t = tt(n)
    return norm(band(nz(n), 3500, 15000) * np.exp(-t * 2.2), .55)


def bass_note(m, dur):
    n = int(dur * SR); t = tt(n); f = nf(m)
    s = np.zeros(n, np.float32)
    for h in range(1, 7):
        s += np.sin(2 * np.pi * f * h * t) / h ** 1.6
    env = np.minimum(1, t / .006) * (0.55 + .45 * np.exp(-t * 9)) * np.minimum(1, (dur - t) / .03)
    return np.tanh(s * env * 1.6).astype(np.float32) * .8


def pluck(m, dur=.35):
    n = int(dur * SR); t = tt(n); f = nf(m)
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (8 + 6 * h)) / h for h in range(1, 6))
    return (s * np.minimum(1, t / .003)).astype(np.float32) * .5


def pad(chord, dur):
    n = int(dur * SR); t = tt(n)
    s = np.zeros(n, np.float32)
    for m in chord:
        for det in (-.1, .1):
            f = nf(m + 12) * 2 ** (det / 12)
            s += np.sin(2 * np.pi * f * t + RNG.uniform(0, 6)) + .3 * np.sin(4 * np.pi * f * t)
    env = np.minimum(1, t / .5) * np.minimum(1, (dur - t) / .6)
    return (s * env / (len(chord) * 3)).astype(np.float32)


KICK, SNARE, CLAP = mk_kick(), mk_snare(), mk_clap()
HAT, OHAT, CRASH = mk_hat(), mk_hat(True), mk_crash()

PROGS = {
    "tense": [(57, 60, 64), (53, 57, 60), (50, 53, 57), (52, 56, 59)],   # Am F Dm E
    "light": [(53, 57, 60), (48, 52, 55), (55, 59, 62), (57, 60, 64)],   # F C G Am
    "build": [(50, 53, 57), (53, 57, 60), (55, 59, 62), (57, 60, 64)],   # Dm F G Am
    "warm": [(48, 52, 55), (55, 59, 62), (57, 60, 64), (53, 57, 60)],    # C G Am F
}


def music(total, sections):
    """sections : liste (t0, mood, énergie) ; énergie -1 = break (silence de batterie)."""
    N = int(total * SR) + SR
    buf = np.zeros((N, 2), np.float32)
    nb = int(total / BEAT) + 1
    starts = [s[0] for s in sections]

    def sec_at(t):
        k = max(i for i in range(len(sections)) if starts[i] <= t + 1e-6 or i == 0)
        return k, sections[k]

    for b in range(nb):
        t = b * BEAT
        k, (t0, mood, e) = sec_at(t)
        bar, beat = b // 4, b % 4
        chord = PROGS[mood][bar % 4]
        root = chord[0] - 24
        nxt = sections[k + 1] if k + 1 < len(sections) else None
        # crash à l'arrivée d'une section énergique
        if e >= 2 and abs(t - t0) < BEAT / 2 + 1e-6:
            add(buf, t, CRASH, .7)
        if beat == 0:
            add(buf, t, pad(chord, 4 * BEAT + .6), .55 if e < 2 else .35)
        if e < 0:
            continue
        # roulement avant une section plus forte
        fill = nxt is not None and nxt[2] > e and nxt[0] - t <= BEAT * 2 + 1e-6 and nxt[0] - t > 0
        # grosse caisse
        if e == 0 and beat == 0:
            add(buf, t, KICK, .35)
        if e == 1 and beat in (0,):
            add(buf, t, KICK, .7)
            if bar % 2 == 1:
                add(buf, t + BEAT * 1.5, KICK, .45)
        if e >= 2:
            if beat in (0, 2):
                add(buf, t, KICK, .9)
            if beat == 2 and bar % 2 == 1:
                add(buf, t + BEAT * .5, KICK, .6)
            if beat == 3 and e >= 3:
                add(buf, t + BEAT * .75, KICK, .45)
        # caisse claire / clap
        if e == 1 and beat == 2:
            add(buf, t, CLAP, .55)
        if e >= 2 and beat in (1, 3):
            add(buf, t, SNARE, .65); add(buf, t, CLAP, .45)
        # charleston
        if e >= 1:
            sub = 4 if e >= 3 else 2
            for s in range(sub):
                acc = .5 if s % sub == 0 else .28
                add(buf, t + s * BEAT / sub, HAT, acc, pan=.35)
            if e >= 2 and beat == 3 and bar % 2 == 0:
                add(buf, t + BEAT / 2, OHAT, .3, pan=.35)
        # basse
        if e == 1 and beat == 0:
            add(buf, t, bass_note(root, 4 * BEAT - .05), .45)
        if e >= 2:
            for s in range(2):
                m = root + (12 if (s == 1 and beat == 3) else 0)
                add(buf, t + s * BEAT / 2, bass_note(m, BEAT / 2 - .02), .5)
        # arpège
        if e >= 3 or (e == 2 and mood in ("light", "warm")):
            notes = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[1] + 24]
            for s in range(4 if e >= 3 else 2):
                add(buf, t + s * BEAT / (4 if e >= 3 else 2), pluck(notes[(beat * 4 + s) % 4]),
                    .35 if e >= 3 else .25, pan=-.3 if s % 2 else .3)
        if fill:
            for s in range(4):
                add(buf, t + s * BEAT / 4, SNARE, .25 + .1 * s)
    return buf


# ====================================================================== bruitages
def whoosh(dur=.5, lo=600, hi=5000, rev=False):
    n = int(dur * SR); t = tt(n)
    x = band(nz(n), lo, hi)
    env = np.sin(np.pi * t / dur) ** 2
    env = env * (t / dur if not rev else 1) ** .5 if not rev else (t / dur) ** 2.5
    return norm(x * env, .7)


def boom():
    n = int(2.0 * SR); t = tt(n)
    f = 38 + 70 * np.exp(-t * 12)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    crack = band(nz(n), 200, 5000) * np.exp(-t * 22)
    return norm(np.tanh((b * 1.4 + crack * .7) * 1.8), 1.0)


def hit():
    n = int(.6 * SR); t = tt(n)
    f = 60 + 120 * np.exp(-t * 40)
    b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return norm(np.tanh(b * 2 + band(nz(n), 1000, 8000) * np.exp(-t * 35)), .9)


def pop(pitch=1.0):
    n = int(.12 * SR); t = tt(n)
    f = 900 * pitch * np.exp(-t * 18)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35), .55)


def tick():
    n = int(.025 * SR); t = tt(n)
    return norm(band(nz(n), 2000, 9000) * np.exp(-t * 300), .4)


def stamp_sfx():
    n = int(.7 * SR); t = tt(n)
    thud = np.sin(2 * np.pi * np.cumsum(70 + 80 * np.exp(-t * 50)) / SR) * np.exp(-t * 14)
    slap = band(nz(n), 300, 4000) * np.exp(-t * 45)
    return norm(np.tanh((thud + slap * 1.2) * 1.8), .95)


def gavel_sfx():
    n = int(.8 * SR); t = tt(n)
    wood = (np.sin(2 * np.pi * 520 * t) * .6 + np.sin(2 * np.pi * 1310 * t) * .4) * np.exp(-t * 30)
    thump = np.sin(2 * np.pi * 85 * t) * np.exp(-t * 12)
    return norm(wood + thump * 1.3 + band(nz(n), 1000, 6000) * np.exp(-t * 80) * .5, 1.0)


def glitch():
    n = int(.45 * SR); o = np.zeros(n, np.float32)
    for _ in range(9):
        a = RNG.integers(0, n - 3000); L = int(RNG.integers(500, 3000))
        sq = np.sign(np.sin(2 * np.pi * RNG.uniform(120, 1800) * np.arange(L) / SR))
        o[a:a + L] += sq * .3
    o += band(nz(n), 2000, 10000) * .15
    return norm(o, .6)


def riser(dur=1.5):
    n = int(dur * SR); t = tt(n)
    f = 200 * 2 ** (3 * t / dur)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .4 + band(nz(n), 1500, 9000) * .6
    return norm(s * (t / dur) ** 2, .55)


def ding(p=1.0):
    n = int(1.5 * SR); t = tt(n); f = 1320 * p
    s = sum(np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + 2 * i)) / (i + 1)
            for i, h in enumerate((1, 2.76, 5.4)))
    return norm(s, .5)


def success():
    o = np.zeros(int(1.2 * SR), np.float32)
    for i, m in enumerate((72, 76, 79, 84)):
        p = pluck(m, .8) * 1.4
        a = int(i * .08 * SR); o[a:a + len(p)] += p[: len(o) - a]
    return norm(o, .6)


def buzzer():
    n = int(.45 * SR); t = tt(n)
    s = np.sign(np.sin(2 * np.pi * 110 * t)) * .5 + np.sign(np.sin(2 * np.pi * 116 * t)) * .5
    return norm(band(s.astype(np.float32), 80, 3000) * np.minimum(1, (.45 - t) / .05), .5)


def scratch():
    n = int(.5 * SR); t = tt(n)
    rate = np.sin(2 * np.pi * 7 * t) * 3000 + 3500
    s = band(nz(n), 300, 6000) * (0.5 + .5 * np.sin(np.cumsum(rate) / SR * 2 * np.pi * .02))
    return norm(s * np.exp(-t * 3), .6)


def sweep(up=True, dur=1.0):
    n = int(dur * SR); t = tt(n)
    f = 200 * 2 ** ((2.5 if up else -1.8) * t / dur) * (1 if up else 3)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur), .35)


def sparkle(dur=1.2):
    o = np.zeros(int(dur * SR), np.float32)
    for _ in range(14):
        p = pluck(int(RNG.integers(84, 100)), .25)
        a = int(RNG.uniform(0, dur - .25) * SR); o[a:a + len(p)] += p
    return norm(o, .4)


BANK = dict(whoosh=lambda: whoosh(), whoosh_big=lambda: whoosh(.8, 300, 4000), rev=lambda: whoosh(.9, 400, 5000, True),
            boom=boom, hit=hit, pop=pop, pop_hi=lambda: pop(1.5), pop_lo=lambda: pop(.7), tick=tick,
            stamp=stamp_sfx, gavel=gavel_sfx, glitch=glitch, ding=ding, success=success, buzzer=buzzer,
            scratch=scratch, up=lambda: sweep(True), down=lambda: sweep(False, 1.1), sparkle=sparkle)


def S(*ev):
    return list(ev)


# événements par plan : fonction (d, m) -> [(instant relatif, son, gain)]
CUES = {
    "v_title": lambda d, m: [(i * .08, "tick", .8) for i in range(10)] + [(.9, "boom", 1)],
    "v_nathan_intro": lambda d, m: [(.5, "pop", .8), (frac(m, 0, .3), "pop_hi", .8)],
    "v_pages": lambda d, m: [(.2 + (d * .7 - .2) * (i / 30) ** .7, "tick", .6) for i in range(30)]
    + [(d * .7, "hit", .8), (frac(m, 0, .55), "pop", .7)],
    "v_truth": lambda d, m: [(.4 + i * d * .15, "whoosh", .5) for i in range(4)] + [(.0, "stamp", .5)],
    "v_decision": lambda d, m: [(.3, "pop_lo", .6), (.42, "pop", .6), (.54, "pop_hi", .6),
                                (frac(m, 0, .45), "pop", .9), (.2, "pop", .5)],
    "v_dilemma": lambda d, m: [(0, "pop", .8)] + ([(M(m, 1), "hit", .8), (M(m, 1) + .8, "gavel", .9),
                                                   (frac(m, 1, .7), "pop_hi", .8)] if len(m) > 1 else []),
    "v_what": lambda d, m: [(0, "hit", .7), (.12, "pop", .6)],
    "v_lets_publish_nyt": lambda d, m: [(0, "boom", 1), (.9, "stamp", 1), (.95, "sparkle", .6)],
    "v_furious": lambda d, m: [(0, "boom", 1), (.3, "pop", .5)],
    "v_nixon": lambda d, m: [(frac(m, 0, .35), "pop", .9)],
    "v_court_nyt": lambda d, m: [(frac(m, 0, .6) - .02, "gavel", 1), (frac(m, 0, .6), "stamp", .9)],
    "v_but_then": lambda d, m: [(0, "scratch", .9), (.05, "glitch", .8), (.5, "glitch", .5)],
    "v_post": lambda d, m: [(.2, "whoosh", .6), (frac(m, 0, .5), "pop", .7), (frac(m, 0, .75), "stamp", 1)],
    "v_post_knows": lambda d, m: [(.2, "pop_lo", .7), (frac(m, 0, .5), "pop", .7)],
    "v_risk": lambda d, m: [(0, "pop", .8), (d * .4 - 1.2, "rev", .6), (d * .4, "stamp", 1), (d * .4, "boom", .7)],
    "v_noah_intro": lambda d, m: [(.5, "pop", .8), (.2, "pop_hi", .7)]
    + ([(M(m, 1), "pop", .7), (frac(m, 1, .5), "boom", .8), (frac(m, 1, .5), "sparkle", .5)] if len(m) > 1 else []),
    "v_wait": lambda d, m: [(0, "scratch", 1), (.05, "boom", .9), (.3, "pop", .6)],
    "v_q1": lambda d, m: [(0, "pop", .8)],
    "v_q2": lambda d, m: [(0, "pop_lo", .8)],
    "v_both_sides": lambda d, m: [(0, "pop", .6), (.25, "pop", .6), (frac(m, 0, .45), "ding", .4),
                                  (frac(m, 0, .55), "ding", .35), (frac(m, 0, .7), "pop_lo", .7),
                                  (frac(m, 0, .8), "pop_lo", .7)],
    "v_seq_game": lambda d, m: [(.1, "hit", .7)] + [(.8 + i * .2, "pop", .7) for i in range(4)],
    "v_chess": lambda d, m: [((k + .5) * d / 7 + .55, "tick", 1.0) for k in range(6)]
    + [((k + .5) * d / 7 + .6, "pop_lo", .4) for k in range(6)],
    "v_question": lambda d, m: [(0, "hit", .7)] + ([(M(m, 1) - 1.2, "rev", .5), (M(m, 1), "pop", .7),
                                                    (frac(m, 1, .6), "ding", .4)] if len(m) > 1 else []),
    "v_see_how": lambda d, m: [(0, "boom", .8), (.1, "sparkle", .5)],
    "v_tree": lambda d, m: [(M(m, i) + .3, ["pop", "pop_lo", "pop", "pop_lo"][i], .8) for i in range(min(4, len(m)))],
    "v_compare_np": lambda d, m: [(0, "whoosh", .5), (d * .5, "down", .4)],
    "v_compare_pres": lambda d, m: [(0, "whoosh", .5), (d * .5, "down", .4)],
    "v_two_courts": lambda d, m: [(frac(m, 0, .35), "hit", .7), (frac(m, 0, .6), "boom", .8)],
    "v_fifty": lambda d, m: [(.1 + i * .06, "tick", .7) for i in range(9)]
    + [(frac(m, 0, .5) + k * .13, "tick", .5) for k in range(17)] + [(frac(m, 0, .5) + 2.2, "ding", .7)],
    "v_solve": lambda d, m: [(0, "boom", .8)],
    "v_backward": lambda d, m: [(.3, "rev", .7), (d - .4, "hit", .6)],
    "v_bi_title": lambda d, m: [(0, "hit", .9), (frac(m, 0, .4), "pop", .6), (frac(m, 0, .45), "pop", .6),
                                (frac(m, 0, .5), "pop_hi", .6)],
    "v_pres_gain": lambda d, m: [(.3, "up", .8), (.9, "pop_lo", .7)],
    "v_sue_both": lambda d, m: [(0, "pop", .6), (frac(m, 0, .55), "gavel", 1), (frac(m, 0, .55), "stamp", .8),
                                (frac(m, 0, .75), "gavel", 1), (frac(m, 0, .75), "stamp", .8)],
    "v_np_compare": lambda d, m: [(frac(m, 0, .35), "up", .8), (frac(m, 0, .65), "pop_lo", .7)]
    + ([(M(m, 1) + .2, "stamp", 1), (M(m, 1) + .2, "boom", .6)] if len(m) > 1 else []),
    "v_equilibrium": lambda d, m: [(0, "riser", 0)] + [(1.2, "success", .8)],
    "v_real_story": lambda d, m: [(0, "boom", .9), (.4, "success", .8), (.5, "sparkle", .6)],
    "v_always": lambda d, m: [(0, "hit", .9), (.1, "pop", .5)],
    "v_three": lambda d, m: [(.3 + i * .25, "pop", .8) for i in range(3)],
    "v_sit1": lambda d, m: [(0, "boom", .8), (.3, "whoosh", .5)],
    "v_sit2": lambda d, m: [(0, "boom", .8), (.3, "whoosh", .5)],
    "v_sit3": lambda d, m: [(0, "boom", .8), (.3, "whoosh", .5)],
    "v_sit1_graph": lambda d, m: [(.5, "up", .7)] + ([(M(m, 1), "hit", .7)] if len(m) > 1 else []),
    "v_sit1_lesson": lambda d, m: [(frac(m, 0, .3), "ding", .6), (frac(m, 0, .65), "buzzer", .7)],
    "v_small_reward": lambda d, m: [(.3, "down", .8)] + ([(M(m, 1), "hit", .6)] if len(m) > 1 else []),
    "v_sit2_graph": lambda d, m: [(.2, "down", .7), (1.2, "pop", .6)],
    "v_big_small": lambda d, m: [(.4, "ding", .6), (frac(m, 0, .55), "pop_lo", .7)],
    "v_costs": lambda d, m: [(.3, "hit", .7)] + ([(M(m, 1), "up", .6), (frac(m, 1, .5), "pop", .6)] if len(m) > 1 else []),
    "v_not_worth": lambda d, m: [(.5, "buzzer", .8)],
    "v_freely": lambda d, m: [(k * .25, "whoosh", .25) for k in range(6)] + [(.3, "boom", .7), (.35, "sparkle", .5)],
    "v_dialogue": lambda d, m: [(M(m, k), "pop", .7) for k in range(len(m))],
    "v_verdict": lambda d, m: [(0, "pop", .7), (frac(m, 0, .25), "whoosh", .5), (frac(m, 0, .45), "gavel", 1),
                               (frac(m, 0, .75), "stamp", 1), (frac(m, 0, .75), "boom", .8)],
    "v_press_won": lambda d, m: [(0, "boom", 1), (.05, "sparkle", .8), (.6, "sparkle", .6), (1.2, "success", .7)],
    "v_lesson": lambda d, m: [(0, "hit", .6), (frac(m, 0, .7), "scratch", .6)]
    + ([(M(m, 1) + .2, "stamp", 1), (M(m, 1) + .2, "boom", .7)] if len(m) > 1 else []),
    "v_range": lambda d, m: [(0, "hit", .6)] + ([(M(m, 1), "whoosh", .5), (frac(m, 1, .5), "up", .7),
                                                 (m[-1][0] + m[-1][1] + .4, "boom", 1),
                                                 (m[-1][0] + m[-1][1] + .45, "success", .8)] if len(m) > 1 else []),
}


def _h(m, i): return len(m) > i


CUES.update({
    "v_nathan_intro": lambda d, m: [(i * .07, "tick", .8) for i in range(10)] + [(.8, "boom", 1)]
    + ([(M(m, 1), "pop", .8), (frac(m, 1, .2), "pop_hi", .8)] if _h(m, 1) else []),
    "v_dilemma": lambda d, m: [(0, "pop", .8)]
    + ([(M(m, 1), "hit", .8), (M(m, 1) + .8, "gavel", .9), (frac(m, 1, .6), "pop_hi", .8)] if _h(m, 1) else [])
    + ([(M(m, 2), "hit", .9), (M(m, 2) + .05, "pop", .6)] if _h(m, 2) else []),
    "v_furious": lambda d, m: [(0, "boom", 1), (.3, "pop", .5)] + ([(M(m, 1), "pop", .9)] if _h(m, 1) else []),
    "v_post": lambda d, m: [(.2, "whoosh", .6), (frac(m, 0, .4), "pop", .7), (frac(m, 0, .7), "stamp", 1)]
    + ([(M(m, 1), "pop_lo", .8)] if _h(m, 1) else []),
    "v_questions": lambda d, m: [(0, "pop", .8)] + ([(M(m, 1), "pop_lo", .8)] if _h(m, 1) else []),
    "v_chess": lambda d, m: [(.1, "hit", .7)] + [((k + .5) * d / 7 + .55, "tick", 1.0) for k in range(6)]
    + [((k + .5) * d / 7 + .6, "pop_lo", .4) for k in range(6)],
    "v_compare_np": lambda d, m: [(0, "whoosh", .5)] + ([(M(m, 1), "whoosh_big", .6), (M(m, 1) + .1, "pop", .6)]
                                                       if _h(m, 1) else []),
    "v_solve_tree": lambda d, m: [(0, "boom", .8)] + ([(M(m, 1) + .2, "rev", .7)] if _h(m, 1) else [])
    + ([(M(m, 2), "hit", .9), (frac(m, 2, .3), "pop", .6), (frac(m, 2, .35), "pop", .6),
        (frac(m, 2, .4), "pop_hi", .6)] if _h(m, 2) else []),
    "v_equilibrium": lambda d, m: [(1.2, "success", .7)] + ([(M(m, 1), "boom", .9), (M(m, 1) + .1, "success", .8),
                                                              (M(m, 1) + .2, "sparkle", .6)] if _h(m, 1) else []),
    "v_always": lambda d, m: [(0, "hit", .9), (.1, "pop", .5)]
    + ([(M(m, 1) + .3 + i * .25, "pop", .8) for i in range(3)] if _h(m, 1) else []),
})


def sfx_track(total, scenes):
    N = int(total * SR) + SR
    buf = np.zeros((N, 2), np.float32)
    for k, s in enumerate(scenes):
        if k:   # transition entre plans
            add(buf, s["start"] - .25, whoosh(.45, 500 + 300 * (k % 3), 5000), .35, pan=(-.4 if k % 2 else .4))
        f = CUES.get(s["name"])
        if not f:
            continue
        d = s["end"] - s["start"]
        for t, kind, g in f(d, s["marks"]):
            if kind == "riser":
                continue
            snd = BANK[kind]()
            add(buf, s["start"] + t, snd, g, pan=float(RNG.uniform(-.25, .25)))
            if kind in ("boom", "stamp") and t > 1.2:   # montée avant les gros impacts
                r = riser(1.1)
                add(buf, s["start"] + t - 1.1, r, .25)
    return buf


def plan_sections(scenes, total, tl=None):
    st = {s["name"]: s["start"] for s in scenes}
    t3 = next(l["start"] for l in tl if l["text"].startswith("We tested")) - .3
    q = lambda x: round(x / BEAT) * BEAT
    seq = [(0, "tense", 0), (st["v_pages"], "tense", 1), (st["v_lets_publish_nyt"], "tense", 2),
           (st["v_but_then"], "tense", -1), (st["v_but_then"] + 2 * BEAT, "tense", 2),
           (st["v_wait"], "light", -1), (st["v_questions"], "light", 1), (st["v_see_how"], "light", 2),
           (st["v_solve_tree"], "build", 2), (st["v_equilibrium"], "build", 3), (st["v_always"], "light", -1),
           (t3, "light", 2), (st["v_dialogue"], "warm", 1), (st["v_press_won"], "warm", 3)]
    return [(q(t), mood, e) if i else (0.0, mood, e) for i, (t, mood, e) in enumerate(seq)]


def write_wav(path, a):
    a = np.clip(a, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def main():
    tl, scenes, total, _ = build2.build_timeline(310)
    os.makedirs(WORK, exist_ok=True)
    mus = music(total, plan_sections(scenes, total, tl))
    sfx = sfx_track(total, scenes)
    n = int(total * SR)
    mus, sfx = mus[:n], sfx[:n]
    mus = mus / (np.abs(mus).max() + 1e-9) * .72
    sfx = sfx / (np.abs(sfx).max() + 1e-9) * .9
    # ducking : la musique s'efface un peu sous les gros bruitages
    env = np.convolve(np.abs(sfx).max(1), np.ones(2205) / 2205, mode="same")
    duck = 1 - .45 * np.clip(env / .25, 0, 1)
    fade = np.ones(n, np.float32); fade[:int(.5 * SR)] = np.linspace(0, 1, int(.5 * SR))
    fade[-int(2.5 * SR):] = np.linspace(1, 0, int(2.5 * SR))
    mus = mus * (duck * fade)[:, None]
    mix = np.tanh((mus + sfx * fade[:, None]) * 1.1)
    mix = mix / np.abs(mix).max() * .89
    out = {}
    for name, a in (("musique", mus), ("bruitages", sfx), ("mix", mix)):
        p = os.path.join(HERE, f"audio_{name}.wav"); write_wav(p, a); out[name] = p
    video = os.path.join(HERE, "pentagon_papers_v2.mp4")
    final = os.path.join(HERE, "pentagon_papers_final.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-i", out["mix"], "-map", "0:v", "-map",
                    "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
                    final], check=True)
    print("OK ->", final)


if __name__ == "__main__":
    main()
