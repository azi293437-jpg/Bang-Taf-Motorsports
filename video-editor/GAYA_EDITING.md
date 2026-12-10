# Standard Editing Bang Taf (TikTok)

Panduan ini ialah standard editing yang dipelajari daripada video rujukan. Ia digunakan untuk setiap video baharu.

## 1. Apa yang dipelajari daripada video rujukan

| Teknik | Dalam video rujukan | Cara ia diaplikasi untuk Bang Taf |
|---|---|---|
| Background berubah ikut topik | Talent dirakam depan green screen; background bertukar setiap kali topik baru (rumah → MRT → kelas → jalan → bandar) | Chroma key automatik. Background ikut topik: bangunan BNM (berita), KL skyline (ekonomi/OPR), studio navy-emas (penerangan), merah (amaran/salah faham), hijau (data positif), pink "dream" (lawak / angan-angan) |
| Kad tajuk gaya berita | Kotak putih, teks hitam besar, label jenama di bucu | Kad putih + highlight merah + logo Bang Taf di bucu, pada 3 saat pertama (hook) |
| Screenshot / bukti | Tweet, artikel, komen ditimbunkan atas dada | Kad grafik (infografik BNM, poster, graf OPR) muncul dengan animasi pop |
| Subtitle | Teks putih atas kotak gelap separa telus, di tengah skrin (paras dada) | Sama, + keyword diwarnakan: **emas** = penting, **merah** = negatif/salah, **hijau** = positif |
| Punch-in / extreme zoom | Zoom ekstrem ke muka untuk punchline ("gak mungkin") | Zoom 1.0 → 1.15 → 1.3 bergilir setiap jump cut; zoom 1.45–1.6 + goncangan untuk lawak/kejutan |
| Ending | Soalan kepada penonton + ikon "??" besar di belakang kepala | Soalan CTA + "??" biru di belakang kepala + ajak komen |
| Branding | Watermark TikTok | Logo Bang Taf Motorsport: watermark kiri atas sepanjang video, dalam kad tajuk hook, dan end card "FOLLOW Bang Taf" 2.2 saat |
| Pacing | Tiada dead air, setiap ayat bertukar visual | Semua jeda > 0.25s dibuang, retake dibuang, pertuturan dilaju 1.1x |

## 2. Peraturan wajib setiap video

1. **Buang semua jeda janggal** – kesan senyap pada -38dB/0.25s, potong, tinggal ~0.15s nafas antara ayat.
2. **Buang retake & salah sebut** – transkrip setiap "pulau percakapan" secara berasingan, kekalkan take terbaik sahaja.
3. **Hook 3 saat pertama** – kad tajuk + nombor besar + SFX boom.
4. **Tukar visual setiap 2–5 saat** – zoom, sticker, kad, background atau layout PiP.
5. **Layout PiP** (muka dalam bulatan emas, kiri bawah) bila infografik perlu ruang besar.
6. **Lawak** – emoji reaction, zoom ekstrem, SFX boing / record-scratch / wah-wah tepat pada punchline. Jangan paksa.
7. **Audio** – highpass + noise reduction + compressor + loudnorm suara; muzik diduck automatik bawah suara, senyap sekejap pada momen "TAK!" / "TETAPI!".
8. **Format** – 1080×1920, 30fps, MP4 H.264 + AAC, -14 LUFS.
9. **Safe zone TikTok** – teks penting antara y≈200 hingga y≈1650, x≈80 hingga x≈960 (elak bahagian bawah & kanan).
10. **Angka contoh** dilabel "ilustrasi" supaya tidak mengelirukan.

## 3. Pipeline (folder ini)

```
raw/      rakaman asal (.mov)            -> masukkan video baharu di sini
assets/   bahan grafik dari Drive
gfx/      background & kad (dijana oleh prep_gfx.py)
sfx/      SFX & muzik bebas hak cipta (dijana oleh gen_audio.py)
work/     audio 16k, transkrip, senarai senyap
spec.py   senarai keputusan edit (potongan, teks subtitle, overlay)  <- disunting untuk setiap video
render.py enjin render (chroma key, zoom, PiP, subtitle, overlay)
audio.py  potong suara, bersih audio, muzik + SFX
```

