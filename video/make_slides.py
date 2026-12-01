# -*- coding: utf-8 -*-
"""Planche de tous les plans (une image par plan, état final de l'animation) -> PDF pour présentation."""
import os, sys, textwrap
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "slides")
os.makedirs(OUT, exist_ok=True)
F = lambda n, s: ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{n}.otf", s)
NAMES = {"celia": "Célia", "nathan": "Nathan", "matteo": "Matteo", "noah": "Noah"}


def ts(x): return f"{int(x // 60)}:{int(x % 60):02d}"


tl, scenes, total, wps = build2.build_timeline(315)
build2.draw_subs = lambda im, T: None          # images sans sous-titres (le texte est en légende)
build2.init_worker(dict(tl=tl, scenes=scenes, total=total))
items = []
for k, s in enumerate(scenes, 1):
    last_s, last_d = s["marks"][-1]
    T = s["start"] + last_s + last_d * .85
    if s["name"] == "v_range":
        T = s["start"] + last_s + last_d * .95
    T = min(T, s["end"] - .05)
    im = build2.render_frame(int(T * build2.FPS))
    p = os.path.join(OUT, f"plan_{k:02d}.jpg"); im.save(p, quality=88)
    lines = [tl[i] for i in s["lines"]]
    who = " / ".join(dict.fromkeys(NAMES[l["who"]] for l in lines))
    items.append(dict(img=p, n=k, t0=s["start"], t1=s["end"], who=who, text=" ".join(l["text"] for l in lines)))
# carton de fin en plan bonus
im = build2.render_frame(int((total - .5) * build2.FPS))
p = os.path.join(OUT, f"plan_{len(scenes) + 1:02d}.jpg"); im.save(p, quality=88)
items.append(dict(img=p, n=len(scenes) + 1, t0=total - 3.5, t1=total, who="—", text="End card"))

# ---- PDF : A4 paysage, 4 plans par page
PW, PH, M = 3508, 2480, 120
pages = []
cover = Image.new("RGB", (PW, PH), (13, 16, 22)); d = ImageDraw.Draw(cover)
d.text((PW / 2, 900), "THE PENTAGON PAPERS", font=F("Black", 210), fill=(243, 239, 230), anchor="mm")
d.text((PW / 2, 1120), "a game theory story — storyboard", font=F("Bold", 110), fill=(244, 185, 66), anchor="mm")
d.text((PW / 2, 1400), f"{len(items)} shots · {ts(total)} · Célia, Nathan, Matteo, Noah", font=F("Medium", 70),
       fill=(170, 176, 190), anchor="mm")
hero = Image.open(os.path.join(OUT, items[-1]["img"])).resize((1400, 788))
cover.paste(hero, ((PW - 1400) // 2, 1560)); pages.append(cover)
# un plan par page, image en grand
iw = PW - 2 * M; ih = int(iw * 9 / 16)
for it in items:
    pg = Image.new("RGB", (PW, PH), (246, 244, 239)); d = ImageDraw.Draw(pg)
    y = 70
    im = Image.open(it["img"]).resize((iw, ih), Image.LANCZOS)
    pg.paste(Image.new("RGB", (iw, ih), (200, 196, 188)), (M + 12, y + 14)); pg.paste(im, (M, y))
    ty = y + ih + 80
    d.rounded_rectangle([M, ty - 45, M + 190, ty + 45], radius=45, fill=(244, 185, 66))
    d.text((M + 95, ty), f"{it['n']:02d}", font=F("Black", 66), fill=(13, 16, 22), anchor="mm")
    d.text((M + 230, ty), f"{ts(it['t0'])}–{ts(it['t1'])}   ·   {it['who']}", font=F("Bold", 64),
           fill=(30, 30, 36), anchor="lm")
    d.text((PW - M, ty), f"{it['n']} / {len(items)}", font=F("Medium", 48), fill=(120, 120, 130), anchor="rm")
    for k, l in enumerate(textwrap.wrap(it["text"], 120)[:3]):
        d.text((M, ty + 100 + k * 64), l, font=F("Regular", 50), fill=(60, 60, 70), anchor="lm")
    pages.append(pg)
pdf = os.path.join(HERE, "storyboard_pentagon_papers.pdf")
pages[0].save(pdf, save_all=True, append_images=pages[1:], resolution=300)
print(len(items), "plans ->", pdf)
