#!/usr/bin/env python3
"""Bang Taf Motorsport - "Tips musim hujan & banjir" video (no voiceover).

Reuses the engine in make_video.py and swaps in new content, icons, a rain overlay and
rain/thunder ambience.

Usage: python3 make_video_hujan.py <logo-image> <car-photo> <output.mp4>
"""
import math
import random
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import make_video as m
from make_video import GOLD, RED, WHITE, GREEN

BLUE = (90, 170, 255)

# ---------------------------------------------------------------- content
m.TEXT.update(
    header="TIPS MUSIM HUJAN",
    hook1="HUJAN LEBAT?", hook2="JALAN BANJIR?", hook_pill="5 TIPS WAJIB TAHU",
    save_p1="NANTI TAK LUPA", save_p2="SHARE DENGAN FAMILY",
    ready_title="INGAT 5 NI!", ready_pill="SAMPAI DENGAN SELAMAT",
    cta_pill="KERETA ADA MASALAH LEPAS HUJAN?",
    cta_note="Share dengan kawan yang suka redah banjir",
)
m.ITEMS[:] = [
    dict(num="01", name="JANGAN REDAH", icon="flood",
         pills=(("AIR > SEPARUH TAYAR = PATAH BALIK", RED), ("JANGAN IKUT KERETA BESAR", WHITE)),
         tip="AIR MASUK ENJIN BOLEH ROSAK TERUS (HYDROLOCK)",
         caps=("Satu, *jangan redah* air dalam.", "Air lebih *separuh tayar?* Patah balik.",
               "Jangan ikut kereta besar depan.", "Air masuk enjin boleh *hydrolock.*")),
    dict(num="02", name="KALAU TERPAKSA", icon="gauge",
         pills=(("GEAR RENDAH, PERLAHAN & STABIL", GOLD), ("JANGAN BERHENTI TENGAH AIR", WHITE)),
         tip="LEPAS KELUAR AIR, TEKAN BREK SIKIT-SIKIT UNTUK KERINGKAN",
         caps=("Dua, kalau *terpaksa* redah.", "Gear rendah, jalan *perlahan & stabil.*",
               "Jangan berhenti tengah air.", "Lepas keluar, *tekan brek* sikit-sikit.")),
    dict(num="03", name="ENJIN MATI?", icon="nostart",
         pills=(("JANGAN START SEMULA!", RED), ("TOLAK KE TEMPAT SELAMAT", WHITE)),
         tip="TERUS CALL MEKANIK ATAU TOW TRUCK",
         caps=("Tiga, enjin *mati* dalam air?", "*Jangan start* semula!", "Tolak ke tempat selamat.",
               "Terus call *mekanik* atau tow.")),
    dict(num="04", name="TAYAR", icon="tyre",
         pills=(("BUNGA TAYAR > 1.6 MM", GOLD), ("TAYAR BOTAK = MUDAH TERGELINCIR", WHITE)),
         tip="PERLAHAN & JARAK LEBIH JAUH DARI KERETA DEPAN",
         caps=("Empat, check *tayar.*", "Bunga tayar jangan bawah *1.6mm.*", "Tayar botak senang *tergelincir.*",
               "Perlahan, *jarak jauh* sikit dari kereta depan.")),
    dict(num="05", name="LAMPU & WIPER", icon="light",
         pills=(("BUKA LAMPU UTAMA", GOLD), ("WIPER JELAS, TAK MELELEH", WHITE)),
         tip="HAZARD UNTUK KECEMASAN JE, BUKAN MASA BERJALAN",
         caps=("Lima, *lampu* dan *wiper.*", "Hujan lebat? Buka *lampu utama.*", "Jangan bawa dengan *hazard.*",
               "Hazard untuk *kecemasan* je.")),
]
m.CHECKLIST = ("JANGAN REDAH AIR DALAM", "GEAR RENDAH & PERLAHAN", "ENJIN MATI? JANGAN START",
               "TAYAR CUKUP BUNGA", "LAMPU UTAMA, BUKAN HAZARD")
