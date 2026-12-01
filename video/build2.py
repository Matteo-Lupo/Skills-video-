# -*- coding: utf-8 -*-
"""Version 2 : plans animés seuls (pas de son, pas de sous-titres).
python3 build2.py [--preview T...] [--target 310]"""
import os, sys, bisect, subprocess, argparse
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gfx import *
from PIL import ImageDraw
from characters import character
import scenes2 as SC
from script_v2 import LINES
from build import camera, post   # caméra virtuelle + vignette/grain

FPS = 25
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.get("WORK", os.path.join(HERE, "build"))
GAP, BREATH, MIN_DUR = 0.25, 0.25, 1.2


# temps de lecture : durée minimale d'un plan (s) + petite pause en fin de plan
MIN_SCENE, READ_HOLD = 3.2, 0.3
MIN_SCENE_BY = {"v_sit1": 4.5, "v_sit2": 4.5, "v_sit3": 4.5, "v_questions": 7.5, "v_dilemma": 8.0,
                "v_both_sides": 5.0, "v_wait": 2.8, "v_but_then": 3.0, "v_press_won": 3.5, "v_lesson": 5.0,
                "v_sit1_lesson": 4.8, "v_always": 6.0}


def estimate(wps):
    t, tl = 0.4, []
    sc_name, sc_start = None, 0.0
    for i, ln in enumerate(LINES):
        if ln["scene"]:
            sc_name, sc_start = ln["scene"], (t if i else 0.0)
        dur = max(MIN_DUR, len(ln["text"].split()) / wps + BREATH)
        tl.append(dict(start=t, dur=dur, **ln))
        t += dur + GAP + ln["pause"]
        last_of_scene = i + 1 == len(LINES) or LINES[i + 1]["scene"]
        if last_of_scene:
            t += READ_HOLD
            need = MIN_SCENE_BY.get(sc_name, MIN_SCENE)
            if t - sc_start < need:
                t = sc_start + need
    return tl, t + 0.3


def build_timeline(target):
    lo, hi = 1.5, 5.0          # débit de parole (mots/s) ajusté pour tomber sur la durée cible
    for _ in range(40):
        mid = (lo + hi) / 2
        if estimate(mid)[1] > target: lo = mid
        else: hi = mid
    tl, total = estimate(hi)
    scenes = []
    for i, ln in enumerate(tl):
        if ln["scene"]:
            scenes.append(dict(name=ln["scene"], start=0.0 if i == 0 else ln["start"] - 0.15, lines=[i]))
        else:
            scenes[-1]["lines"].append(i)
    for k, s in enumerate(scenes):
        s["end"] = scenes[k + 1]["start"] if k + 1 < len(scenes) else total
        s["marks"] = [(tl[i]["start"] - s["start"], tl[i]["dur"]) for i in s["lines"]]
    return tl, scenes, total, hi


G = {}


def sub_chunks(tl, maxc=44):
    out = []
    for ln in tl:
        words, chunks, cur = ln["text"].split(), [], []
        for w in words:
            if cur and len(" ".join(cur + [w])) > maxc:
                chunks.append(cur); cur = []
            cur.append(w)
        if cur:
            chunks.append(cur)
        # dernier morceau trop court : on rééquilibre
        if len(chunks) > 1 and len(chunks[-1]) <= 2 and len(" ".join(chunks[-2] + chunks[-1])) <= 50:
            last = chunks.pop()
            chunks[-1] += last
        wts = [max(18, len(" ".join(c))) for c in chunks]
        t = ln["start"]
        for c, wt in zip(chunks, wts):
            d = ln["dur"] * wt / sum(wts)
            out.append(dict(start=t, end=t + d, text=" ".join(c)))
            t += d
        out[-1]["end"] = ln["start"] + ln["dur"] + .25
    for a, b in zip(out, out[1:]):      # on garde le sous-titre affiché jusqu'au suivant (si proche)
        if b["start"] - a["end"] < 1.0:
            a["end"] = b["start"]
    return out


def draw_subs(im, T):
    i = bisect.bisect_right(G["cstarts"], T) - 1
    if i < 0:
        return
    c = G["chunks"][i]
    if T > c["end"]:
        return
    d = ImageDraw.Draw(im, "RGBA")
    f = font("bold", 20)          # 40 px
    w = f.getlength(c["text"])
    a = min(1, (T - c["start"]) / .08)
    y = 1018
    d.rounded_rectangle([960 - w / 2 - 26, y - 34, 960 + w / 2 + 26, y + 34], radius=14,
                        fill=(0, 0, 0, int(175 * a)))
    d.text((960, y), c["text"], font=f, fill=(243, 239, 230, int(255 * a)), anchor="mm")


