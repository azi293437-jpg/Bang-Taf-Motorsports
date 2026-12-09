# BANG TAF – "GAJI TAK BESAR, TAPI NAK ADA KERETA SENDIRI?"

**Produk:** Proton Saga · **Format:** 9:16, 1080×1920, 30fps, MP4 (H.264 + AAC, −14 LUFS) · **Konsep:** Animated storytelling (REN)

---

## 1. Status produksi (jujur & telus)

| Elemen | Status | Nota |
|---|---|---|
| Watak animasi Bang Taf | ✅ Siap (2.5D cut-out rig) | Dibina daripada *character sheet* anda: 20 aset (6 ekspresi, 5 pose, 7 sudut 360°, hero, muka besar). Dinaikkan resolusi (Real-ESRGAN ×4) dan dibuang latar (BiRefNet). Watak yang sama digunakan dalam semua babak. |
| Animasi & motion graphics | ✅ Siap | 22 shot, 6 babak, infografik bergerak, kamera *push-in*/parallax, *scene wipe*, kinetic typography. |
| Subtitle BM | ✅ Siap | Putih + highlight kuning, maks 2 baris, burned-in + fail `.srt`. |
| Muzik latar | ✅ Siap – **original** | Dijana sendiri (bukan sampel pihak ketiga) → selamat untuk TikTok/Reels/FB. Mood ikut babak. |
| Sound effects | ✅ Siap – **original** | 147 cue (whoosh, stamp, ding, hujan, heartbeat, dll.) diselaraskan automatik dengan animasi. |
| Logo BT Motorsport | ✅ Siap | Diambil dari folder *Logo Btm*. Bentuk asal tidak diubah – hanya latar karbon dibuang. Watermark sepanjang video + outro. |
| TikTok cover | ✅ Siap | `BangTaf_GajiTakBesar_Cover.jpg` |
| **Voice-over ElevenLabs** | ✅ **Siap** | 28 baris dijana dengan suara klon **anda sendiri** – *"Altaf ai"* (`dukLOADjMd21FpJtWJn8`), model `eleven_multilingual_v2`, melalui connector ElevenLabs (1 take setiap baris, ~1,640 kredit). Skrip **verbatim**. Fail: `vo/l1.mp3 … l28.mp3` + timestamp perkataan `vo/l*.json`. Lihat §6. |
| Lip-sync | ⚠️ Tidak digunakan | Bang Taf digunakan sebagai **narator** (dibenarkan oleh master prompt §8). Kepala/badan watak bergerak (bob/talk) mengikut tenaga suara VO sebenar, dan subtitle diselaraskan dengan timestamp perkataan ElevenLabs. Lip-sync mulut penuh perlukan alat lain – lihat §8. |
| Animasi 3D penuh (berjalan, rig badan) | ⚠️ Had sistem | Persekitaran ini tiada model video generatif. Yang dihasilkan ialah animasi 2.5D (cut-out puppet + motion graphics). Laluan naik taraf ke 3D ada di §8. |

---

## 2. Character bible – Bang Taf

- **Rupa:** Lelaki Melayu, rambut hitam pompadour, janggut kambing nipis, tahi lalat di dahi.
- **Pakaian tetap:** Sut hitam, kemeja biru muda, tali leher biru *royal*, pin lencana di lapel kiri, jam tangan perak.
- **Ekspresi tersedia:** Neutral · Smile · Talk · Think · Surprised · Serious
- **Pose tersedia:** Thumbs Up · Point · Open Hands · Cross Arms · Present · 360° (Front/45°/Left/Right/Back) · Hero (pegang kot)
- **Personaliti:** Abang yang jujur, santai, bijak — cakap realiti, tak *hard-sell*.
- **Palet jenama:** Navy `#0B1530` · Kuning BT `#FFC21A` · Putih · Merah amaran `#FF4B4B` · Hijau positif `#2FE0A5`

---

## 3. Shot list (masa ikut VO sebenar – suara Altaf ai)