m.DEFAULT_LINES = {
    "hook": ((0.0, "Musim *tengkujuh* dah sampai."), (1.9, "Ni *5 tips* jaga kereta & diri kau.")),
    "save": ((0.0, "*Save* video ni,"), (1.3, "share dengan family.")),
    "ready": ((0.0, "Ingat *5 benda* ni."), (1.2, "Nyawa kau lagi penting dari kereta."),
              (4.6, "*Sampai* dengan selamat.")),
    "cta": ((0.0, "Kereta ada masalah lepas hujan?"), (2.6, "Singgah *Bang Taf Motorsport.*"),
            (4.6, "*Like,* komen, *follow!*")),
}
# no voiceover: give viewers time to read every line
m.SCENE_DURS.update(hook=4.0, save=2.8, ready=7.0, cta=7.0)
m.ITEM_DUR = 7.6
m.ITEM_TIMES = (0.0, 1.7, 3.5, 5.3)
m.VO_DIR = None
m.CRF = "24"  # rain overlay is costly to encode; keep the file small
m.SCENES.clear()
m.TOTAL = m.build_timeline()


# ---------------------------------------------------------------- new icons
def icon_flood(sz=420):
    S = sz * 2
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(img).ellipse((0, 0, S - 1, S - 1), fill=(28, 30, 36, 255))
    car = m.icon_car(sz - 170, glow=BLUE)
    car2 = car.resize((car.width * 2, car.height * 2), Image.LANCZOS)
    img.alpha_composite(car2, ((S - car2.width) // 2, int(S * 0.47) - car2.height // 2))
    water = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(water)
    top = S * 0.56
    pts = [(0, S)]
    for i in range(0, 41):
        x = S * i / 40
        pts.append((x, top + math.sin(i / 40 * math.pi * 6) * S * 0.022))
    pts.append((S, S))
    d.polygon(pts, fill=(40, 120, 220, 215))
    d.line(pts[1:-1], fill=(170, 215, 255, 255), width=10)
    img.alpha_composite(water)
    d2 = ImageDraw.Draw(img)  # depth marker
    d2.line((S * 0.86, S * 0.26, S * 0.86, S * 0.74), fill=RED, width=12)
    for k in range(5):
        y = S * 0.26 + k * S * 0.12
        d2.line((S * 0.81, y, S * 0.86, y), fill=RED, width=8)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, S - 1, S - 1), fill=255)
    img.putalpha(Image.fromarray(np.minimum(np.array(img.getchannel("A")), np.array(mask))))
    ImageDraw.Draw(img).ellipse((6, 6, S - 7, S - 7), outline=BLUE + (255,), width=14)
    return m._finish(img, sz, glow=BLUE)


def icon_gauge(sz=420):
    img, d = m._canvas(sz)
    S = sz * 2
    c = S / 2
    r = S * 0.45
    d.ellipse((c - r, c - r, c + r, c + r), fill=(30, 30, 34))
    d.arc((c - r * 0.85, c - r * 0.85, c + r * 0.85, c + r * 0.85), 135, 405, fill=(70, 70, 76), width=int(S * 0.05))
    d.arc((c - r * 0.85, c - r * 0.85, c + r * 0.85, c + r * 0.85), 135, 200, fill=GREEN, width=int(S * 0.05))
    for k in range(11):
        a = math.radians(135 + k * 27)
        d.line((c + r * 0.62 * math.cos(a), c + r * 0.62 * math.sin(a), c + r * 0.72 * math.cos(a),
                c + r * 0.72 * math.sin(a)), fill=WHITE, width=10)
    a = math.radians(170)
    d.line((c, c, c + r * 0.6 * math.cos(a), c + r * 0.6 * math.sin(a)), fill=GOLD, width=int(S * 0.03))
    d.ellipse((c - S * 0.05, c - S * 0.05, c + S * 0.05, c + S * 0.05), fill=GOLD)
    f = m.font("blackit", int(S * 0.13))
    d.text((c, c + r * 0.45), "SLOW", font=f, fill=GREEN, anchor="mm")
    return m._finish(img, sz)


