#!/usr/bin/env python3
"""
Pure-Python procedural horror SFX & ambient drone generator.
Mixes eerie sub-bass drone, wind, footsteps, knocks, creaks, heartbeats,
and jumpscare stings with narration.mp3 into audio/mixed_audio.wav.
"""
import argparse
import array
import json
import math
import random
import subprocess
import wave
from pathlib import Path

SR = 44100


def add_sample(buf: list[float], idx: int, val: float):
    if 0 <= idx < len(buf):
        buf[idx] += val


def synth_sub_boom(buf, start_s: float, dur=1.4, amp=0.55):
    start_i = int(start_s * SR)
    n = int(dur * SR)
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 3.2) * min(1.0, t * 80)
        freq = 72.0 * math.exp(-t * 1.4) + 26.0
        v = math.sin(2 * math.pi * freq * t) * env * amp
        add_sample(buf, start_i + i, v)


def synth_wind_gust(buf, start_s: float, dur=1.8, amp=0.22):
    start_i = int(start_s * SR)
    n = int(dur * SR)
    rng = random.Random(42)
    lp = 0.0
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (t / dur))
        lp = lp * 0.94 + (rng.uniform(-1, 1)) * 0.06
        whistle = math.sin(2 * math.pi * (240 + math.sin(t * 2.5) * 45) * t) * 0.14
        add_sample(buf, start_i + i, (lp * 1.8 + whistle) * env * amp)


def synth_heavy_breath(buf, start_s: float, amp=0.35):
    rng = random.Random(101)
    for k, off in enumerate([0.0, 1.05]):
        start_i = int((start_s + off) * SR)
        dur = 0.72
        n = int(dur * SR)
        lp = 0.0
        for i in range(n):
            t = i / SR
            env = math.sin(math.pi * (t / dur)) ** 1.4
            noise = rng.uniform(-1, 1)
            lp = lp * 0.82 + noise * 0.18
            rasp = math.sin(2 * math.pi * (95 + k * 15) * t) * 0.25
            add_sample(buf, start_i + i, (lp * 1.6 + rasp) * env * amp)


def synth_footsteps(buf, start_s: float, steps=4, spacing=0.45, heavy=False, wet=False, ceiling=False):
    rng = random.Random(77)
    for k in range(steps):
        st = start_s + k * spacing
        start_i = int(st * SR)
        dur = 0.18 if not heavy else 0.28
        n = int(dur * SR)
        amp = 0.42 if heavy else (0.28 if ceiling else 0.3)
        base_f = 54.0 if ceiling else (75.0 if heavy else 110.0)
        for i in range(n):
            t = i / SR
            env = math.exp(-t * (16 if heavy else 26))
            thump = math.sin(2 * math.pi * (base_f * math.exp(-t * 8)) * t)
            grit = rng.uniform(-1, 1) * (0.55 if wet else 0.25) * math.exp(-t * 32)
            add_sample(buf, start_i + i, (thump + grit) * env * amp)


def synth_door_slam(buf, start_s: float, amp=0.68):
    start_i = int(start_s * SR)
    n = int(0.45 * SR)
    rng = random.Random(303)
    for i in range(n):
        t = i / SR
        thud = math.sin(2 * math.pi * (120 * math.exp(-t * 14)) * t) * math.exp(-t * 10)
        clang = (math.sin(2 * math.pi * 410 * t) + 0.6 * math.sin(2 * math.pi * 635 * t)) * math.exp(-t * 18) * 0.45
        burst = rng.uniform(-1, 1) * math.exp(-t * 28) * 0.5
        add_sample(buf, start_i + i, (thud + clang + burst) * amp)


def synth_door_knock(buf, start_s: float, amp=0.58):
    rng = random.Random(505)
    for k in range(3):
        start_i = int((start_s + k * 0.22) * SR)
        n = int(0.14 * SR)
        for i in range(n):
            t = i / SR
            env = math.exp(-t * 34)
            wood = math.sin(2 * math.pi * (165 + k * 6) * t) + 0.5 * math.sin(2 * math.pi * 320 * t)
            snap = rng.uniform(-1, 1) * math.exp(-t * 60) * 0.45
            add_sample(buf, start_i + i, (wood + snap) * env * amp)


def synth_metal_creak(buf, start_s: float, amp=0.35):
    start_i = int(start_s * SR)
    dur = 1.15
    n = int(dur * SR)
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (t / dur))
        freq = 360 + math.sin(t * 9) * 55 + t * 140
        v = (math.sin(2 * math.pi * freq * t) * 0.6 + math.sin(2 * math.pi * freq * 1.49 * t) * 0.4)
        add_sample(buf, start_i + i, v * env * amp)


def synth_heartbeat(buf, start_s: float, beats=4, amp=0.52):
    for k in range(beats):
        for pair_off, gain in [(0.0, 1.0), (0.22, 0.72)]:
            start_i = int((start_s + k * 0.78 + pair_off) * SR)
            n = int(0.18 * SR)
            for i in range(n):
                t = i / SR
                env = math.exp(-t * 24)
                v = math.sin(2 * math.pi * 55 * math.exp(-t * 6) * t) * env * amp * gain
                add_sample(buf, start_i + i, v)