| # | Masa | Babak | Visual | Watak | SFX |
|---|---|---|---|---|---|
| 1 | 0:00–0:04 | HOOK | Tajuk "GAJI TAK BESAR, TAPI NAK ADA KERETA SENDIRI?" pop-in, ikon orang ramai, cop "BUKAN TAK MAMPU" dengan garis potong | Hero, *push-in* | Impact, riser, stamp |
| 2 | 0:04–0:11 | HOOK | "TERSALAH PILIH?" · bar **BAKI DUIT** susut hijau→merah · kalendar 1→30 · duit terbang keluar dompet | Serious → Surprised | Hit, flip, tick, cash-out |
| 3 | 0:11–0:16 | RE-OWN | Bandar waktu pagi (parallax 3 lapis), berjalan keluar rumah, jam "SETIAP HARI" berputar. "PANAS" (matahari membesar, peluh) → "HUJAN" (awan, hujan, payung) | Berjalan 45° → Front | Burung, sizzle, guruh, hujan |
| 4 | 0:16–0:19 | RE-OWN | Peta Rumah → Pejabat (laluan dilukis), bas/motor/e-hailing dipangkah, kereta masuk ✓ "PENGANGKUTAN SENDIRI" | Present | Draw, buzz, ding |
| 5 | 0:19–0:22 | RE-OWN | Senja, kedai, beg barang jatuh, rumah bertingkap terang + siluet keluarga | Front → 45° | Pop, warm chime |
| 6 | 0:22–0:26 | RE-OWN | *Thought bubble* kereta + kunci, partikel hangat | Think → Smile | Dream, sparkle |
| 7 | 0:26–0:31 | EMOTION | Gelap, 14 tanda soal terapung "MACAM-MACAM PERSOALAN" | Neutral → Think | Transisi gelap, heartbeat |
| 8 | 0:31–0:34 | EMOTION | Slip gaji (tiada angka) "GAJI CUKUP KE?" → kalendar 12 bulan dicop "ANSURAN" | Think → Serious | Paper, stamp ×12 |
| 9 | 0:34–0:37 | EMOTION | Kad MINYAK / SERVIS / INSURANS muncul ikut perkataan, kemudian mengepung watak | Serious → Surprised | Pop-hit, tension |
| 10 | 0:37–0:40 | EMOTION | Close-up, warna pudar "BUKAN TAKUT BERHUTANG…" | Hero (desaturated) | Boom lembut |
| 11 | 0:40–0:46 | EMOTION | Dokumen ditandatangan → jalan perspektif "HARI INI → TAHUN 1, 2, 3…" + rantai "BEBAN" | Belakang (360° back) | Pen, rantai, tick |
| 12 | 0:46–0:53 | NEGATIVE | Spotlight, neon "NAMPAK BERGAYA", SUV generik membesar: BESAR / MAHAL (tag) / BERJAYA? (hati & like) | Cross Arms | Sparkle, bass drop, cash, sorakan |
| 13 | 0:53–0:55 | NEGATIVE | *Record scratch*, semua berhenti "TAPI TERLUPA SATU PERKARA…" | Point (ke penonton) | Scratch, boom |
| 14 | 0:55–1:01 | NEGATIVE | Skrin terbelah: atas hijau "MEMUDAHKAN HIDUP" (kereta→rumah, pejabat, keluarga ✓) / bawah merah "PUNCA TERTEKAN" (bil bertimbun, tolok tekanan ke merah) | Ekspresi dalam bulatan | Positive, neg-hit, alarm |
| 15 | 1:01–1:07 | RESOLUTION | Cahaya pagi, sinar berputar, "KERETA PERTAMA", tag "PALING MAHAL" dipangkah | Open Hands | Transisi terang, ding |
| 16 | 1:07–1:10 | RESOLUTION | Neraca KEPERLUAN ⚖ KEMAMPUAN → "✓ SEIMBANG" | Think → Smile | Thud, positive |
| 17 | 1:10–1:15 | RESOLUTION | **Reveal Proton Saga** (gambar rasmi), *light sweep*, tajuk "PROTON SAGA", "Salah satu pilihan untuk dipertimbangkan" | Present | Riser, reveal hit, car pass, shine |
| 18 | 1:15–1:19 | RESOLUTION | Tangga – Saga di "LANGKAH PERTAMA", SUV pudar "NANTI DULU" | Smile | Step, pop |
| 19 | 1:19–1:26 | RESOLUTION | Latar dalaman Saga (kabur), senarai semak **Bajet Bulanan Yang Sihat**: ansuran ✓ jaga kereta ✓ simpanan ✓ keluarga ✓ (tiada angka) | Smile → Thumbs Up | Check ×4 |
| 20 | 1:26–1:28 | CTA | Close-up hero "Aku nak tanya kau…" | Hero | Swoosh |
| 21 | 1:28–1:35 | CTA | Kad undian **A: NAMPAK BERGAYA vs B: TAK MEMBEBANKAN KEWANGAN** | Think ↔ Talk | Pop-hit |
| 22 | 1:35–1:40 | CTA | Ikon komen → kotak komen menaip **"SAGA"** → hantar → komen terbang | Point | Key clicks, send, notify |
| 23 | 1:40–1:44 | CTA | Logo BT Motorsport + "BANTU IKUT KEMAMPUAN KAU" | Thumbs Up | Logo hit |
| 24 | 1:44–1:51 | CTA/Outro | "JANGAN SEKADAR MAMPU BELI ≠ PASTIKAN KAU MAMPU MILIKI" → logo + "FOLLOW BANG TAF • KOMEN 'SAGA'" | Serious → Smile | Impact, logo hit |

