# BANG TAF EDUCATION: Apa Perlu Buat Kalau Kereta Masuk Banjir?

Video pendidikan 9:16 (1080×1920, 30 fps, 57 s) untuk TikTok & Facebook Reels.

## Deliverables (`deliverables/`)
| Fail | Keterangan |
|---|---|
| `BANGTAF_Banjir_Final_1080x1920.mp4` | Video akhir: H.264 + AAC 256k, −14 LUFS, 57.07 s |
| `voiceover/ALTAF_AI_95_voiceover_ORIGINAL_ElevenLabs.mp3` | Voice-over asal dari ElevenLabs (suara "Altaf Ai 95") |
| `voiceover/ALTAF_AI_95_voiceover_TIMED_to_video.(mp3,wav)` | Voice-over yang sudah disusun ikut timeline video (tanpa muzik) |
| `BANGTAF_Banjir_Subtitles_BM.srt` | Subtitle Bahasa Melayu, maksimum 2 baris |
| `BANGTAF_Banjir_Cover_1080x1920.png` | Cover TikTok 9:16 |
| `CAPTION_TikTok_Facebook.md` | Caption + hashtag |
| `infographics/Infografik_1..5.png` | 5 infografik (1080×1920) |
| `ASSET_LIST.md` | Senarai semua aset & sumber |

## Timeline
| Masa | Bahagian | Paparan |
|---|---|---|
| 0:00–0:05.6 | HOOK | KERETA MASUK BANJIR? |
| 0:05.6–0:09.8 | TIP 1 | JANGAN REDAH AIR! + tolok kedalaman |
| 0:09.8–0:14.7 | TIP 2 | AWAS ARUS DERAS! + peta jalan alternatif |
| 0:14.7–0:24.3 | TIP 3 (penekanan utama) | ENJIN MATI? JANGAN RESTART! |
| 0:24.3–0:37.4 | TIP 4 | NYAWA LEBIH PENTING! + 999 |
| 0:37.4–0:46.4 | TIP 5 | JANGAN TERUS START! → PANGGIL TOWING! + senarai semak |
| 0:46.4–0:57.1 | PENUTUP | Kereta boleh dibaiki, nyawa tak boleh diganti + SAVE & SHARE |

## Bina semula
```bash
pip install numpy scipy pillow          # + ffmpeg, Node, Playwright (Chromium)
python3 src/cut_stickers.py assets/img/stickers_sheet.png assets/img/stickers
python3 src/build_audio.py              # timeline.js, subtitles.srt, mix.wav
node src/render.cjs contact --every 1.5 # semakan pantas
node src/render.cjs video               # build/video.mp4
node src/render.cjs cover && node src/render.cjs info
ffmpeg -i build/video.mp4 -i build/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 19 -maxrate 10M -bufsize 20M \
  -pix_fmt yuv420p -c:a aac -b:a 256k -shortest -movflags +faststart deliverables/BANGTAF_Banjir_Final_1080x1920.mp4
```
Film ini ialah fungsi masa tulen: `window.seek(t)` dalam `src/film.html` melukis frame `t`.
Tukar teks/warna dalam `src/film.js`, tukar jeda/SFX dalam `src/build_audio.py`.
