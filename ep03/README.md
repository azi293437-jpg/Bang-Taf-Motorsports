# EP03 Settle Loan Awal — V2 ("Pit Stop Checklist")

Visual redesign of the original EP03 video. Voice-over, script and audio are the original, untouched
(the final file copies the original AAC stream bit-for-bit).

- `film.js` — the whole video as code (canvas, pure function of time). Cues are word starts from `assets/words.json`.
- `assets/` — logo + Bang Taf poses cut out from the original video, caption phrases.
- Render: motion-reel `render.mjs --film ep03 --format 9x16 --fps 30 --video-only`, then mux the original audio:
  `ffmpeg -i out/ep03/video_9x16.mp4 -i <original>.mp4 -map 0:v -map 1:a -c copy out.mp4`
- Output: `out/ep03/EP03 Settle Loan Awal - V2.mp4` (1080x1920, 30 fps, 33.7 s).
