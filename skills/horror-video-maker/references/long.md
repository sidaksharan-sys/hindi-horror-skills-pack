# Long videos (16:9, 3-10 minutes)

A long film is a chain of chapters. Each chapter is its own film folder of 45-75 seconds, rendered alone and joined at the end. Work is never lost, and the user can watch chapter 1 while chapter 2 is being made.

## Plan first
| Length | Chapters | Speech | Voice credits, about |
|---|---|---|---|
| 3 min | 3 | 1.8-2 min | 1,500-2,500 |
| 5 min | 5 | 3-3.5 min | 2,500-4,000 |
| 10 min | 8-10 | 6-7 min | 5,000-8,000 |

These are rough. Use the service's own estimate before asking the user (in Hinglish).
Tell the user the render time too (about 40-50 minutes for each finished minute on 2 cores). For a first long video suggest 3 minutes.

## Narrator Mode & Script Format
- Before writing the script, ask **Single Narrator ya Multi-Narrator (alag-alag characters)?**
- Write the full script in **Hinglish (Roman script)** using the **copy-paste line-by-line format** from `references/story.md` (single code block for Single Narrator; full scene flow + character-wise line-by-line code blocks for Multi-Narrator).

## Shape (Logical, High-Retention Double/Triple Twist Arc)
1. **Khatarnak Hook (20-30 s)**: Drop straight into the most terrifying moment, cut right before the answer.
2. **Logical Indian Setup**: Normal real-life Indian setting with one subtle wrong detail.
3. **Mid-Story Mini-Twist**: The wrong detail comes back bigger and breaks the protagonist's logic. Small scare.
4. **Physical Proof**: An undeniable object (CCTV, phone log, ticket, photo, reflection) proves the threat is real.
5. **Khatarnak Final Twist**: 2-6 words that flip everything seen in earlier chapters.
6. **Big Scare, Silence & Viewer Line**: Jumpscare, 0.6 s black, chilling closing line to the viewer.

Every chapter ends on a tense cliffhanger or mini-twist. Slower than a Short: shots of 4-8 s, more wide shots, quiet stretches of 2-3 s. Two or three small scares, one big one. In `stories.md` the line "Long:" says how each story grows.

## Making it
- One take per speaker for the whole film (or one take for Single Narrator; split into several generations only if the text is too long), so voices stay consistent in every chapter.
- `bash kit/new.sh ch1 long`, `ch2 long`, ... The empty file `LONG` in the folder switches everything to 16:9.
- Put the cast, clothes, sets and lights in one `story_common.py`, copied into each chapter folder and imported by each `anim.py`. Characters must look identical in all chapters.
- Horizontal framing: faces a third from the side, two people side by side fit in one shot, dark empty space on the other third is where fear lives. `fov` is vertical, so the same numbers work: 36-42 for faces, 44-52 for rooms.
- Captions sit at y 790 by themselves (in Hinglish). The Subscribe pop-up belongs in the last chapter only: in the others call `finish(..., pop=False)`.
- Join: `bash kit/join.sh My_Long_Film Ch1.mp4 Ch2.mp4 Ch3.mp4`.
- Send each chapter when it is ready, then the joined film. Add chapter timestamps in Hinglish to the description.
