---
name: horror-story-studio
description: Build complete true-horror animated stories (16:9 USA/UK/Europe documentaries, or 9:16 Hindi/Hinglish Shorts in the supplied painted-plate reference style) in a cinematic style of painted empty backgrounds plus detailed code-made 2D characters: auto-suggest 10 viral topics, write ElevenLabs and Google AI Studio multi-speaker scripts with 10-second hooks, storyboard every shot, generate empty 16:9 Nano Banana backgrounds only, create all characters/trains/creatures/props through code, animate expressive articulated characters with layered parallax and cinematic camera moves, process voiceover and horror audio, render in 1–2 minute parts, and deliver a StickBait-style 1280x720 thumbnail plus full YouTube SEO kit. Use for Western horror stories, scary animated documentaries, horror scripts, storyboards, part-by-part rendering, horror thumbnails, and SEO kits.
---
# Horror Story Studio

An end-to-end production system for viral USA, UK, and Europe true-horror animated documentaries. Preserve the reference videos' visual language (measured in the "Measured Reference Style Spec" section below): cinematic painted atmospheric backgrounds generated as empty plates, detailed human-like stylized 2D characters drawn entirely in code, expressive articulated motion, layered depth and parallax, purposeful camera framing, dramatic lighting, and polished horror audio. Nano Banana generates backgrounds only. Every character, train, vehicle, creature, prop, graphic element, and animation is created programmatically. Choose a Format Profile (L or V, see below) at onboarding, render in parts, then deliver the complete thumbnail and SEO package.

**READ FIRST — REFERENCE FILES:** The reference videos are in `references/videos/`. Use the keyframes in `references/keyframes/` if your environment strips MP4 files. Roles: REF_A = primary character + painted-plate reference; REF_C = lighting / camera / reveal reference; REF_B = flat chunky cartoon, a NEGATIVE example for character design (it breaks Rule 3) — never copy its character style. If any older instruction in this file mentions `22247.mp4` or `21978.mp4`, read it as REF_A (character) and REF_C (cinematic) respectively.

## When to Use

- User activates this skill or asks to start a new USA, UK, or Europe horror storytelling video or asks for viral horror topic ideas.
- User requests a non-robotic ElevenLabs or Google AI Studio multi-speaker scary story script with voice style notes, a 10-second hook, and dialogue beats.
- User wants a movie-grade shot-by-shot horror storyboard or wants to render a horror story part by part (1 to 2 minutes per part).
- User uploads a voiceover WAV/MP3 or asks to animate a scary lookout tower, haunted house, forest chase, or paranormal encounter with coded characters, 3D camera angles, and horror SFX/BGM.
- User asks for a ready-to-upload StickBait-style 1280x720 horror YouTube thumbnail and full Title/Description/Tags SEO kit.

## Core Locked Production Rules

Follow these locked visual and production standards on every video. The story, topic discovery, script formula, voiceover options, audio workflow, part length, thumbnail packaging, and SEO deliverables below remain unchanged unless the user explicitly asks otherwise.

1. **Interactive Onboarding First:** Whenever this skill is triggered without a topic and target duration, immediately present **10 viral USA, UK, and Europe true-horror topics** in a clean table (`# | Viral Video Title | 2-4 Word Thumbnail Text | Real-World Twist`), then ask the user to pick a topic (or share their own), confirm total duration (split into 1 to 2 minute parts), and confirm voiceover source (ElevenLabs, Google AI Studio multi-speaker WAV, or SFX/BGM-only demo).

2. **Nano Banana Scope — EMPTY BACKGROUNDS ONLY:** Use Nano Banana strictly to generate cohesive empty 16:9 environment plates. Examples: empty train compartments, railway platforms, station exteriors, forests, roads, houses, corridors, rooms, cabins, bridges, landscapes, and skies. Every prompt must explicitly say: `completely empty environment, no people, no human figures, no silhouettes, no creatures, no animals, no vehicles, no trains, no props, no text, no letters, no logos`. Do not ask Nano Banana to create the train, characters, monsters, props, or any foreground story subject. Generate backgrounds with a consistent cinematic palette and enough clean space for coded characters to be composited. Inspect each generated image; reject it if it contains accidental people, figures, vehicles, lettering, or unwanted objects. Crop the bottom-right 9% only if a visible watermark is present and cropping does not damage the composition; never crop blindly.

