# BANG TAF EDUCATION: Apa Perlu Buat Kalau Kereta Masuk Banjir?

Video pendidikan 9:16 (1080×1920, 30 fps, 53.5 s) untuk TikTok & Facebook Reels.

## Deliverables (`deliverables/`)
| Fail | Keterangan |
|---|---|
| `BANGTAF_Banjir_Final_1080x1920.mp4` | Video akhir: H.264 + AAC 256k, −14 LUFS, 53.47 s, suara beremosi |
| `voiceover/ALTAF_AI_95_voiceover_BEREMOSI_ORIGINAL_ElevenLabs.mp3` | Voice-over asal dari ElevenLabs (suara "Altaf Ai 95", eleven_v4 + tag emosi) |
| `voiceover/ALTAF_AI_95_voiceover_BEREMOSI_TIMED_to_video.mp3` | Voice-over yang sudah disusun ikut timeline video (tanpa muzik) |
| `voiceover/backup_versi_lama_mendatar/` | Voice-over versi pertama (lebih mendatar) |
| `BANGTAF_Banjir_Subtitles_BM.srt` | Subtitle Bahasa Melayu, maksimum 2 baris |
| `BANGTAF_Banjir_Cover_1080x1920.png` | Cover TikTok 9:16 |
| `CAPTION_TikTok_Facebook.md` | Caption + hashtag |
| `infographics/Infografik_1..5.png` | 5 infografik (1080×1920) |
| `ASSET_LIST.md` | Senarai semua aset & sumber |

## Timeline
| Masa | Bahagian | Paparan |
|---|---|---|
| 0:00–0:06.3 | HOOK | KERETA MASUK BANJIR? |
| 0:06.3–0:10.7 | TIP 1 | JANGAN REDAH AIR! + tolok kedalaman |
| 0:10.7–0:15.9 | TIP 2 | AWAS ARUS DERAS! + peta jalan alternatif |
| 0:15.9–0:24.6 | TIP 3 (penekanan utama) | ENJIN MATI? JANGAN RESTART! |
| 0:24.6–0:34.4 | TIP 4 | NYAWA LEBIH PENTING! + 999 |
| 0:34.4–0:42.9 | TIP 5 | JANGAN TERUS START! → PANGGIL TOWING! + senarai semak |
| 0:42.9–0:53.5 | PENUTUP | Kereta boleh dibaiki, nyawa tak boleh diganti + SAVE & SHARE |

Untuk kembali ke suara versi pertama: `VO_RAW=vo_altaf_ai_95_raw.mp3 VO_WORDS=vo_words_raw.json python3 src/build_audio.py`, kemudian render semula.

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
