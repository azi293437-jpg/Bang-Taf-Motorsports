# Proton Saga "Gaji RM2,000 ke bawah": reel edit

Source clips (Google Drive folder, 60 fps HLG HDR): `IMG_1530` hook (in car), `IMG_1531` intro and Saga reveal, `IMG_1532` main pitch, `IMG_1534` CTA.
B-roll: `IMG_1439.MOV` (Saga showroom footage) from the first marketing folder.
Output: 1080x1920, 30 fps, about 59.5 s. Background music only, **no sound effects** (client request).

Pipeline: same as `../video-edit`, extended for multiple clips:
1. `transcript_*.json`: Whisper transcripts. `build_edl.py`: cuts using an adaptive noise-floor threshold. It removes the flubbed retake in 1534 (16.5–22.3 s) and the dead air.
2. `words_cut.json`: re-transcription of the cut audio, used to check the cuts and sync the subtitles.
3. `facetrack.py` → `faces.json`: smoothed face track per clip, so punch-in zooms stay on the speaker's face as he moves.
4. `captions.json` → `bake_captions.py` → `overlay_data.js`. Then `overlay.html` + `render_overlay.js` render the graphics layer as PNG frames.
5. `compose.py`: tone-map and grade, framing ladder per cut (wide, medium, close), punch-ins on key numbers, B-roll, end card.
6. `build_audio.py`: voice clean-up and an original generated music bed (C–G–Am–F, 108 BPM) with side-chain ducking.