Langkah:
1. `python3 prep_gfx.py <dir>` dan `python3 gen_audio.py <dir>/sfx`
2. Ekstrak audio 16k ke `work/`, jalankan `ffmpeg silencedetect` → `work/sil_<klip>.txt`
3. `python3 islands.py <dir> <klip...>` → transkrip per pulau percakapan (faster-whisper medium, Bahasa Melayu)
4. Tulis `spec.py` (susunan potongan, subtitle dibetulkan, overlay)
5. `python3 render.py info` → semak durasi; `python3 render.py still <frame> out.png` → semak visual
6. `python3 audio.py` kemudian `python3 render.py range a b part.mp4` (selari), gabung & mux.

## 4. Ciri enjin tambahan (sejak video #2)

- **GIF meme** (`gif` overlay) – GIF dari folder bahan dimainkan dalam bingkai putih, tepat pada punchline.
- **Nombor berkira** (`bignum` dengan `count=True`) – angka besar naik dari 0 (cth. 22,632 unit).
- **Carta donut market share** (`share`) + ikon "1 dari 4 kereta".
- **Kad screenshot dengan label sumber** (`card` + `src`) atau label nama model (`label`), boleh disusun jadi kolaj (`x`, `rot`).
- **Garbage matte** – buang bucu bilik di luar green screen.
- **Klip dikesan automatik** dari `raw/*.mov` (huruf pertama nama fail = ID klip).
- **Cue audio dalam spec**: `musicstop=<saat>` (muzik senyap untuk kejutan), `riser=True` (bunyi naik sebelum potongan).
- **Teks end card** boleh diubah per video: `OUTRO = ("FOLLOW *Bang Taf*", "Part 2: ...")`.
- **Salah sebut / ayat bercanggah dibuang** (cth. "bukan angka yang sangat besar" yang bercanggah dengan "prestasi terbaik").
- Spec setiap video disimpan di `projects/`.

## 5. Auto-tighten jeda (sejak video #2 v2)

- Sebelum render, setiap potongan dianalisis semula: senyap ≥0.2s pada -33dB (selepas highpass 100Hz) dikesan.
- Jeda dalam ayat yang > 0.30s dipendekkan kepada ~0.15s; hujung potongan dirapatkan (0.07s sebelum suara, 0.10s selepas).
- Setiap potongan dalam ayat diberi punch-in zoom 1.07x supaya jump cut nampak sengaja.
- Semak ulangan ayat: angka/fakta yang sama disebut > 2 kali tanpa maklumat baru → buang.
- Matikan untuk potongan tertentu dengan `notighten=True` dalam spec.
- Prasyarat: `work/sil33_<klip>.txt` (ffmpeg `highpass=f=100,silencedetect=n=-33dB:d=0.2`).

## 6. Mod kamera biasa + B-roll marketing (sejak video #3) — folder `cam/`

Untuk rakaman **tanpa green screen** (cth. selfie di showroom):

- **Tiada chroma key** – rakaman asal digred (contrast, saturation, gamma, sedikit sharpen) dan di-zoom ke muka. Layout: `full` (kamera), `pip` (muka dalam bulatan atas latar kamera yang dikaburkan), `blur` (latar kabur sahaja, untuk kolaj).
- **B-roll cutaway** (`broll`) – suara terus berjalan, video bertukar ke klip pelanggan/penghantaran kereta. Klip dipra-render oleh `prep_broll.py` (crop untuk elak teks lama yang sudah dibakar dalam video, gred ringan).
- **Blur plat nombor automatik** – setiap frame B-roll dikesan dengan model YOLO plat kenderaan (`open-image-models`), dijejak & diinterpolasi antara frame, kemudian dikaburkan (pad + feather). Semak dengan contact sheet; klip yang disahkan tiada plat diletak dalam `NODET`, kotak manual boleh ditambah dalam `work/br/manual.json`.
- **Kolaj pelanggan** (`collage`) – 4 testimoni kecil 2×2 bila sebut "macam-macam pelanggan".
- **Infografik baharu**: `bills` (grid kos bulanan), `cmp2` (dua kad perbandingan), `list` dengan markup & saiz fon (`fs`).
- **Logo asal sahaja** – fail logo dipapar tanpa ubah suai (tiada border, tiada warna baru), watermark **kanan atas** dengan animasi slide/fade halus, dan end card berjenama dengan logo besar di atas latar B-roll kabur.
- **Hanya fakta yang disebut** – angka & maklumat dalam grafik diambil terus daripada transkrip.
- Muzik latar lebih rendah (~-25dB bawah suara) dan SFX lebih halus.
- Spec: `projects/03_loan_lulus_mampu_spec.py`.