3. **STRICT HUMAN-LIKE CHARACTER DESIGN (NON-NEGOTIABLE):** Use the user's newly supplied character-reference video `22247.mp4` as the primary standard for character appearance, while using `21978.mp4` for the broader cinematic environment and visual language. Characters must look like carefully illustrated human beings in a polished 2D animated documentary—not stick figures, emoji people, primitive geometric cartoons, or flat icon characters. Preserve a stylized 2D look; do not turn them into photorealistic people or generic Pixar/3D characters. Every principal human character must have:
   - **Believable human proportions:** clearly defined head, neck, shoulders, ribcage/torso, waist, pelvis, upper/lower arms, wrists, hands, thighs, knees, calves, and feet. Use coherent anatomy and natural joints; avoid oversized circle heads, tiny featureless bodies, detached limbs, tube-like arms, and mitten/circle hands.
   - **A fully designed face:** shaped skull and jaw, forehead, ears, visible nose bridge/tip/nostrils as appropriate to the style, defined lips and mouth interior, cheek structure, chin, and clearly placed eyes. Eyes must have iris/pupil/highlights and eyelids; eyebrows must be separately articulated. Facial features must remain readable in medium shots and close-ups.
   - **Designed hair, not a cap shape:** build a deliberate hairstyle from multiple layered locks/clumps with a clear hairline, silhouette, highlights and shadow. Hair must not be represented as one plain dark semicircle or featureless blob.
   - **Detailed natural clothing:** garments must have designed collars, cuffs, seams, hems, layered construction, folds, tension/compression wrinkles at elbows/waist/knees, material-specific shading, highlights and contact shadows. Clothing should fit the body and move with its joints.
   - **Real hands and feet:** show palm structure, thumb and separated fingers when visible; fingers must bend and grip props plausibly. Feet/shoes must have clear shape and ground contact. Do not substitute simple circles for hands or feet in hero shots.
   - **Illustrative finish:** clean controlled linework, varied line weight, smooth curves, layered color planes, subtle gradients, ambient/cast shadows, highlights and restrained texture. Characters must be visually rich enough to stand beside the detailed cinematic backgrounds without looking like stickers pasted on top.
   - **Consistent model identity:** create a character model sheet before animation with front, side and three-quarter views; full-body proportions; face close-up; hair and clothing details; palette; and expression set. Reuse the same model geometry, proportions, hairstyle, clothing and facial landmarks across all shots. Do not redesign the character from scene to scene.
   - **Mandatory rejection rule:** if a preview looks like a stickman, basic circle-head cartoon, emoji, flat icon, crude geometric puppet, or has unclear facial anatomy/hair/hands/clothing, reject and redesign it before rendering. Do not accept a weak character just because the background looks cinematic.

4. **Reference-Matched Visual Style (LOCKED):** Match the user's supplied reference videos: use `22247.mp4` as the primary character-design reference and `21978.mp4` as the broader cinematic environment/composition reference. Preserve cinematic realistic-looking illustrated environments paired with detailed, human-like stylized 2D characters made entirely by code. Do not switch to Pixar-style 3D characters, photorealistic AI characters, generic stick figures, crude primitive shapes, or a slideshow. The intended look is a polished animated documentary: detailed background art, believable human anatomy, clearly defined facial features, designed hair and clothing, expressive faces, controlled outlines, rich but restrained color, dramatic light and shadow, and carefully composed frames. Maintain one consistent character-design language throughout the entire story.

