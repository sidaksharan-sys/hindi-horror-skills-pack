---
name: hindi-horror-voice-pack
description: Hindi horror voice clone references, ElevenLabs Bunty voice samples, Sarvam/Fish Audio TTS templates, procedural & MP3 horror SFX, and Devanagari caption fonts. Use when generating Hindi horror voiceovers (Bunty clone or multi-speaker horror narration), mixing horror SFX/drones at -14 LUFS, or burning bold Devanagari captions.
---

# Hindi Horror Voice & SFX Pack

All user-collected voice packs, clone references, horror SFX, and caption fonts in one reusable skill.

## Included Assets

### 1. Bunty Voice Clone References (`voices/`)
- `voices/bunty_ref.wav` + `bunty_ref.txt` + `bunty_ref.rvq` — Crisp conversational/reel Bunty reference audio & transcript for Fish Audio `s2-pro` (`VoiceStudio` / OpenAudio).
- `voices/bunty_horror_ref.wav` + `bunty_horror_ref.txt` + `bunty_horror_ref.rvq` — Slow, low-pitched, intense Hindi horror storytelling reference for Fish Audio `s2-pro`.
- `voices/elevenlabs_bunty_clips/` — Original ElevenLabs Bunty samples (`bunty_funny_best_friend_1..3.mp3`, `bunty_reel_king_1..2.mp3`).
- ElevenLabs Bunty Voice ID (use with `ELEVENLABS_API_KEY` env var): `FZkK3TvQ0pjyDmT8fzIW`.

### 2. Horror SFX & Procedural Audio (`sfx/`)
- `sfx/siren_head.mp3`, `sfx/siren_head_short.mp3`
- `sfx/crying_main.mp3`, `sfx/rage_main.mp3`, `sfx/scream_main.mp3`
- `sfx/generate_sfx.py` — Pure-Python procedural sub-bass drone, wind gust, heavy breathing, knocks, footsteps, and horror mix generator.

### 3. Caption Fonts (`fonts/`)
- `fonts/NotoSansDevanagari.ttf` — Clean bold Devanagari UI/caption font for word-highlighted Hindi captions.
- `fonts/khand-hindi.ttf` — Condensed bold Devanagari display font for Reel cover headlines.

### 4. Ready TTS & Audio Templates (`scripts/`)
- `scripts/tts_templates.py` — Sanitized examples for:
  - Fish Audio `s2-pro` zero-shot Bunty cloning using `voices/bunty_horror_ref.wav` (`FISH_API_KEY`).
  - Sarvam AI `bulbul:v4-flash` pure Devanagari multi-speaker horror (`ratan_hi_latenight`, `roopa_hi_narration`, `mukul_hi_suspense` via `SARVAM_API_KEY`).
  - Warm horror EQ + cathedral reverb FFmpeg processing targeting `-14 LUFS`.

## Best Practices for Pure Hindi Horror TTS
- Always send **pure Devanagari script** to TTS engines (never Romanized Hinglish, which causes English/Nepali-like mispronunciations).
- Use `bunty_horror_ref.wav` + `bunty_horror_ref.txt` when calling Fish Audio `s2-pro` for slow spine-chilling narration.
- Never hardcode API keys; always load `FISH_API_KEY`, `SARVAM_API_KEY`, or `ELEVENLABS_API_KEY` from environment variables.
