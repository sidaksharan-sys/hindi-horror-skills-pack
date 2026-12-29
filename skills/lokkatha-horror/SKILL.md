---
name: lokkatha-horror
description: Makes Hindi/Hinglish AI horror story videos (vertical reels/shorts). Use when the user says "setup this skill", "new story", or gives a voice file for a horror video. Suggests original folk-horror story ideas, writes the voiceover script, and renders the final video from the user's voice file.
---

# Lokkatha Horror (by Techby_Anuj)

Turns an original horror story into a 1080x1920 video: illustrated scenes, characters, word-by-word captions synced to the voice, ambient sound and jump-scare stingers.

## 1. Setup  (user says: "setup this skill")
1. Run `python setup.py` in this skill folder.
2. If it prints `READY`, tell the user setup is done. If ffmpeg is missing, tell them to install it (Windows: `winget install Gyan.FFmpeg`) and run setup again.
3. Create the workspace folders `stories/` and `output/` in the user's project folder.

## 2. New story  (user says: "new story")
Suggest **5 original** horror story ideas in Hinglish (Roman letters). For each give: a catchy title, a one-line hook, the setting, and the twist. Style: Indian folk horror (gaon, haveli, kuan, raat, purani maanyataayein), a 60-second story with one strong rule that gets broken and a twist ending.

Rules for ideas and scripts:
- Everything must be **original**. Do not retell or copy existing creepypastas, films, books or other creators' scripts.
- No real people, real brands, real places or real incidents. No gore, sexual content, violence against children, or hate toward any community or religion. Scary through atmosphere, not blood.
- Do not promise virality. These are story ideas in a style that tends to work for short horror, nothing more.

Ask the user to pick a number.

## 3. Script  (after the user picks a story)
Write about 60 to 75 seconds of narration (roughly 130 to 170 Hindi words), first person, short punchy lines, a hook in the first line, a slow build, and the scare on the last 1 to 2 lines.

Save it as `stories/<slug>/script.json` using `templates/script_example.json` as the exact format:
- `characters`: 2 to 3 characters with colors. Set `"ghost": true` for the ghost.
- `lines`: each line has `text` (Roman Hinglish, used for captions), `voice` (the same line in Devanagari, used for the voiceover), `location` (`room`, `courtyard`, `well`, `door`, `road`), optional `character` (null for an empty establishing shot), `expression` (`calm`, `scared`, `shock`, `creepy`, `cry`), optional `"scare": true` (max 2 per video), optional `"tension": true` for slow heartbeat lines.
- Keep every line under 14 words so each caption row stays readable.

Also write `stories/<slug>/voiceover.txt` containing all `voice` lines joined with new lines.

Show the user the script and tell them: copy voiceover.txt into ElevenLabs, generate the voice, download the mp3, then send the file here.

## 4. Voice file received
When the user attaches a voice file (mp3 or wav):
1. Save it as `stories/<slug>/voice.mp3`.
2. Run:
   `python scripts/render.py stories/<slug>/script.json stories/<slug>/voice.mp3 output/<slug>.mp4`
   (add `--preview` first for a 6 second test; rendering a full video takes several minutes, use `--fps 24` if the computer is slow).
3. Tell the user where the video is saved.

## 5. Changes
- Characters: change colors or add characters in the `characters` block of script.json, then re-render.
- Different scenes: change `location` or `expression` on any line, then re-render.
- Captions are timed from the pauses in the voice, so keep the voice file clean (no music) and tell the user to regenerate the voice if the script changes.
