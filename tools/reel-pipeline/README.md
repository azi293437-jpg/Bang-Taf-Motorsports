# BANG TAF reel pipeline

Scripts used to produce `videos/2026-12-ev-vs-petrol`. Requires ffmpeg, Python 3 with numpy, opencv-python-headless, Pillow and faster-whisper, plus the Anton and Montserrat fonts (Google Fonts). `ROOT` in `gfx.py`/`timeline.py` points at the working folder.

1. `transcribe.py`: Whisper large-v3 transcript with word timestamps (Bahasa Melayu).
2. `vad.py` → `edl.py`: detect silences; keep-ranges (with retakes, repeats and wrong facts removed) plus pause tightening, giving the edit decision list.
3. Cut `cut.mov` from the EDL (ffmpeg trim/concat), clean the voice (highpass, denoise, EQ, compressor), then re-transcribe the edited audio for synced subtitles.
4. `render.py`: green-screen key (`key.py`), TikTok-watermark inpaint, branded set + B-roll backgrounds, animated cards (`gfx.py`), word-highlight captions, brand bug, lower third, outro. Run it in 4 parallel frame ranges.
5. `music.py` (original synth music bed), `sfx.py` (whoosh/pop/ding/impact cued to graphics). Mix with ducking and loudnorm to −14 LUFS.
6. `cover.py`: TikTok and Facebook covers.
