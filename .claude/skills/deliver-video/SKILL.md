---
name: deliver-video
description: Gaya editing tetap Bang Taf Motorsport untuk video TikTok. Guna setiap kali pengguna bagi video atau link Drive untuk diedit (deliver kereta, testimoni pelanggan, interview), melainkan pengguna minta gaya lain.
---
# Gaya editing Bang Taf (diluluskan 25 Dis 2026)

Rujukan siap: `video-deliver-axia/BangTaf_Deliver_Axia_Firdaus_TikTok.mp4`. Pengguna suka gaya ini dan minta semua video seterusnya ikut. Balas dalam Bahasa Melayu santai.

## Struktur
1. Hook 3-4s: soalan/jawapan paling kuat atau kelakar dari interview. Headline mesti dah nampak pada frame 0.
2. Reveal ~2.4s: nama model gergasi di BELAKANG kereta (mask GrabCut), "delivery day!" tulisan tangan, tepat pada drop lagu.
3. Interview: nama + tempat, kenal dari mana, proses, perasaan. Selit b-roll (sign, jalan masuk).
4. Montaj b-roll 4 shot, setiap satu 2 beat, label tulisan tangan.
5. Tahniah + serah kunci + confetti, pesan pelanggan, "Lulus ke lulus? CONFIRM LULUS!".
6. CTA "TEKAN BEG BIRU" (ikon beg biru + anak panah kiri bawah), kereta keluar "Selamat memandu", kemudian logo besar.

## Peraturan
- Buang pause, silent, "haa/okey" kosong dan ayat berulang. Setiap jawapan kekal dengan soalan asalnya; jangan ubah maksud.
- 1080x1920, 30fps, sasaran 45-70s, -14 LUFS.
- Warna: HLG iPhone ke SDR guna `lut.py <exposure> <nama>` (gudang .46, indoor .68, gelap 1.1).
- Framing: dua orang zoom ~1.1; jawapan pelanggan punch-in ~1.6. Jangan potong muka. Whip pan antara bab.
- Font: Anton (headline), Plus Jakarta Sans 800 (sari kata), Caveat Brush / Permanent Marker (tulisan tangan).
- Sari kata keluar ikut perkataan, y~1335. Bang Taf putih, pelanggan kuning (#FAD626) lebih besar.
- Headline y 230-600, tak kena rambut atau logo. Logo kecil kanan atas, logo besar di hujung. Guna `assets/logo_bangtaf.png` sahaja (tanpa lencana Proton, sebab ada juga deliver Perodua).
- Muzik: instrumental "Confirm Lulus" bawah suara; vokal hanya di hujung. Drop: 36.47s dan 105.03s; vokal hujung dari 146.2s (drop 147.9s); 112.35 BPM.
- Blur borang, IC dan alamat pelanggan. Plat: beritahu pengguna kalau masih nampak.
- Nama, tempat dan model disahkan dari audio atau badge kereta. Jangan reka tuntutan (harga, loan, ansuran).
- Sertakan caption + hashtag dan cover. Jangan post sendiri tanpa disuruh.
- Ingatkan sekali jika belum disahkan: lagu dibuat dengan Suno, perlu pelan berbayar masa dibuat untuk guna komersial.

## Cara kerja
Folder kerja di scratchpad: `raw/` (IMG_*.MOV), `wav/IMG_<n>.wav` (48k mono), `sdr/<n>.mp4`, `work/`, `fonts/`, `logo/lucid.png` (salin dari assets/logo_bangtaf.png), `code/` (skrip). Tukar instrumental ke `work/inst.wav` dan lagu penuh ke `work/song.wav`, 44.1k stereo; simpan beat yang sama.
1. Senarai fail: `https://drive.google.com/embeddedfolderview?id=<ID>`; muat turun: `https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t`.
2. Transkrip: `transcribe.py`. Semak contact sheet semua klip.
3. LUT, kemudian ffmpeg: `scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=gbrp10le,lut3d=work/<nama>.cube,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p`, `-r 30`.
4. `edl.py`: tulis semula senarai A untuk video baru. `comp.py`: tukar cap(), graphics(), CUT, OV, WHIP dan kawasan carmask(). Skrip ini contoh video Axia, bukan automatik; `audio.py` pula ikut id segmen yang sama.
5. `comp.py still` untuk semak, `comp.py render a b fail` 4 bahagian serentak, `audio.py`, loudnorm, cantum.
6. Transkrip semula audio akhir dan semak contact sheet sebelum hantar.