def icon_nostart(sz=420):
    img, d = m._canvas(sz)
    S = sz * 2
    c = S / 2
    # engine start button with power symbol
    r = S * 0.33
    d.ellipse((c - r, c - r, c + r, c + r), fill=(200, 200, 206))
    r2 = r * 0.86
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(25, 25, 28))
    pr = r2 * 0.55
    w0 = int(S * 0.035)
    d.arc((c - pr, c - pr, c + pr, c + pr), -55, 235, fill=GREEN, width=w0)
    d.line((c, c - pr * 1.15, c, c - pr * 0.15), fill=GREEN, width=w0)
    # red prohibition ring
    R = S * 0.46
    w = int(S * 0.07)
    d.ellipse((c - R, c - R, c + R, c + R), outline=RED, width=w)
    a = math.radians(45)
    d.line((c - R * 0.95 * math.cos(a), c - R * 0.95 * math.sin(a), c + R * 0.95 * math.cos(a),
            c + R * 0.95 * math.sin(a)), fill=RED, width=w)
    return m._finish(img, sz, glow=RED)


# ---------------------------------------------------------------- rain overlay
RAIN = None


def make_rain():
    rnd = random.Random(11)
    layer = Image.new("RGBA", (m.W + 400, m.H * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(520):
        x = rnd.randint(0, m.W + 400)
        y = rnd.randint(0, m.H * 2)
        ln = rnd.randint(40, 120)
        a = rnd.randint(25, 70)
        d.line((x, y, x - ln * 0.25, y + ln), fill=(180, 210, 255, a), width=rnd.choice((2, 2, 3)))
    return layer


def rain_overlay(c, t):
    off = int((t * 1900) % m.H)
    dx = int((t * 475) % 400)
    c.alpha_composite(RAIN.crop((dx, m.H - off, dx + m.W, 2 * m.H - off)))


m.OVERLAY = rain_overlay

_orig_init = m.init_worker


def init_worker(logo_path, car_path):
    global RAIN
    _orig_init(logo_path, car_path)
    m.SPR["flood"] = icon_flood()
    m.SPR["gauge"] = icon_gauge()
    m.SPR["nostart"] = icon_nostart()
    RAIN = make_rain()


m.init_worker = init_worker

# ---------------------------------------------------------------- rain + thunder ambience
_orig_audio = m.make_audio


def make_audio(path_music, path_sfx):
    _orig_audio(path_music, path_sfx)
    with wave.open(path_sfx) as wf:
        sr = wf.getframerate()
        data = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).reshape(-1, 2).astype(np.float64) / 32767
    n = len(data)
    rng = np.random.default_rng(5)
    # rain: two decorrelated filtered noise channels
    rain = rng.standard_normal((n, 2))
    k = np.ones(6) / 6
    for ch in range(2):
        r = rain[:, ch]
        rain[:, ch] = r - np.convolve(r, np.ones(40) / 40, mode="same")  # high-pass
        rain[:, ch] = np.convolve(rain[:, ch], k, mode="same")  # soften
    env = np.ones(n)
    fi = int(1.5 * sr)
    env[:fi] = np.linspace(0, 1, fi)
    env[-int(2 * sr):] = np.linspace(1, 0, int(2 * sr))
    rain *= (env * 0.06)[:, None]

    def thunder(t0, dur=3.0, g=0.5):
        ln = int(dur * sr)
        nz = rng.standard_normal(ln)
        lp = np.convolve(nz, np.ones(300) / 300, mode="same")
        lp = np.convolve(lp, np.ones(300) / 300, mode="same")
        tt = np.arange(ln) / sr
        env_t = (1 - np.exp(-tt * 12)) * np.exp(-tt * 1.4) * (1 + 0.6 * np.sin(tt * 7))
        sig = lp / (np.abs(lp).max() + 1e-9) * env_t * g
        i = int(t0 * sr)
        j = min(n, i + ln)
        rain[i:j] += sig[: j - i, None]

    hook_st = m.SCENES[1][1]
    thunder(hook_st + 0.05, 3.2, 0.55)
    thunder(m.SCENES[-3][1] + 0.2, 2.5, 0.3)  # ready scene
    out = np.clip(data + rain, -1, 1)
    with wave.open(path_sfx, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((out * 32767).astype(np.int16).tobytes())


m.make_audio = make_audio

if __name__ == "__main__":
    m.main()