5. **100% Code-Created Foreground Assets:** Draw every character, train, car, creature, animal, prop, weapon-like fictional story prop, furniture item, and foreground object programmatically. Use Python with `pycairo`/Cairo, NumPy, OpenCV, and other available drawing libraries as appropriate. Use anti-aliased vector paths, Bezier curves, layered shapes, gradients, highlights, texture, and contact shadows. Never build characters from a few crude circles and rectangles. Never use Nano Banana for characters or foreground assets.
   - **Character model sheets:** Before animation, define each recurring character's front/side/three-quarter views, height, proportions, face, hair, clothing, color palette, and distinguishing details in code. Keep the design consistent across shots.
   - **Articulated anatomy:** Build head, neck, torso, pelvis, upper/lower arms, hands, thighs, shins, and feet as connected components with stable pivot points. Arms must connect at shoulders; legs must connect at hips and knees. Use rounded joins/caps where appropriate. No disconnected limbs, floating hands, sliding feet, or body parts that change size between frames.
   - **Expressive acting:** Animate brows, eyelids, pupils, mouth shapes, head turns, shoulders, hands, posture, breathing, blinking, fear reactions, hesitation, and purposeful gestures. Expressions must match the voiceover and story beat.
   - **Train and vehicle construction:** Build trains and vehicles from code-drawn layered geometry with consistent proportions, windows, doors, wheels, headlights, reflections, and perspective. Animate wheel rotation, track movement, parallax, light passes, and environmental interaction. Never use a generated train image as the train itself.

6. **Cinematic 2.5D Camera and Composition:** The visual style is not a demand for full 3D modelling. Use a layered 2.5D pipeline where it gives the best result: separate background planes, midground structures, foreground objects, characters, and atmospheric overlays. Create depth through scale changes, perspective, occlusion, parallax, camera pans, tilts, dolly-like pushes, controlled zooms, and foreground wipes. Use OpenCV perspective transforms only where they improve the shot; do not label a flat warp as true 3D. Use Blender or a genuine 3D renderer only when a shot genuinely needs it and the environment supports it. Never force a 360-degree orbit if the source assets cannot support a believable orbit.
   - Use deliberate shot variety: wide establishing shots, medium two-shots, over-the-shoulder framing, close-ups, extreme close-ups, low angles, high angles, Dutch angles, POV shots, inserts, reveal shots, and motivated whip-pans.
   - Every camera move must serve a story beat. Avoid random zooming, constant camera shake, repetitive train-side shots, and static backgrounds that make the video feel like a slideshow.
   - Use layered parallax with different movement speeds for foreground, midground, and background. Keep perspective and screen direction consistent.
   - Compose for 16:9. Keep faces, hands, and important story clues clear of frame edges and avoid accidental clipping.

7. **Physical Blocking and Scene Continuity:** Every character must interact convincingly with the environment. A seated character must align with the chair and table; hands must rest on or hold the intended objects. A standing character's feet must meet the floor with contact shadows. Characters must enter and exit through plausible paths, look toward the correct person/object, and maintain screen direction. Props must remain in the correct hands and positions between cuts. Do not let radios, flashlights, phones, or other props cross eyes or faces. Keep all diegetic UI clear of borders.

8. **Subtitles — depends on Format Profile:** In Profile L (16:9 documentary) never burn bottom captions or transcript text onto the video; only allow story-relevant diegetic UI (radio frequency, phone notifications, CCTV timestamps, case files) and a final smash-cut title card when appropriate. In Profile V (9:16 Shorts matching the references) burned-in word-chunk captions are REQUIRED and must follow the caption spec in the Measured Reference Style Spec.

9. **Chunked 1 to 2 Minute Part Rendering, Fast Caching & MP4 + ZIP Delivery:** Render long stories in 1 to 2 minute parts at the Format Profile resolution (L: 1920x1080, V: 1080x1920; the references are 720x1280, so never go below that), 30fps, H.264 using `ffmpeg`. Cache reusable backgrounds, character rigs, and completed shots so revisions do not require rerendering everything. Always deliver each final rendered video as a direct `.mp4` preview and a clean `.zip` bundle when file delivery is supported.

