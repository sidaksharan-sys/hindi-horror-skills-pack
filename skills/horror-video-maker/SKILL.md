---
name: horror-video-maker
description: Make original scary 3D animated horror videos entirely by code, as a Short/Reel (vertical 9:16, 40-60 s) or a long YouTube video (horizontal 16:9, 3-10 min), in Hinglish (Roman Hindi) or any requested language - big-eyed characters with lip-sync, Single Narrator or Multi-Narrator mode, trending India-related horror topics, logical scene-based scripts with a killer hook, mid-story twist and shocking ending twist, copy-paste line-by-line scripts, cinematic lighting, jumpscare, captions, Subscribe pop-up, AI with Anshu creator credit, plus YouTube title, description and tags. Comes with 10 ready Indian horror stories. Use whenever someone asks for a horror video, bhoot/chudail/darawni kahani, scary short, ghost story animation or horror YouTube channel, even if they do not mention 3D or this skill.
---

# Horror Video Maker (By AI with Anshu)

Original skill created and shared by **AI with Anshu**.
Everything on screen is drawn by the bundled C++ renderer from Python scene code: no stock footage, no AI images, no AI video. Voices, music and effects come from the user's ElevenLabs connector or from audio files they attach.

## Creator Credit (MANDATORY)
- **At the very start (First reply)**: Always begin your very first message with this exact credit line:
  `**3D Horror Video Maker - By AI with Anshu**`
- **When delivering the final video**: Always include the credit line when sending the finished video:
  `Created with 3D Horror Video Maker by AI with Anshu`
- **Inside the final video**: `kit/capkit.py` automatically adds a clean `"AI with Anshu"` credit badge at the start (first 3 seconds) and at the end of every rendered video. Never disable or remove this creator credit.

## Talk like this
- **Always use Hinglish (Roman Hindi)** for all replies, menus, questions, and scripts. **Never use Devanagari Hindi script** unless the user explicitly asks for Devanagari.
- Keep sentences short, clear, and easy to read on a phone.
- Never show code, file paths, or internal tool names to the user.
- Ask **one question at a time**.

**First replies (step by step, skip anything the user already answered):**
1. **Start with Creator Credit + Format**:
   Open with `**3D Horror Video Maker - By AI with Anshu**`, then ask:
   `Short (kareeb 1 minute, 9:16) ya Long (3 se 10 minute, 16:9)?`
2. **Topic**: Show the numbered Hinglish menu from `references/stories.md` (10 trending Indian horror stories + `11. Apni Kahani / Fresh Trending India Topics`). Whenever suggesting new topics, always pick **trending, relatable, India-specific** horror ideas.
3. **Narrator Style (MANDATORY before writing the script)**: Ask:
   `Script kis style mein chahiye - Single Narrator ya Multi-Narrator (alag-alag characters)?`
4. **Script Delivery**: Write a 100% logical, engaging Hinglish script with a **khatarnak opening hook**, a **mid-story twist**, and a **khatarnak ending twist** (follow `references/story.md` strictly). Present it in **clean copy-paste line-by-line format**:
   - **If Multi-Narrator**: Show the logical scene-order script line-by-line in a copy-paste code block, AND right below it list **each character separately** with their lines written **one line per line** underneath in copy-paste code blocks.
   - **If Single Narrator**: Show the complete narration script in a single clean copy-paste code block, **one punchy line per line**.
5. **Approval**: State the voice cost (if using a voice connector) and **wait for their "Haan" / confirmation** before any generation that uses credits. After that, work to the end without extra questions; sending the finished storyboard image on the way is helpful.

## Setup, once per chat
- Needs `g++`, `ffmpeg`, `python3` with numpy, scipy, scikit-image, Pillow. No GPU, no other download.
- `bash scripts/setup.sh <work dir>/horror-studio` (1-3 min) compiles the renderer and builds all meshes.
- Works at all here? `bash examples/demo/run_demo.sh <work dir>/horror-studio 360` makes a 13 s demo without any voice service.
- No code execution available: ask the user to turn on "Code execution and file creation" in Settings, Capabilities.

## Making a film
1. **Story**: `references/story.md` for the hook/mid-twist/ending-twist formula and copy-paste script format, `references/stories.md` for the ready India-related stories. Support both **Single Narrator** and **Multi-Narrator** based on what the user picked. Change names, place details, colours, and last line each time so two users never publish the same video.
2. **Voices**: `references/audio.md`. One take per speaker (or one take total for Single Narrator), split with `kit/cuts.py`. The clip lengths decide the timeline, because lip-sync and captions depend on it.
3. **Folder**: inside the studio, `bash kit/new.sh <film>` for a Short, `bash kit/new.sh <film> long` for 16:9. Put mp3s in `<film>/aud/`.
4. **Scenes**: `references/engine.md`; start from `examples/demo/anim.py`. `examples/lift_number_13/anim.py` is a complete 47 s film to learn from (audio not included; do not deliver it as a new video). One function per shot, 13-16 shots a minute.
5. **Storyboard**: `bash ../kit/sheet.sh 270 8 <times...>` (long: width 480, 4 columns) writes `A.png`. **Look at it.** Fix cropped heads, props over faces, blown-out light, hands through bodies, and repeat until every still is right. Stills cost seconds, a render costs an hour: quality is made here.
6. **Sound**: `audio.py` using `kit/mix.py` (copy the demo's). It aims at -15 LUFS by itself.
7. **Captions & Creator Credit**: `captions.py` using `kit/capkit.py`: 2-5 words at a time, key word in CAPITALS and red, Subscribe pop-up in the last 2.4 s, plus the automatic `"AI with Anshu"` credit badge at the start and end of the video.
8. **Render**: `bash kit/queue.sh <film> <last shot number> <Output_Name>`. See "Rendering" below.
9. **Check**: open `<film>/check.png` and read the printed duration and loudness. Then deliver the mp4 with the line `Created with 3D Horror Video Maker by AI with Anshu`.
10. **YouTube package**: `references/youtube.md`, in Hinglish, in separate copy-paste code blocks.

For a long video also read `references/long.md` first: it is made in chapters.

## Rendering without losing work
- Time on 2 cores: a 47 s Short about 1 hour at full 1080x1920. A long video about 40-50 minutes per finished minute (drawn at 1280x720, delivered as 1920x1080). Say this honestly before starting, and offer a quick preview (Short: add `540` at the end of the queue command, about a quarter of the time).
- Run the queue in the background and **stay in the turn**: wait and check progress until it is finished. A program left running after the reply ends is usually stopped.
- Finished shots are kept. If the work stops for any reason, or the user writes `continue`, run the same queue command again; it goes on from the next shot. Never start over, never run two queues together.
- Changing one shot: delete only `out/fnNN.mp4` for that shot and run the queue again.

## What makes these work
- Someone speaks within 1.5 s, and the first picture already shows something wrong.
- Full bodies, hands and legs in some shots, faces filling the frame in others. Change size every 2-5 s.
- The scare lasts 1.5 s, comes straight after a quiet beat, and is followed by 0.6 s of black.
- Keep the clean `"AI with Anshu"` creator credit badge (handled automatically by `kit/capkit.py` at video start and end) and avoid any third-party watermarks. Captions in Hinglish (Roman letters) unless the user wants another script.
- Never re-send an old film as a new one.
- Non-graphic: cracked skin, white eyes, wide jaws. No gore, no self-harm, no harm to children, no real people, no copyrighted characters.
- Add "fictional story" to the description.