### Pembetulan video #3 v2 (wajib untuk semua video seterusnya)
- **Offset audio/video**: fail .mov telefon boleh ada audio bermula lewat (video #3: 0.71s). Masa transkrip/senyap diukur pada wav, jadi enjin kini tambah `AOFF` (ffprobe audio start − video start) pada setiap potongan video & audio. Tanpa ini hujung ayat terpotong, ada senyap di awal potongan dan subtitle lewat.
- **Tiada drift audio**: `atempo` dibuat sekali selepas semua potongan digabung (bukan setiap potongan).
- **Pengesan senyap berasaskan tenaga** (`work/silE_<klip>.txt`: RMS 10ms selepas highpass 100Hz, < -31dB ≥ 0.18s). Jeda > 0.25s dipendekkan ke ~0.16s. Masa perkataan Whisper yang jatuh dalam senyap diselaraskan ke permulaan suara sebenar (subtitle tepat).
- **Semakan akhir**: audio akhir ditranskrip semula dengan Whisper dan dibandingkan dengan skrip untuk pastikan tiada perkataan hilang, dan jeda ≥0.3s diimbas.
- **Kosmetik muka (natural)**: cahaya lembut pada muka (luminance sahaja, highlight dilindungi) untuk rakaman backlit, dan kulit dilicinkan sedikit (bilateral filter melalui mask kulit, tekstur halus dikekalkan).

### Video #3 v3 — B-roll kereta sahaja
- **Tiada muka customer dalam B-roll** (permintaan Bang Taf). Gunakan klip kereta/showroom sahaja; klip yang ada orang di latar dibuang.
- Plat dekat kamera (besar & condong) kadang-kadang terlepas walaupun dengan 3 model YOLO. Peraturan: jika plat besar kelihatan, pilih bahagian klip tanpa plat (lampu, sisi, rim, interior) atau semak setiap frame. Jangan hantar jika ada huruf plat yang masih boleh dibaca.
- Orang lalu di latar rakaman utama: zoom sedikit (z≈1.2) untuk keluarkan dari frame.

## 7. Edit ringkas (video #4): potong gap + logo sahaja
- Bila Bang Taf minta "masukkan logo, buang gap/senyap" sahaja: tiada subtitle/B-roll/muzik; hanya potong senyap (tenaga < -31dB, jeda ≥0.30s → ~0.20s), punch-in 1.08x bergilir pada setiap jump cut, logo asal kanan atas, audio dibersihkan & -14 LUFS.
- Rakaman iPhone **HLG HDR** (bt2020/arib-std-b67) mesti di-tonemap ke SDR dahulu (zscale npl=203 + tonemap mobius), jika tidak video nampak pudar/terlalu terang. Tonemap dibuat sekali ke fail perantaraan (`work/sdr.mov`) — memproses banyak potongan HDR serentak kehabisan memori.
- Skrip: `projects/04_tak_lulus_3_sebab_build.py`.

## 8. Edit penuh video tips (video #4 FULL) — folder `cam_tips/`
- Berasaskan enjin `cam/` + **penjejakan muka** (YuNet ONNX, `work/face.json`, dilicinkan ~0.6s): zoom, PiP dan kosmetik kulit ikut kedudukan muka walaupun Bang Taf berjalan. Muka diletak ~40% dari atas supaya ada ruang grafik di bahagian siling.
- Rakaman HLG HDR di-tonemap dahulu ke `raw/A.mov` SDR 720×1280.
- Overlay baharu `three`: kad "SEBAB 1/2/3" + bulatan merah & kad emas pada nombor yang ditekankan; `sfxs=[(anchor, 'pop'), ...]` untuk SFX tepat pada masa.
- Struktur hook: kad tajuk (soalan) → chips cerita (gaji besar → apply SA → apply bank) → cop "TAK LULUS" + 😭 + wah-wah → "KENAPA?" (muzik berhenti + record scratch, zoom 1.6) → PiP + infografik 3 sebab.
- Markup warna: tanda baca mesti DI DALAM markup (`*BESAR,*`, `{tak tahu,}`) — warna perkataan ikut aksara terakhir.
- Grafik tidak boleh menutup muka: semak still; guna layout `pip` bila infografik besar.
- Spec: `projects/04_tak_lulus_3_sebab_spec.py`.
- **Video bersiri dalam satu folder**: sentiasa senarai semula folder Drive sebelum edit — Bang Taf mungkin upload klip sambungan (IMG_1474/75/76 = sebab 1, 2, 3 + CTA). Video #4 akhir menggabungkan 4 klip (A hook, B sebab 1, C sebab 2, D sebab 3 + CTA); `face_<klip>.json` per klip.
- Ayat "Yang kedua" di hujung klip sebab 1 dibuang kerana diulang di awal klip sebab 2.
- Recap kad 3 sebab (dengan label) dipapar semula pada "Itulah puncanya".

## 9. Format infografik voice-over (tiada muka) — folder `infografik/`
- Bila Bang Taf minta "infografik sahaja, suara jadi voice over": rakaman hanya digunakan untuk audio (potong gap/senyap seperti biasa); visual = latar navy berjenama (grid halus, glow emas/biru, jalur diagonal emas di bucu — ikut gaya poster cover) yang bergerak perlahan.
- Layout `gfx` dalam spec (`dict(layout='gfx')`). Subtitle pada y=1480, kandungan antara y≈450–1150.
- Overlay baharu: `big` (kinetic typography baris demi baris), `bigsec` (pembuka "SEBAB 1/2/3": wipe emas diagonal + bulatan nombor + sunburst berputar), `icons` dengan saiz `tw`/`tfs`, `chip`/`banner` dengan `fs`, `stamp` dengan `y`, `chips` row dengan `dx`.
- Spec: `projects/04b_3_sebab_infografik_spec.py`.
- **Stiker emosi Bang Taf — set BARU (Dis 2026)** (`assets/stiker/*.png`, 12 watak dipotong dari `bang_taf_proton_stickers_transparent.png`, outline putih dikekalkan; set lama disimpan di `assets/stiker_lama/`):
  thumbs (setuju/bagus), smug (silang tangan, yakin), think (bubble "...", berfikir/soalan), shock (!!, terkejut), laugh (gelak), point (tunjuk ke penonton — "korang"/CTA), car (tunjuk Proton biru — sebut kereta/model), check (clipboard — syarat/kelayakan/gaji), stress (facepalm — masalah), shrug (??? — keliru), idea (mentol — tips/jawapan), yes (fist pump — boleh/lulus).
  Tiada lagi ok/laptop/phone dalam set baru. Overlay `char` (pop-in, bob perlahan), kedudukan lalai x=540, y=1220, w=430; bila `big` ada 3 baris guna `big` y=720 + `char` y=1270, w≈390 supaya tak bertindih. `OUTRO_CHAR` untuk stiker di end card.
- Peta emosi: gembira/gaji besar → yes; berurusan SA → phone; tak lulus/tunggakan → shock; kenapa/tak lepas → shrug; fikir → think; jawapan/recap → idea; cek CCRIS → laptop; tak perasan/sangkut → stress; kereta → car; semakan kelayakan → check; follow/share → thumbs; outro → ok.
