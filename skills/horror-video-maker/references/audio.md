# Voices, music, sound

## Voices (ElevenLabs connector)
- Find voices with the connector's voice list, filtered by language, gender and age. Hindi/Hinglish voices that suit this style: Devrath (terrified man), Aarush / Shardul K (deep horror), Grandpa Danish (old man), Dulari Didi (old woman), Geet / Priyanka Sogam (young woman), Mini / Munni (small girl), Abhii / Suraj (young man), Yatin (conductor type).
- **Single Narrator**: Put the entire narration in one single generation with short pauses (`[long pause]`) between beats so the tone stays consistent.
- **Multi-Narrator**: Put **all lines of one speaker in one generation**, separated by `[long pause] [long pause]`, one take. It is cheaper and keeps the voice consistent. Use emotion tags: `[whispering, scared]`, `[slow, cold, menacing]`, `[terrified, screaming]`.
- Always show the user their scripts in **Hinglish (Roman script)** in copy-paste line-by-line format. When generating via ElevenLabs Multilingual v2/v3, clean Hinglish works well; if a specific word needs sharper Hindi pronunciation internally in the API call, tune it internally without ever switching user-facing text to Devanagari.
- **Always ask for one take only** (`generations_count: 1`; the default makes two and costs double). Never repeat a call to retry. Get the estimate first and tell the user the total.
- When it is finished, read the result with `creative_get_flow_run_status`, save the answer as `<speaker>.json`, and download the `download_url` to `<film>/aud/<speaker>.mp3`.
- `python3 kit/cuts.py <speaker>.json` prints every line's start and end from the free word times. Without word times use `bash ../kit/seg.sh aud/*.mp3`, which prints the silences.

### If the download is blocked
The files live on `elevenlabsusercontent.com`. Do not try other hosts; tell the user, in Hinglish, one of these:
- **Paid plan:** Settings, Capabilities, allow network access for code, add the domain `elevenlabsusercontent.com`, then start a **new chat** and pick the same story.
- **Free plan:** domains cannot be added. Give them the download links; they save the mp3 files and attach them here. Attached files work the same way.

### Rights
ElevenLabs' free plan does not allow commercial use and asks for "elevenlabs.io" in the title. For a monetised channel the voices must be made on a paid ElevenLabs plan. Say this once in Hinglish.

## Timeline
Each line becomes `(clip, start in clip, end in clip, start in film)`. Leave 0.2-0.4 s between speakers, 0.6-1.0 s before the mid-twist, before the final reveal, and before the scare. Use the same numbers in `anim.py` (`setlines`) and `audio.py`.

## Music and effects
- One instrumental track per film, 46-50 s, different flavour each time; ask for the peak at the second of your scare and near silence afterwards. No vocals.
- One ambience (rain, lift hum, wind, train rattle, dhaba crickets) and one or two story effects (door knock, phone ring, bell, drawer).
- Without music the mixer makes a low drone, and without `kit/scare.wav` it synthesises a scream. A real scream effect saved as `kit/scare.wav` sounds much better.

## mix() arguments
`mix(folder, total, lines, music=(g1,g2,g3), mus_end, music2=(start in track, film time, pitch, volume), sfx=[(file, from, length, film time, dB, extra ffmpeg filter)], scare, black=(a,b), heart=(start, length, beat period), booms=(times), ghostp)`

Line = `(clip, a, b, film time, effect, loudness)`. Effects: `room small out hall door radio dry ghost ghostkid`. `ghost` layers a lower copy of the voice (`ghostp` is its pitch). Loudness -17 quiet to -13.5 for a scream.