**Pematuhan fakta:** Tiada harga, ansuran, rebat, spesifikasi atau statistik dipaparkan. Tiada janji kelulusan pinjaman. Kereta "mewah" dalam babak NEGATIVE ialah siluet generik (bukan jenama sebenar).

---

## 4. Skrip voice-over (untuk ElevenLabs) + arahan emosi

Model: `eleven_multilingual_v2` · Bahasa: Melayu (`ms`) · Stability 0.45 · Similarity 0.85 · Style 0.35 · Speaker boost ON · Speed 1.08
Setiap baris dijana berasingan (dengan `previous_text`/`next_text` untuk intonasi yang bersambung) supaya animasi boleh *auto-sync* pada timestamp setiap aksara.

| ID | Teks | Emosi |
|---|---|---|
| l1 | Ramai orang sebenarnya bukan tak mampu nak beli kereta… | serius, perlahan, menarik perhatian |
| l2 | Mereka cuma takut tersalah pilih kereta, sampai hujung bulan duit tak cukup nak hidup. | empati, sedikit tegang |
| l3 | Bayangkan kau kerja setiap hari. | santai, bercerita |
| l4 | Pagi keluar rumah, kadang-kadang panas, kadang-kadang hujan. | bercerita, ringan |
| l5 | Nak pergi kerja perlukan pengangkutan sendiri. | realistik |
| l6 | Balik kerja pula nak singgah beli barang, nak urus keluarga. | hangat |
| l7 | Dalam hati, memang teringin nak ada kereta sendiri. | lembut, penuh harapan |
| l8 | Tapi setiap kali fikir nak beli kereta, mula datang macam-macam persoalan. | berubah risau |
| l9 | Gaji aku cukup ke? | bertanya, risau |
| l10 | Ansuran bulanan mampu bayar ke? | bertanya, risau |
| l11 | Minyak, servis, insurans… macam mana pula? | semakin tertekan |
| l12 | Kita bukan takut nak berhutang semata-mata. | perlahan, jujur |
| l13 | Kita takut satu keputusan hari ini akan menyusahkan kehidupan kita untuk beberapa tahun akan datang. | dalam, emosional |
| l14 | Masalahnya, ada orang terlalu fikir tentang nak nampak bergaya. | tegas, sedikit sinis |
| l15 | Nak kereta besar, nak kereta mahal, nak nampak berjaya. | laju, membina |
| l16 | Tapi terlupa satu perkara… | berhenti, dramatik |
| l17 | Kereta sepatutnya memudahkan kehidupan, bukannya menjadi punca setiap bulan kita tertekan. | tegas, jelas |
| l18 | Sebab itulah kalau kau sedang mencari kereta pertama, jangan terus fikir tentang kereta paling mahal. | tenang, membimbing |
| l19 | Fikir tentang keperluan dan kemampuan sendiri. | yakin |
| l20 | Proton Saga boleh menjadi salah satu pilihan untuk kau pertimbangkan. | positif, soft-sell |
| l21 | Tak perlu bermula dengan sesuatu yang terlalu besar. | menenangkan |
| l22 | Yang penting, kau mampu bayar ansuran, jaga kereta dan masih ada ruang untuk simpanan serta keperluan keluarga. | hangat, meyakinkan |
| l23 | Aku nak tanya kau… | dekat, peribadi |
| l24 | Kalau diberi pilihan, kau lebih pentingkan kereta yang nampak bergaya atau kereta yang tak membebankan kewangan? | mencabar, mesra |
| l25 | Tulis pendapat kau dekat komen. | mesra |
| l26 | Kalau kau tengah mencari kereta pertama, komen SAGA. | jelas, bertenaga |
| l27 | Bang Taf bantu kau tengok pilihan yang sesuai dengan kemampuan kau. | mesra, ikhlas |
| l28 | Ingat, jangan sekadar mampu beli kereta. Pastikan kau mampu memilikinya. | penutup, berwibawa |

