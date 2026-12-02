# Proton S70 testimonial – edit pipeline

Scripts used to produce the 9:16 1080x1920 testimonial reel (source footage and the
rendered video are not stored in this public repo).

1. `sdr.sh` – iPhone HLG HDR -> SDR (tone-map + colour correction), 30 fps intermediates
2. `asr.py` – Malay transcription with word timestamps (faster-whisper) for subtitles
3. `track.py` + `platedet.py` – number-plate detection + bidirectional CSRT tracking
4. `edl.py` – cut list (only genuine statements, pauses removed)
5. `gfx.py` / `render.py` – plate blur, punch-ins, animated subtitles, graphics, CTA
6. `music.py` / `audio.py` – original synthesized music bed, voice clean-up, ducking, -14 LUFS
7. `songbed.py` / `audio2.py` – Bang Taf song: vocals separated (UVR MDX-Net), instrumental under the
   interview, sung "Lulus ke lulus, konfomer lulus" gated in at the CTA; voice -16 LUFS, bed -31 LUFS, final -14 LUFS