def synth_jumpscare_sting(buf, start_s: float, amp=0.68):
    start_i = int(start_s * SR)
    dur = 0.75
    n = int(dur * SR)
    rng = random.Random(909)
    freqs = [466.16, 493.88, 932.33, 1480.0]
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 4.5) * min(1.0, t * 140)
        screech = sum(math.sin(2 * math.pi * (f * (1.0 - t * 0.14)) * t) for f in freqs) / len(freqs)
        boom = math.sin(2 * math.pi * 52 * math.exp(-t * 4) * t) * 0.85
        hiss = rng.uniform(-1, 1) * math.exp(-t * 7) * 0.45
        add_sample(buf, start_i + i, (screech * 0.75 + boom + hiss) * env * amp)


def generate_sfx_mix(project_dir: Path):
    timing = json.loads((project_dir / "timing.json").read_text(encoding="utf-8"))
    scenes = json.loads((project_dir / "scenes.json").read_text(encoding="utf-8"))["scenes"]
    total_dur = float(timing["totalDuration"])
    total_samples = int((total_dur + 0.25) * SR)
    buf = [0.0] * total_samples

    # 1. Sparse horror SFX cues only (fast!) — 91s continuous drone generated via C-speed FFmpeg
    timing_map = {s["id"]: s for s in timing["scenes"]}
    for sc in scenes:
        tm = timing_map.get(sc["id"])
        if not tm:
            continue
        dur = max(0.2, tm["end"] - tm["start"])
        for cue in sc.get("sfx", []):
            at_t = tm["start"] + cue.get("at", 0.2) * dur
            name = cue["cue"]
            if name == "sub_boom":
                synth_sub_boom(buf, at_t)
            elif name == "wind_gust":
                synth_wind_gust(buf, at_t)
            elif name == "heavy_breath":
                synth_heavy_breath(buf, at_t)
            elif name == "footsteps_stair":
                synth_footsteps(buf, at_t, steps=4, spacing=0.38)
            elif name == "footsteps_heavy_stairs":
                synth_footsteps(buf, at_t, steps=4, spacing=0.34, heavy=True)
            elif name == "wet_step":
                synth_footsteps(buf, at_t, steps=2, spacing=0.45, wet=True)
            elif name == "ceiling_footsteps":
                synth_footsteps(buf, at_t, steps=5, spacing=0.48, ceiling=True)
            elif name == "metal_door_slam":
                synth_door_slam(buf, at_t)
            elif name == "door_knock":
                synth_door_knock(buf, at_t)
            elif name == "metal_creak":
                synth_metal_creak(buf, at_t)
            elif name == "heartbeat":
                synth_heartbeat(buf, at_t)
            elif name == "jumpscare_sting":
                synth_jumpscare_sting(buf, at_t)

    # Write mono sfx bed WAV super fast using array('h')
    audio_dir = project_dir / "audio"
    sfx_wav = audio_dir / "sfx_bed.wav"
    pcm = array.array("h", (int(max(-0.96, min(0.96, x)) * 32767) for x in buf))
    with wave.open(str(sfx_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Mix narration + sparse SFX cues + continuous FFmpeg sub-bass horror drone & brown night wind
    narration_mp3 = audio_dir / "narration.mp3"
    mixed_wav = audio_dir / "mixed_audio.wav"
    fade_out_t = max(1.0, total_dur - 1.2)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(narration_mp3),
            "-i",
            str(sfx_wav),
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=44:sample_rate={SR}:duration={total_dur:.3f}",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=66.3:sample_rate={SR}:duration={total_dur:.3f}",
            "-f",
            "lavfi",
            "-i",
            f"anoisesrc=color=brown:sample_rate={SR}:duration={total_dur:.3f}",
            "-filter_complex",
            (
                f"[0:a]aformat=sample_rates={SR}:channel_layouts=stereo,volume=1.15[v];"
                f"[1:a]pan=stereo|c0=c0|c1=c0,volume=0.88[sfx];"
                f"[2:a]volume=0.14[d1];"
                f"[3:a]volume=0.09[d2];"
                f"[4:a]lowpass=f=240,volume=0.18[wind];"
                f"[d1][d2][wind]amix=inputs=3:normalize=0,afade=t=in:st=0:d=1.2,afade=t=out:st={fade_out_t:.2f}:d=1.2,pan=stereo|c0=c0|c1=c0[drone];"
                f"[v][sfx][drone]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[out]"
            ),
            "-map",
            "[out]",
            "-ar",
            str(SR),
            "-ac",
            "2",
            str(mixed_wav),
        ],
        check=True,
    )
    print(f"Mixed horror audio saved: {mixed_wav}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project_dir", type=Path)
    args = parser.parse_args()
    generate_sfx_mix(args.project_dir)


if __name__ == "__main__":
    main()
