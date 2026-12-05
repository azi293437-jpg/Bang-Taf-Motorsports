# Skrip Voiceover — "Check 5 Benda Sebelum Balik Kampung"

Video: `BangTaf_Check5Benda.mp4` (1080x1920, 56 saat). Rakam suara dalam CapCut ikut masa di bawah.
Kapsyen dah ada dalam video, jadi suara cuma perlu ikut teks.

| Masa | Skrin | Cakap |
|---|---|---|
| 0:00–0:02 | Logo Bang Taf | *(bunyi impact, tak perlu cakap)* |
| 0:02–0:05 | NAK BALIK KAMPUNG? (gambar kereta) | "Nak balik kampung cuti sekolah ni? Check 5 benda ni dulu." |
| 0:05–0:08 | SAVE DULU! | "Save video ni, nanti tak lupa." |
| 0:08–0:14 | 01 TAYAR | "Satu, tayar. Bunga tayar jangan bawah 1.6mm. Tekanan angin ikut stiker pintu. Jangan lupa check tayar spare sekali." |
| 0:14–0:20 | 02 MINYAK HITAM | "Dua, minyak hitam. Tukar setiap 5 hingga 10 ribu km. Dah hitam pekat? Tukar. Buka bonet, check dipstick." |
| 0:20–0:27 | 03 BREK | "Tiga, brek. Bunyi berdecit? Pedal rasa dalam? Pad dah nipis tu. Check pad dan minyak brek sekali." |
| 0:27–0:33 | 04 BATERI | "Empat, bateri. Umur dah 2 ke 3 tahun? Jangan tunggu mati tepi highway. Bawa kabel jumper dalam boot." |
| 0:33–0:39 | 05 WIPER & LAMPU | "Lima, wiper dan lampu. Sekarang musim tengkujuh. Pastikan semua lampu menyala. Getah wiper dah keras? Tukar." |
| 0:39–0:46 | SIAP BALIK KAMPUNG! (gambar kereta + checklist) | "Semua dah check? Tayar, minyak, brek, bateri, lampu. Baru balik kampung dengan tenang." |
| 0:46–0:53 | Logo + Like/Komen/Follow | "Nak check kereta sebelum balik? Singgah Bang Taf Motorsport. Like, komen, follow!" |
| 0:53–0:56 | Logo outro | *(tak perlu cakap)* |

Nak tukar tips atau teks: edit senarai `ITEMS` dalam `make_video.py`, kemudian render semula.

Render semula:
```
python3 video/make_video.py video/logo_bangtaf.jpg video/kereta_x50.jpg video/BangTaf_Check5Benda.mp4
```

## Versi dengan suara (`BangTaf_Check5Benda_VO.mp4`)

Rakaman: `vo_src/rakaman_utama.m4a` + klip pembetulan `vo_src/pembetulan_tayar_spare.m4a`.
`voiceover.py` sambung klip "tayar spare", buang take lama (tayar "Tekanan angin…" take 1, "check…" tersangkut dalam minyak, bateri take 1),
pendekkan jeda (0.24–0.5s), buang bunyi nafas/klik, dan keluarkan masa setiap ayat. Masa ayat/potongan boleh diubah dalam `LINES` / `CUTS`.

```
python3 video/voiceover.py video/vo_src/rakaman_utama.m4a video/vo_src/pembetulan_tayar_spare.m4a /tmp/vo_out
VO_DIR=/tmp/vo_out python3 video/make_video.py video/logo_bangtaf.jpg video/kereta_x50.jpg video/BangTaf_Check5Benda_VO.mp4
```