def init_worker(data):
    G.update(data)
    G["sstarts"] = [s["start"] for s in G["scenes"]]
    G["lstarts"] = [l["start"] for l in G["tl"]]
    G["chunks"] = sub_chunks(G["tl"])
    G["cstarts"] = [c["start"] for c in G["chunks"]]


def render_frame(fi):
    T = fi / FPS
    scs = G["scenes"]
    k = max(0, bisect.bisect_right(G["sstarts"], T) - 1)
    s = scs[k]
    fn, bg = SC.SCENES[s["name"]]
    r = R(bg)
    # qui parle maintenant ?
    li = max(0, bisect.bisect_right(G["lstarts"], T) - 1)
    ln = G["tl"][li]
    talking = {}
    if ln["start"] <= T <= ln["start"] + ln["dur"]:
        talking[ln["who"]] = min(1, (T - ln["start"]) / .1, (ln["start"] + ln["dur"] - T) / .1)
    r.ctx = dict(T=T, talk=talking)
    t = T - s["start"]
    fn(r, t, s["end"] - s["start"], s["marks"])
    # personnage qui parle, en médaillon en bas à droite
    last = G["tl"][-1]
    if s["name"] not in SC.NOCHAR and T < last["start"] + last["dur"] + .4:
        who = ln["who"]
        first = li == 0 or G["tl"][li - 1]["who"] != who
        ent = eout(prog(T, ln["start"] - .35, ln["start"] - .05)) if first else 1
        x, y = 1745, 1080 + 5 + (1 - ent) * 300
        r.d.ellipse([(x - 190) * S, (y - 330) * S, (x + 190) * S, (y + 50) * S], fill=R.C((255, 255, 255), .07))
        character(r, who, x, y, .58, T, talking.get(who, 0), ln["mood"] or "neutral")
    if k > 0 and t < 0.12:
        r.cam["flash"] = max(r.cam["flash"], 0.2 * (1 - t / 0.12))
    r.cam["_f"] = fi
    im = post(camera(r.im, r.cam), r.cam)
    draw_subs(im, T)
    return im


def render_range(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "20", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for fi in range(a, b):
        p.stdin.write(render_frame(fi).tobytes())
    p.stdin.close(); p.wait()
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", nargs="*", type=float)
    ap.add_argument("--target", type=float, default=310.0)
    ap.add_argument("--out", default=os.path.join(HERE, "pentagon_papers_v2.mp4"))
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    args = ap.parse_args()
    os.makedirs(WORK, exist_ok=True)
    tl, scenes, total, wps = build_timeline(args.target)
    data = dict(tl=tl, scenes=scenes, total=total)
    print(f"Durée : {total:.1f} s · {len(scenes)} plans · débit {wps * 60:.0f} mots/min")
    with open(os.path.join(HERE, "TIMING_V2.md"), "w") as f:
        f.write("# Timing v2 — qui parle et quand\n\n"
                f"Durée {int(total // 60)}:{total % 60:04.1f} · débit visé ≈ {wps * 60:.0f} mots/min\n\n"
                "| Début | Fin | Qui | Plan | Réplique |\n|---|---|---|---|---|\n")
        for ln in tl:
            e = ln["start"] + ln["dur"]
            f.write(f"| {int(ln['start'] // 60)}:{ln['start'] % 60:04.1f} | {int(e // 60)}:{e % 60:04.1f} | "
                    f"{ln['who'].capitalize()} | {ln['scene'] or '↳'} | {ln['text']} |\n")
    if args.preview is not None:
        init_worker(data)
        d = os.path.join(WORK, "preview2"); os.makedirs(d, exist_ok=True)
        pts = args.preview or [s["start"] + min(2.0, (s["end"] - s["start"]) * .6) for s in scenes]
        for T in pts:
            render_frame(int(T * FPS)).save(os.path.join(d, f"f_{T:07.2f}.jpg"), quality=85)
        return
    nf = int(total * FPS)
    n = args.jobs * 3
    bounds = [nf * i // n for i in range(n + 1)]
    parts = [(bounds[i], bounds[i + 1], os.path.join(WORK, f"v2part{i:03d}.mp4")) for i in range(n)]
    with Pool(args.jobs, initializer=init_worker, initargs=(data,)) as pool:
        for i, _ in enumerate(pool.imap(render_range, parts)):
            print(f"  segment {i + 1}/{n}", flush=True)
    lst = os.path.join(WORK, "v2parts.txt")
    with open(lst, "w") as f:
        for _, _, p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-c:v", "copy", "-movflags", "+faststart", args.out], check=True)
    print("OK ->", args.out)


if __name__ == "__main__":
    main()
