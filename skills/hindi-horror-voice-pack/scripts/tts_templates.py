#!/usr/bin/env python3
"""Sanitized Hindi Horror TTS & Warm Horror Reverb Templates.
Set FISH_API_KEY, SARVAM_API_KEY, or ELEVENLABS_API_KEY in your environment."""
import base64
import json
import os
import subprocess
import urllib.request

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNTY_HORROR_WAV = os.path.join(SKILL_DIR, "voices", "bunty_horror_ref.wav")
BUNTY_HORROR_TXT = os.path.join(SKILL_DIR, "voices", "bunty_horror_ref.txt")
ELEVENLABS_BUNTY_VOICE_ID = "FZkK3TvQ0pjyDmT8fzIW"


def synth_sarvam_hindi(text, speaker="ratan_hi_latenight", pace=0.88, out_wav="out.wav"):
    """Synthesize pure Devanagari Hindi speech via Sarvam bulbul:v4-flash."""
    api_key = os.environ["SARVAM_API_KEY"]
    payload = {
        "inputs": [text],
        "target_language_code": "hi-IN",
        "speaker": speaker,
        "pace": pace,
        "model": "bulbul:v4-flash",
        "enable_preprocessing": True,
    }
    req = urllib.request.Request(
        "https://api.sarvam.ai/text-to-speech",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "api-subscription-key": api_key},
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    with open(out_wav, "wb") as f:
        f.write(base64.b64decode(res["audios"][0]))
    return out_wav


def apply_horror_warmth_and_loudnorm(src_wav, dst_mp3):
    """Add warm chest EQ + subtle horror room tail and normalize to -14 LUFS."""
    flt = (
        "[0:a]aresample=44100,highpass=f=75,equalizer=f=145:t=q:w=1.1:g=3.2,"
        "aecho=0.85:0.86:38|76:0.15|0.08,acompressor=threshold=-16dB:ratio=2.4:attack=10:release=140,"
        "loudnorm=I=-14:TP=-1.5:LRA=8[out]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", src_wav, "-filter_complex", flt, "-map", "[out]", "-b:a", "192k", dst_mp3],
        check=True,
    )
    return dst_mp3
