"""Cover 1080x1920: cover.py geely.json ASSETS_DIR - COVER.png"""
import sys
from pathlib import Path
src = (Path(__file__).parent/"build.py").read_text().split("def render(a):")[0]
exec(compile(src, str(Path(__file__).parent/"build.py"), "exec"))
fr = BG.copy(); l = logo(430); fr.paste(l, (325, 250), l)
paste(fr, label("PROTON X30", F(800, 128), WHITE), 540, 580); paste(fr, label("GEELY KE PROTON?", fit("GEELY KE PROTON?", 800, 110, 880), NAVY, YEL, 40, 20, 24), 540, 745)
g = gfx.D(); gfx.car(g, 130, 470, 1.06, (30, 58, 116), WHITE, plat=(YEL, 1), eng=dict(c=gfx.CY, s=1))
im = g.im.resize((PW, PH), Image.LANCZOS); m = Image.new("L", (PW, PH)); m.paste(PMASK); fr.paste(im.crop((0, 60, PW, 560)), (40, 860), rrect((PW, 500), 34, (255,)*4).getchannel("A"))
e = rrect((PW, 500), 34, (0, 0, 0, 0), YEL, 7); fr.paste(e, (40, 860), e)
st = sticker("think", 470); fr.paste(st, (70, 1550-st.height), st)
t = label("JAWAPAN JUJUR", F(800, 54), WHITE, RED, 30, 16, 20); paste(fr, t, 775, 1445, 1, 3); fr.save(OUT)
