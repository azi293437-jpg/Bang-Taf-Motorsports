# Proton Ready Stock Disember: marketing reel edit

Source footage is in Google Drive (`IMG_1436.MOV` talking head, `IMG_1438.MOV` X70 B-roll, `IMG_1439.MOV` Saga B-roll).
Output: 1080x1920, 30 fps, H.264 + AAC, ~57 s, for TikTok, IG Reels and FB Reels.

## Pipeline
1. `transcript_ms.json`: Whisper large-v3 transcript of the raw talk (Malay, word timestamps).
2. `build_edl.py`: chooses the story beats, cuts dead air and filler ("okay", "so", greetings), snaps cuts to frames, and writes `edl.json`.
3. `words_cut.json`: word timings re-transcribed from the cut audio. Used to check the cuts and to sync subtitles.
4. `captions.json` → `bake_captions.py` → `overlay_data.js`: subtitle chunks with highlighted keywords.
5. `overlay.html` + `render_overlay.js`: motion graphics and subtitles rendered as transparent PNG frames with Playwright.
6. `compose.py`: HLG HDR → SDR tone-map and grade, jump-cut zooms and emphasis punch-ins, B-roll cutaways, end card, overlay composite.
7. `build_audio.py`: voice clean-up (HPF, denoise, EQ, compression, loudness), an original generated music bed with side-chain ducking, and SFX.
8. Mux: `ffmpeg -i video_only.mp4 -i mix_music.wav -c:v copy -c:a aac -b:a 256k`.

See `POST_COPY.md` for the caption, hashtags and upload notes.