### ⏱️ Nota durasi
Skrip asal = **1,663 aksara**. Pada kelajuan TikTok yang laju (~18 aksara/saat) ia mengambil **~100–105 saat**, melebihi sasaran 60–90s. Dengan VO sebenar (suara Altaf ai, ~16 aksara/saat), video verbatim jadi **~111 saat** (101.7s suara + jeda + outro). Jika mahu ≤90s, gunakan versi ringkas di bawah (≈1,400 aksara, ~85–88s) – maksud tidak berubah:

> **l2** Mereka cuma takut tersalah pilih, sampai hujung bulan duit tak cukup. · **l4** Pagi keluar rumah, kadang panas, kadang hujan. · **l6** Balik kerja singgah beli barang, urus keluarga. · **l8** Tapi bila fikir nak beli kereta, datang macam-macam persoalan. · **l13** Kita takut satu keputusan hari ini menyusahkan hidup bertahun-tahun. · **l14** Masalahnya, ada orang terlalu fikir nak nampak bergaya. · **l18** Kalau kau cari kereta pertama, jangan terus fikir kereta paling mahal. · **l22** Yang penting, mampu bayar ansuran, jaga kereta, dan masih ada simpanan untuk keluarga. · **l24** Kalau diberi pilihan, kau pilih kereta nampak bergaya, atau kereta yang tak membebankan?

(Edit `script.json` → jana semula VO bagi baris yang berubah sahaja → jalankan langkah build di §6 – semua animasi, subtitle dan SFX akan menyesuaikan masa secara automatik.)

---

## 5. TikTok / Reels / FB – Cover, caption, hashtag

**Cover:** `BangTaf_GajiTakBesar_Cover.jpg` — "GAJI TAK BESAR, / NAK KERETA SENDIRI?" + cop "JANGAN SALAH PILIH!" (teks dalam zon selamat 3:4 grid profil).

**Headline (on-screen / tajuk post):** Gaji tak besar, tapi nak ada kereta sendiri? 🚗

**Caption:**
```
Gaji tak besar, tapi nak ada kereta sendiri? 🚗

Ramai bukan tak mampu — cuma takut tersalah pilih, sampai hujung bulan duit tak cukup nak hidup.
Kereta sepatutnya memudahkan hidup, bukan buat kita tertekan setiap bulan.

Kau pilih mana?
🅰️ Kereta yang nampak bergaya
🅱️ Kereta yang tak membebankan kewangan
Jawab dekat komen 👇

Tengah cari kereta pertama? Komen "SAGA" — Bang Taf bantu kau tengok pilihan yang sesuai dengan kemampuan kau.

Jangan sekadar mampu beli. Pastikan mampu memiliki. 💛
```

**Hashtag:**
`#BangTaf #BangTafMotorsport #ProtonSaga #Saga #KeretaPertama #TipsBeliKereta #KewanganPeribadi #GajiKecil #KosSaraHidup #Proton #KeretaMalaysia #BeliKereta #fyp #fypmalaysia`

**CTA utama:** Komen **SAGA** · CTA sekunder: Jawab A atau B · Follow Bang Taf

---

## 6. ElevenLabs – cara VO dihasilkan

