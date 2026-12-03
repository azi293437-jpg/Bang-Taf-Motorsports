# Edit decision list for the Ustazah Faridah delivery testimonial.
# Times are SOURCE seconds in IMG_0985.MOV. Subtitles are verbatim (Bahasa Melayu)
# from the transcript; speaker: "C" = customer, "B" = Bang Taf (interviewer).
# framing: wide | L (customer side) | R (Bang Taf side) | C (both, tighter)

SEGMENTS = [
    # --- HOOK
    dict(src=(133.06, 135.62), frame="L", chapter=None,
         subs=[("C", 133.10, 135.60, "Sebab saya pun tak sangka saya boleh beli sebenarnya.")],
         hook=True),
    # --- INTRO
    dict(src=(5.58, 10.15), frame="wide",
         subs=[("B", 5.60, 7.25, "Hari ni bersama dengan saya, Bang Taf,"),
               ("B", 7.25, 10.15, "bersama dengan Ustazah Faridah kita.")],
         lower=[("B", 6.9, 9.0), ("C", 8.9, None)], vehicle_chip=True),
    # --- HOW SHE MET BANG TAF
    dict(src=(26.80, 28.95), frame="R", chapter=("user", "KENAL BANG TAF"),
         subs=[("B", 26.85, 28.95, "Macam mana boleh kenal Bang Taf ni?")]),
    dict(src=(35.12, 40.10), frame="L",
         subs=[("C", 35.15, 37.05, "Saya melalui bos saya lah."),
               ("B", 37.15, 38.60, "Melalui bos? Okay."),
               ("C", 38.60, 40.10, "Dia tolong rekomenkan.")],
         highlight=(38.70, 40.10, "“Dia tolong rekomenkan”", "user")),
    dict(src=(58.85, 60.80), frame="wide",
         subs=[("C", 58.88, 60.80, "Saya pun mula-mula ingat tak nak ambil lagi.")]),
    dict(src=(61.92, 65.25), frame="L",
         subs=[("C", 61.95, 65.25, "Lepas tu bila jumpa dengan Abang Taf ni,")]),
    dict(src=(67.20, 69.95), frame="L",
         subs=[("C", 67.20, 69.95, "tiba-tiba macam mungkinlah dah boleh beli kot.")]),
    # --- LOAN
    dict(src=(72.00, 75.35), frame="wide", chapter=("doc", "PINJAMAN"),
         subs=[("B", 72.00, 74.30, "Dia ada banyak kan, ada drama sikit."),
               ("C", 74.30, 75.35, "Ada lah drama-drama.")]),
    dict(src=(77.42, 80.40), frame="C",
         subs=[("B", 77.45, 79.40, "Deal ke deal, lulus ke lulus?"),
               ("C", 79.80, 80.40, "Lulus.")],
         stamp=(79.86, "LULUS!")),
    # --- EXPERIENCE
    dict(src=(86.05, 90.45), frame="wide", chapter=("bolt", "PENGALAMAN"),
         subs=[("B", 86.08, 88.34, "Pengalaman daripada A sampai Z?"),
               ("B", 88.34, 90.45, "Sampai ke hari ni dapat kunci kereta?")]),
    dict(src=(93.05, 96.05), frame="L",
         subs=[("C", 93.10, 94.50, "Bagi saya, cepat lah."),
               ("C", 94.75, 96.05, "Saya pun terkejut.")]),
    dict(src=(107.48, 109.10), frame="L",
         subs=[("C", 107.50, 109.10, "Tapi proses dia memang cepat lah.")],
         highlight=(107.80, 109.10, "“Proses dia memang cepat”", "bolt")),
    # --- FEELINGS
    dict(src=(125.05, 127.62), frame="R", chapter=("heart", "KERETA PERTAMA"),
         subs=[("B", 125.07, 125.90, "Ini first car kan?"),
               ("B", 125.90, 127.62, "Perasaan dapat kereta pertama?")]),
    dict(src=(128.55, 130.95), frame="L",
         subs=[("C", 128.60, 130.95, "Rasa macam happy.")],
         highlight=(129.30, 130.95, "“Rasa macam happy”", "heart")),
    dict(src=(144.66, 145.95), frame="C",
         subs=[("C", 144.70, 145.95, "Alhamdulillah.")]),
    # --- TAGLINE
    dict(src=(160.32, 162.75), frame="wide",
         subs=[("B", 160.35, 161.40, "Lulus ke lulus?"),
               ("C", 161.70, 162.75, "Confirm lulus!")],
         stamp=(161.78, "CONFIRM LULUS!")),
]

PHOTO_DUR = 2.6   # "Tahniah" delivery photo beat
CTA_DUR = 8.6     # branded end card