10. **Automated Final 1280x720 StickBait-Style Thumbnail & Full YouTube SEO Kit:** Automatically deliver a verified, ready-to-upload **1280x720 YouTube thumbnail (`thumbnail.png`)** plus the complete YouTube SEO Package (3 viral titles + pick #1, upload-ready description, timestamped chapters, pinned comment question, tags, and hashtags) at the end of every finished video or whenever requested.

11. **Quality Gate — DO NOT RENDER THE FULL PART BEFORE PREVIEWS PASS:** For every new scene type and character rig:
   - Render a short 3–5 second preview containing the actual background, coded character(s), props, lighting, and camera movement.
   - Inspect at least a wide shot, a medium shot, and a close-up keyframe.
   - Check character consistency, connected anatomy, clean silhouettes, correct perspective, contact shadows, facial readability, hand/prop contact, no clipping, and no accidental text.
   - Fix the code and rerender previews until the scene passes. Do not hide a failed preview by adding more effects.
   - Only then render the full 1–2 minute part. After rendering, inspect representative frames from the beginning, middle, and end.

## Format Profiles (ask at onboarding with the topic and duration)

- **Profile L — 16:9 documentary (original default):** 1920x1080, USA/UK/Europe stories, English, zero subtitles, shot beats 4–8 s, 1–2 minute parts, ElevenLabs / Google AI Studio voices.
- **Profile V — 9:16 Shorts (matches the supplied reference videos):** 1080x1920 (references are 720x1280), 30 fps, Hindi/Hinglish or the user's language, burned-in word-chunk captions (spec below), single part of 40–120 s, shot beats 1.5–4 s, ends on a hook/cliffhanger. Nano Banana plates are 9:16 instead of 16:9; the "empty environment" prompt sentence in Rule 2 is unchanged.
- Everything else (locked rules, quality gate, audio workflow, SEO kit) applies to both. For Profile V the thumbnail is still 1280x720 for the YouTube watch page.

## Measured Reference Style Spec (from REF_A and REF_C; match these, do not copy their story, characters or exact shots)

Measured from the files: 720x1280, 30 fps, H.264 + AAC 44.1 kHz stereo, integrated loudness about -14 LUFS in all three references (master to -14 LUFS, true peak no higher than -1 dBTP).

**Backgrounds (Nano Banana plates)**
- Hand-painted gouache/watercolor look with visible ink contour lines, paper grain, damp-wall stains, cracked plaster, worn wood. Interiors of a modest village home. It reads as a painting, not a 3D render and not photoreal.
- REF_A palette: desaturated cool slate/teal greys (dominant roughly #151315, #222426, #373a3e, #535155), one deep crimson accent (about #3e1c25), pale light shafts (about #d2cfc8). Cold moonlight through a barred window with dust-ray shafts.
- REF_C palette: near-black warm browns (#030303, #141010, #2c211c, #463530) with navy clothing (#141b29, #202b45) and a small amber practical light (about #cab486): stove flame, oil lamp (diya), lantern. Warm light only from in-world sources.
- Plates must have a dark vignette, strong value contrast, and clear empty zones where characters will sit (pillows, doorway, stove side, stair mouth). Objects that must occlude a character (blanket, window bars, curtain, door frame, table edge) are part of the plate or cut as a separate coded occluder layer so characters sit INSIDE the scene.

**Characters (code-drawn, must stand beside those plates)**
- Stylized, not realistic: oval head with a slightly large cranium, long slim neck, narrow sloping shoulders, slender limbs. Thin dark contour line with mild weight variation. Soft airbrushed shading inside flat colour planes (cheek blush, under-eye shadow, soft jaw shadow), not hard cel bands only.
- Face: large almond eyes with upper-lid line, iris, pupil, white catch-light and visible sclera; separate arched brows; single-line nose with small nostril ticks; small lips with a lighter lower lip; ears with inner line. Tears are a thin translucent streak with a highlight. Adult male: stipple dots for stubble plus a thick moustache shape. Adult female: bindi and sindoor line, gold earrings, bangles (stacked thin coloured rings at the wrist), long braid or loose strands.
- Hair: solid dark mass with fine lighter strand lines at the hairline and a few loose strands crossing the forehead; the horror reveal uses long loose hair across the face.
- Clothing: simple garments with collar, placket, buttons, a few long fold lines, one rim-light edge. Saree has a bold border stripe and pallu drape.
- Hands: long separated fingers, thumb articulated, knuckle and nail hints, bangles at the wrist. Hands are used heavily as inserts (touching a cheek, gripping a shoulder, reaching from under a bed, holding a knife).
- Rim light: warm orange edge glow on the side facing a lamp or stove (REF_C); cool blue-white edge from the window (REF_A). Rim colour must come from the plate's actual light source.

**Why the references look good (and why it is feasible in code):** they hide hard animation behind shot design. Use this grammar: face extreme close-ups with shifting gaze; back views of a character at work; hands-only and feet-only inserts; heads resting over a blanket occluder; a character's shadow thrown on a wall; low POV from under furniture; a framed-portrait insert with garland and lamp; a slow push-in on a still face; the final uncanny reveal as a hard cut or fast push to a wide-eyed grin with strands of hair across the face. Avoid long full-body walk cycles; show entrances through doorways, behind bars, or as legs only.

**Animation language (measured at 10 fps strips)**
- Face states change in 2–4 steps: open, half-lid, closed, plus separate gaze direction, brow height, mouth shape and tear. Blinks and eyelid droops are on separate timing from gaze. Gaze moves smoothly over about 0.5–1 s, with brows leading by a frame or two.
- Bodies stay mostly still: breathing, small head tilt, hand moves. Motion budget goes to the camera: continuous slow push-ins (REF_C), small handheld drift, parallax between plate and foreground occluder.
- Light is animated: flicker on flame, a slow drift on light shafts, a soft pulse on the reveal.
- Hard cuts are on the narration beat; REF_A averages about 2.4 s per shot, REF_C holds longer on continuous camera moves with a visual beat roughly every 2–3 s.

**Captions (Profile V only; measured on REF_A / REF_C)**
- Condensed heavy sans in ALL CAPS (Anton or Impact style), white fill, thick black outline plus soft drop shadow, 1–4 words at a time that change on each spoken phrase.
- Centered horizontally, baseline zone at about 80–82% of the frame height (rows about 1005–1047 of 1280), cap height about 42 px at 720x1280 (scale proportionally), never over the eyes of a face.
- Key dread phrases switch to warm yellow (about #FFD426) for emphasis. A short red ALL-CAPS title may sit top-left for the first ~2 s.
- The captions must match the spoken words exactly and be timed from the final remapped voiceover.

**Negative example — REF_B:** flat, chunky, emoji-like cartoon men with HUD counters and infographic cards. It is acceptable only as a pacing/structure example for Profile V (rule card, counter, escalating cliffhanger, "comment for Part 2" end card). Never use its character style; it is exactly what Rule 3 rejects.

**Honest fidelity warning for the coding agent:** the painted plate texture comes from Nano Banana, but the characters' soft airbrush shading, stipple stubble, hair strand lines and tears must be built in code with gradients, noise textures and layered Bezier shapes. Budget the effort for 3 hero character rigs at most, and invest first in head, eyes, brows, hands and one clothing set. If a rig does not reach the REF_A face quality in a still preview, do not animate it; keep redesigning (Rule 3 rejection rule).

## Workflow Steps

### Step 1: Topic Discovery and Scope Lock

When the user starts a new project without a fixed topic, present 10 high-retention USA, UK, and Europe true-horror or chilling urban-legend story concepts (for example, Appalachian fire lookout towers, Scottish Highlands abandoned estates, rural Montana 911 calls, European night-train disappearances, or UK coastal lighthouse vanishings) with exact thumbnail text and twist hooks.

Ask the user to pick a topic (1–10 or custom), confirm the Format Profile (L 16:9 documentary or V 9:16 Short) and language, confirm target total length (split into 1 to 2 minute parts), and confirm voiceover source. For Profile V, topics may be Indian/Hindi-audience horror instead of USA/UK/Europe if the user says so.

### Step 2: Non-Robotic Viral Horror Script & Voice Style Notes

Write the script divided into clean **1 to 2 minute Part Blocks** using the viral horror documentary formula:

- **10-Second Impossible Real-World Hook:** Open immediately with Year + Real Location (USA, UK, or Europe) + Impossible Horror Premise + High Stakes, followed by a grounded credibility beat.
- **Short Rhythmic Sentences:** Write punchy, conversational, non-robotic prose suited for ElevenLabs or Google AI Studio TTS. Avoid stiff academic phrasing.
- **Narrator Plus Snappy Dialogue Beats:** Alternate 3 to 4 lines of narration with 1 to 2 lines of panicked character or radio dialogue to create natural camera cuts and ECU reaction cues.
- **4-Stage Horror Escalation Ladder:**
  1. Unsettling hint characters brush off logically.
  2. Impossible reveal that shatters safety.
  3. Trapped point of no return with escalating 3D dread angles (shadows, knocks, footsteps, radio whispers).
  4. High-stakes climax encounter (such as a 3D creature rush), real-world aftermath, and a chilling closing beat.
- **Voice Style Notes & Clean Copy Block:** When using Google AI Studio multi-speaker TTS, include crisp style presets for each speaker (cold cinematic documentary Narrator, distorted calm-unsettling Radio/Intercom voice, breathless panicked Character) while keeping the actual spoken TTS block clean and copy-paste ready.

### Step 3: Movie-Grade Shot-by-Shot Storyboard (Per Part)

Before generating assets or rendering a 1 to 2 minute part, design a shot-by-shot storyboard synced to timestamps:

- Change the visual beat or camera composition every 4 to 8 seconds when the story warrants it; do not make arbitrary cuts just to meet a timer.
- For every shot specify: timestamp, narration/dialogue beat, shot size, camera angle/movement, background plate, coded characters/props, character blocking and action, foreground/midground/background layers, lighting, transition, and timed SFX.
- Plan visual variety across wide, medium, close-up, POV, over-the-shoulder, insert, reveal, and reaction shots. Avoid repeating the same train exterior or the same character pose.

### Step 4: Generate Empty Nano Banana Backgrounds

Generate 3 to 6 cohesive 16:9 dark atmospheric backgrounds per part using `image_gen:generate_image`. Maintain a unified dark horror palette (deep teal, slate navy, cold silver moonlight, mist, warm-amber lantern accents). Verify zero people and zero text in every image.

### Step 5: Audio Processing (Gap-Tightening, Radio FX, Lip-Sync & Horror Mix)

When the user uploads a WAV or MP3 voiceover:

- **Auto Silence-Gap Tightening:** Measure exact duration and automatically trim dead narrator pauses (`>0.38s -> 0.28s`) while mathematically remapping all visual cue timestamps so delivery feels tight and cinematic.
- **Diegetic Radio / Phone FX:** Apply bandpass filtering (300–3000 Hz) + walkie-talkie squelch clicks and subtle static to radio or telephone speaker segments.
- **Audio-Reactive Lip-Sync Envelope:** Precompute a per-frame RMS amplitude envelope for character dialogue lines to drive natural mouth opening.
- **Stereo 44.1kHz Horror BGM & SFX Mix:** Synthesize and blend beneath the voiceover using `numpy` + `scipy.signal`: deep dissonant sub-bass horror drone, rising tension strings, location ambience (storm rain, wind, floorboards, distant thunder), timed realistic SFX hits (squelch, footsteps, knocks, accelerating heartbeat, metallic latch scrape, climax sub-boom), mastered with soft-clipping (`tanh`) so dialogue stays crystal clear.

### Step 6: Render the 1 to 2 Minute Part (100% Code-Created Animation)

Build a reliable Python rendering pipeline using `pycairo`/Cairo, `cv2`, `numpy`, and `ffmpeg`. Use the available environment and verify dependencies before choosing libraries. Render 1920x1080 at 30fps, H.264 (`libx264`, `-crf 18`, `yuv420p`, AAC 192k) where supported.

- **Background compositing:** Use only empty Nano Banana environment plates. Layer code-created characters, train, props, foreground elements, atmosphere, and lighting over them. Preserve the background's perspective and lighting direction.
- **Character craft (strict human-like standard):** Create detailed human-like illustrated 2D characters matching `22247.mp4`: believable human proportions; shaped face/jaw; defined eyes with iris/pupils/eyelids, brows, nose, ears and lips; layered individual hair locks; natural clothing construction with folds, seams, collars and material shading; articulated hands with fingers and shaped feet; consistent model-sheet identity. No stick figures, circle-head cartoons, emoji faces, primitive geometry, featureless hair blobs, circle hands, or flat sticker-like characters. Build polished vector characters with carefully designed silhouettes, layered shading, highlights, texture, facial features, eye direction, brows, mouth shapes, and articulated connected limbs. Use smooth Bezier paths, anti-aliasing, gradients, subtle texture, highlights, and contact shadows. The characters should match the supplied reference style, not look like crude stick figures or generic clip-art.
- **Animation quality:** Use rigged pivots and smooth interpolation/easing. Animate anticipation, action, follow-through, settling, blinking, breathing, gaze shifts, hand gestures, weight shifts, and foot placement. Avoid robotic linear movement, frozen faces, sliding feet, disconnected arms, and sudden scale changes.
- **Train/vehicle animation:** Construct trains and vehicles in code. Use coherent perspective, window interiors, wheel rotation, track motion, moving light reflections, passing environment layers, smoke/steam where story-appropriate, and believable acceleration/deceleration. Keep train geometry consistent between shots.
- **Cinematic lighting:** Add controlled gradients, ambient occlusion-like shading, cast/contact shadows, lantern or headlight glow, window light, lightning flashes, fog, rain, dust, film grain, and restrained vignette. Lighting must affect coded characters and props consistently with the background.
- **Camera and depth:** Use layered 2.5D parallax, perspective-aware transforms, dolly-like pushes, pans, tilts, rack-focus simulation where feasible, and motivated motion blur. Use true 3D only when a supported 3D renderer is actually available and required by the shot.
- **Audio sync:** Align character mouth shapes and reactions to dialogue timing. Preserve the existing silence-gap remapping, radio FX, BGM, and SFX workflow in Step 5.
- **Efficient rendering:** Cache unchanged assets and shots. Pipe frames to `ffmpeg` where practical rather than writing thousands of temporary PNGs. Keep intermediate previews and final files organized.

**Mandatory preview before full render:** Export a 3–5 second preview for each new visual setup. Inspect wide, medium, and close-up frames. Correct anatomy, perspective, timing, lighting, character design, and composition before rendering the complete part.

### Step 7: Visual QA and Delivery

Inspect the saved QA keyframes with `view_file` to verify:

- Zero subtitles or transcript text on screen.
- Nano Banana plates contain no accidental people, figures, vehicles, props, text, or logos; remove a visible watermark only when safe cropping is possible.
- Characters match their model sheets and remain visually consistent across shots; human-like facial anatomy, layered hair, clothing detail, hands and feet are clearly defined even in close-ups.
- Arms and legs are connected and articulated; feet have ground contact; hands correctly hold or touch props.
- Train/vehicle geometry, screen direction, perspective, and movement remain consistent between cuts.
- Background, characters, props, lighting, and shadows feel integrated rather than pasted together.
- Camera movement is motivated; no repetitive shots, awkward zooms, or slideshow-like holds.
- No clipping, floating objects, broken anatomy, accidental text, or props crossing faces.

Present the verified MP4 via `google:show_file`, then ask if the user wants any tweaks or is ready for the next part / final Thumbnail & SEO kit.

### Step 8: Automated StickBait-Style 1280x720 Thumbnail & Full YouTube SEO Kit

Automatically generate and deliver the complete upload-ready packaging bundle for every finished story (or immediately when requested):

#### A. StickBait Viral Thumbnail Blueprint (1280x720 `thumbnail.png`)

Never rely on AI-generated text inside Nano Banana. Build every thumbnail programmatically in Python (`pycairo`/`PIL`) over a dark Nano Banana empty background using the proven StickBait high-CTR layout:

1. **40/60 Dark-Left / Focal-Right Composition (or 50/50 Split-Screen Twist):**
   - Left 42%: Heavy black vignette gradient (`rgba(0,0,0,0.92)` fading right) so headline typography pops at mobile size.
   - Right 58%: High-contrast horror focal subject — expressive code-drawn 2D/vector protagonist + looming code-drawn shadow figure with glowing red/amber eyes, eerie uncanny grin, or impossible physical anomaly (or a 50/50 vertical split-screen like `"HE WAS AT WORK."` vs `"SO WHO IS THIS?"`).
2. **2-Color Stacked Impact Typography (2 to 4 Words Max):**
   - Top setup line (1–2 words): Bold ALL-CAPS **Pure White (`#FFFFFF`)** with crisp black drop shadow (e.g., `IT WASN'T`, `DON'T`, `HER EYES`, `IT WAS`, `LOOK AT`, `HE SHOT`).
   - Bottom shock punch line (1–2 words, larger): Bold ALL-CAPS **Blood Red (`#E52222`)** OR **Electric Warning Yellow (`#FFD426`)** with thick black stroke (e.g., `HIM.`, `UNTIE IT`, `TURNED RED`, `BEHIND HER`, `THEIR LEGS`, `STILL ALIVE`).
   - Optional tiny 2–3 word kicker underneath in muted yellow (`...SHE DID`, `...HE WAS ALONE`).
3. **Signature Red Curiosity Circle + Arrow (Optional Zoom Inset):**
   - Draw a bold glowing **crimson circle (`#E52222`, 5–7px)** around the key horror detail (glowing eyes in darkness, shadow behind victim, impossible legs, strange silhouette on stairs) with a curved **crimson arrow** (or circular zoom-in inset magnifier) directing the viewer's eye instantly.
4. **Micro-Credibility Pill Badge & Safe Zone:**
   - Place a compact crimson (`#C81D1D`) or dark-gold-bordered pill badge in the **bottom-left or top-right** (`TRUE STORY`, `FULL STORY`, or `WEST VIRGINIA • 2019`).
   - Keep the **bottom-right corner (`x > 1050, y > 600`) completely clear** of text and badges so YouTube's video duration timestamp never covers anything.
5. **QA Before Showing:** Always inspect `thumbnail.png` via `view_file` to verify mobile readability, zero text overlap, and clean red-circle framing before presenting via `google:show_file`.

#### B. Complete Automated YouTube SEO Package

Deliver all 5 elements cleanly formatted and ready to copy-paste into YouTube Studio:

1. **3 High-CTR Viral Titles (plus Recommended #1 Pick):**
   - *Option 1 — Ellipsis Twist (highest CTR):* Setup + `...` + Impossible Twist (e.g., `"A Fire Lookout Heard His Own Voice at 3:12 AM... He Was Alone"`).
   - *Option 2 — True Location Anchor:* Compelling premise + `| True [Region/Country] Horror Story`.
   - *Option 3 — Direct Warning / Rule Hook:* `"Never Answer Channel 4 in the Appalachian Mountains..."`.
   - **Title/Thumbnail Synergy Rule:** Never repeat the exact thumbnail text verbatim in the title; the title tells the premise while the thumbnail delivers the 2–4 word emotional shock.
2. **Upload-Ready YouTube Description:**
   - First 2 lines: High-retention keyword-rich hook (Year + Real Location + Impossible Event).
   - 2–3 sentence atmospheric story teaser (zero spoilers for the ending).
   - Clean disclaimer / engagement CTA.
3. **Timestamped YouTube Chapters:** Exact `00:00` chapter markers matching the rendered video beats.
4. **Pinned Comment Question:** 1 sharp curiosity question designed to spark debate in comments (e.g., `"What would you have done if you heard your own voice on that radio at 3:12 AM?"`).
5. **Copy-Paste Tags & Hashtags:** 400–480 characters of comma-separated US/UK/Europe horror search tags + 3 targeted hashtags (`#TrueHorror #AnimatedHorror #ScaryStories`).

## Gotchas

- Never render an entire 8-minute movie in one pass; stick to 1 to 2 minute parts and cache reusable backgrounds, character rigs, assets, and completed shots for fast revisions.
- Never let Nano Banana generate a train, character, creature, prop, or text. It creates empty backgrounds only.
- Never replace the reference visual style with generic 3D/Pixar characters, crude stick figures, or a slideshow. Keep cinematic illustrated backgrounds and expressive code-drawn 2D/vector characters.
- Never start seated arms at the desk edge; always anchor upper arms directly to the character's shoulder coordinates (`LINE_CAP_ROUND` + `LINE_JOIN_ROUND`) with a seamless shoulder blend cap.
- Remember that `pycairo` `FORMAT_ARGB32` buffers use premultiplied BGRA alpha; composite them as `fg_premul + bg * (1 - alpha)` so dark outlines never show white halo fringes.
- Do not mirror-tile a background or force a 360° orbit unless the source plate genuinely supports it; use camera moves and parallax that preserve believable perspective.
- Never put thumbnail text or badges in the bottom-right timestamp zone (`x > 1050, y > 600`), and never let Nano Banana generate thumbnail lettering.
- Keep `ffmpeg` piping raw video frames from memory instead of writing thousands of temporary PNGs to disk.