1. Kunci API terus (`api.elevenlabs.io`) ditolak (`401 invalid_api_key`), jadi VO dijana melalui **connector ElevenLabs** (MCP) yang telah anda sambungkan.
2. Flow ElevenLabs: `oRNAKjJsPMGrfABQW1OU` (boleh dibuka di ElevenLabs → Flows untuk dengar / jana semula baris tertentu).
3. Suara: **Altaf ai** – klon suara anda sendiri (disahkan oleh anda). Tiada suara orang lain digunakan.
4. Setiap baris: 1 generasi, `eleven_multilingual_v2`. Timestamp perkataan disimpan → `scripts/vo_words_to_alignment.py` menukar kepada alignment aksara (`vo/<id>.json`).
5. Build semula selepas VO berubah:
   ```bash
   python3 scripts/vo_words_to_alignment.py   # word timestamps -> vo/<id>.json
   python3 scripts/make_timing.py             # masa baris/subtitle/babak ikut VO sebenar
   python3 scripts/vo_env.py                  # envelope suara -> gerakan watak
   python3 scripts/make_data.py
   node scripts/render.js work/video_noaudio.mp4 3 30
   python3 -I scripts/mix.py                  # muzik + SFX + VO (muzik di-duck bawah suara)
   python3 scripts/finalize.py                # SRT + MP4 akhir (−14 LUFS)
   ```
6. Jika mahu tukar satu baris (cth. sebutan kurang tepat), jana semula baris itu sahaja di ElevenLabs, simpan sebagai `vo/lN.mp3` dan kemas kini timestamp-nya.

---

## 7. Struktur fail

```
productions/2026-12_gaji-tak-besar-saga/
├── out/        BangTaf_GajiTakBesar_ProtonSaga.mp4 · .srt · Cover.jpg
├── video.html  enjin animasi (semua shot, rig watak, infografik, subtitle, cue SFX)
├── cover.html  reka bentuk cover
├── script.json skrip + pecahan subtitle + highlight + emosi (sumber tunggal)
├── cut/        aset watak Bang Taf (PNG telus), kereta Saga, logo – boleh guna semula untuk video seterusnya
├── assets/     bahan asal dari Drive
├── vo/         VO ElevenLabs (suara Altaf ai): l1–l28.mp3 + timestamp (l*.json, batch*.json)
├── scripts/    make_timing · make_data · render · mix (muzik+SFX original) · vo_words_to_alignment · vo_env · vo_elevenlabs · finalize · cutouts
└── build.sh    satu arahan untuk bina semula
```

---

## 8. Laluan naik taraf ke 3D / lip-sync penuh (pilihan)

Aset watak dalam `cut/` boleh terus digunakan sebagai *reference* untuk alat video AI:
- **Lip-sync talking shots** (contoh: Hedra, HeyGen, Runway Act-Two): muat naik `cut/hero.png` + fail VO ElevenLabs bagi shot 1, 10, 20, 24.
- **Shot aksi 3D** (contoh: Kling, Runway Gen-4, Veo) – prompt asas yang konsisten:
  > *"3D animated character, Malay man with black pompadour hair, thin goatee, small mole on forehead, black suit, light-blue shirt, royal-blue tie, silver watch, Pixar-quality stylised realism, consistent with reference image, 9:16 vertical, cinematic lighting"* + aksi babak (cth. *"walking out of a terrace house in morning sun, then rain starts and he opens a red umbrella, tracking shot"*).
- Render klip tersebut dan gantikan shot berkaitan dalam `video.html` (elemen `<video>`), atau sunting di CapCut/Premiere menggunakan `out/*.srt` dan stem muzik/SFX (`work/stem_music.wav`, `work/stem_sfx.wav`).

---

## 9. Nota aset

- **Gambar Saga digunakan:** IMG_1482 (luaran, rasmi) & IMG_1483 (dalaman, rasmi).
- **Tidak digunakan:** IMG_1484 & IMG_1485 – ada watermark **paultan.org** (hak cipta pihak ketiga; IMG_1485 juga tangkapan skrin telefon).
- IMG_1482 hanya 588×330 px – lencana "SAGA" pada plat depan kurang tajam. Untuk kualiti maksimum, sediakan gambar rasmi Proton Saga resolusi tinggi (≥2000 px) dengan latar bersih.
