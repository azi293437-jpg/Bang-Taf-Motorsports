# BANG TAF – Proton Saga MC3 (TikTok / Reels)

**Final video:** `BangTaf_ProtonSaga_MC3_TikTok.mp4`. 1080×1920 (9:16), 30 fps, 89.4 seconds, H.264 + AAC.

## Files

| File | Contents |
|---|---|
| `BangTaf_ProtonSaga_MC3_TikTok.mp4` | Final video with subtitles, CTA, music and SFX |
| `BangTaf_ProtonSaga_subtitle_MS.srt` | Malay subtitles (word-level timing), for upload as a separate caption |
| `audio_vo/Scene1..6_VO_BangTaf.wav` | VO for each scene separately (ElevenLabs voice "Bang Taf Ai"), 48 kHz |
| `audio_vo/Full_Mix_VO_Music_SFX.m4a` | Final audio mix |
| `project/` | Edit scripts (ffmpeg), ASS overlay, timeline; `comp.py`/`comp5.py` composite the poster MC3 car; `keyframes/` holds the MC3 start frames |

## Scenes

| Scene | Time | Visual |
|---|---|---|
| 1 | 0:00–0:09.7 | Apartment parking: engine won't start, close-up on the engine → his disappointed face |
| 2 | 0:09.7–0:22.0 | Workshop: mechanic inspects the car → long bill, money, calculator |
| 3 | 0:22.0–0:36.2 | Rain on the roadside: phones for help → family waiting at home, coin jar nearly empty |
| 4 | 0:36.2–0:50.6 | Proton showroom: Bang Taf greets the customer → Bang Taf with the MC3 Saga from the poster (white flash + whoosh), then a closer shot |
| 5 | 0:50.6–1:07.9 | MC3 Saga (same car as the poster) driving on a KL road → family happy inside the car |
| 6 | 1:07.9–1:29.4 | Bang Taf speaks to camera (close crop), CTA "KOMEN SAGA" + "HUBUNGI BANG TAF", ends on the MC3 hero shot with the brand end card |

## Notes

**Car**
- The car is the **Proton Saga MC3**, dark metallic slate blue, taken **directly from your Scene 4 poster**.
  - The poster text was removed with AI, then the original car pixels from the poster were pasted back so the car is identical to the poster.
  - That frame was then animated with slow camera movement (Kling 2.5 Turbo), so the car design does not change.
  - The Scene 5 driving shot uses the same car (cut out from the poster) composited onto the road and then animated.
  - In the Scene 5 cabin shot, the bonnet colour was graded to match the slate blue.
  - In Scene 6 the shots of Bang Taf are cropped so the older-model car in the background is out of frame.
- The old grey car in Scenes 1–3 is the customer's old car.

**Logo**
- The Bang Taf Motorsport logo (from the Drive folder "Logo Btm") is cut out from its carbon background (`project/logo_cut.py`).
- It appears as a small watermark in the top-right corner for the whole video.
- On the end card it appears large at the top, replacing the "BANG TAF" text, with "PENYELESAI MASALAH KERETA ANDA" underneath.
- The original logo is only 365×259 px. For a sharper logo, send a larger version (PNG, at least 1000 px wide) and I'll swap it in.

**Characters**
- Bang Taf is based on the Scene 4 and Scene 6 posters, not the old 360 sheet.

**VO**
- VO is from the ElevenLabs "Bang Taf Ai" voice (`eleven_multilingual_v2`).
- Sped up 1.16× and silence trimmed so the total stays within 90 seconds.

**Lip sync**
- Bang Taf's mouth is animated naturally (Kling).
- No lip sync was done to match the VO word for word.

**Claims**
- No prices, monthly instalments, specs or promotions are shown.
