"""lokkatha-horror renderer.
Usage: python scripts/render.py script.json voice.mp3 out.mp4 [--fps 30] [--preview]
Makes a vertical 1080x1920 horror video: illustrated scenes, word-by-word captions
synced to the voice pauses, synthesized ambient sound + stingers.
"""
import json, sys, re, math, subprocess, pathlib, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = str(ROOT / "assets" / "Poppins-Bold.ttf")
_f = {}
def font(s):
    if s not in _f: _f[s] = ImageFont.truetype(FONT, s)
    return _f[s]
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)

# ---------------- timing ----------------
def audio_duration(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True)
    return float(r.stdout.strip())
def voiced_segments(p, dur):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", p, "-af", "silencedetect=n=-35dB:d=0.28", "-f", "null", "-"], capture_output=True, text=True)
    sil = []; s = None
    for l in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", l)
        if m: s = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", l)
        if m and s is not None: sil.append((s, float(m.group(1)))); s = None
    if s is not None: sil.append((s, dur))
    seg = []; t = 0.0
    for a, b in sil:
        if a - t > 0.05: seg.append((t, a))
        t = b
    if dur - t > 0.05: seg.append((t, dur))
    return seg or [(0, dur)]
def make_mapper(seg):
    V = sum(b - a for a, b in seg)
    def f(v):  # cumulative voiced seconds -> real time
        v = max(0, min(V, v)); acc = 0
        for a, b in seg:
            if v <= acc + (b - a): return a + (v - acc)
            acc += b - a
        return seg[-1][1]
    return f, V
def timeline(lines, seg):
    f, V = make_mapper(seg)
    w = [max(1, len(l["text"])) for l in lines]; tot = sum(w); c = 0
    for i, l in enumerate(lines):
        v0, v1 = V * c / tot, V * (c + w[i]) / tot; c += w[i]
        l["t0"], l["t1"] = f(v0), f(v1)
        words = l["text"].split(); ww = [len(x) + 1 for x in words]; sw = sum(ww); cc = 0; l["wt"] = []
        for x in ww:
            l["wt"].append(f(v0 + (v1 - v0) * cc / sw)); cc += x
    for i, l in enumerate(lines):  # no gaps between scenes
        l["s0"] = 0.0 if i == 0 else l["t0"]
        l["s1"] = lines[i + 1]["t0"] if i + 1 < len(lines) else 1e9
    return lines

# ---------------- art ----------------
def vgrad(top, bot):
    g = np.linspace(0, 1, H)[:, None, None]
    a = np.array(top) * (1 - g) + np.array(bot) * g
    return Image.fromarray(np.repeat(a, W, 1).astype(np.uint8))
def glow(im, xy, r, col, a=0.6):
    ov = Image.new("RGB", im.size, (0, 0, 0)); d = ImageDraw.Draw(ov)
    for k in range(10, 0, -1):
        rr = r * k / 10; c = tuple(int(v * (1 - k / 10) ** 1.6 * a) for v in col)
        d.ellipse((xy[0] - rr, xy[1] - rr, xy[0] + rr, xy[1] + rr), fill=c)
    ov = ov.filter(ImageFilter.GaussianBlur(r / 8))
    return Image.fromarray(np.clip(np.asarray(im, np.int16) + np.asarray(ov, np.int16), 0, 255).astype(np.uint8))
def tree(d, x, y, s, c):
    d.rectangle((x - 12 * s, y - 260 * s, x + 12 * s, y), fill=c)
    for dx, dy, r in ((0, -330, 120), (-90, -280, 90), (90, -290, 95), (-40, -400, 80), (50, -410, 75)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=c)
def background(loc):
    rnd = random.Random(loc)
    if loc == "room":
        im = vgrad((40, 14, 12), (16, 6, 8)); d = ImageDraw.Draw(im)
        d.rectangle((0, 1450, W, H), fill=(26, 10, 8))
        d.rectangle((130, 380, 450, 900), fill=(26, 40, 70)); d.line((290, 380, 290, 900), fill=(12, 8, 8), width=14); d.line((130, 640, 450, 640), fill=(12, 8, 8), width=14)
        d.rectangle((120, 370, 460, 910), outline=(60, 30, 20), width=16)
        im = glow(im, (880, 1000), 520, (255, 140, 40), 0.55)
        d = ImageDraw.Draw(im); d.rounded_rectangle((850, 1000, 910, 1090), 10, fill=(60, 36, 14)); d.ellipse((860, 960, 900, 1010), fill=(255, 200, 100))
    elif loc == "courtyard":
        im = vgrad((8, 14, 36), (4, 6, 16)); d = ImageDraw.Draw(im)
        d.ellipse((760, 220, 900, 360), fill=(230, 235, 255)); im = glow(im, (830, 290), 420, (80, 100, 170), 0.5); d = ImageDraw.Draw(im)
        tree(d, 220, 1250, 1.5, (4, 6, 10)); tree(d, 900, 1230, 1.1, (4, 6, 10))
        d.rectangle((0, 1250, W, 1330), fill=(10, 12, 20)); d.rectangle((0, 1330, W, H), fill=(14, 16, 24))
        for x in range(0, W, 120): d.rectangle((x, 1180, x + 100, 1252), fill=(14, 16, 26))
    elif loc == "well":
        im = vgrad((6, 10, 26), (3, 4, 10)); d = ImageDraw.Draw(im)
        d.ellipse((120, 130, 250, 260), fill=(225, 230, 250)); im = glow(im, (185, 195), 460, (70, 90, 160), 0.5); d = ImageDraw.Draw(im)
        d.rectangle((0, 1260, W, H), fill=(10, 12, 18))
        d.ellipse((190, 1080, 890, 1330), fill=(60, 60, 70)); d.ellipse((240, 1110, 840, 1300), fill=(0, 0, 0))
        d.rectangle((190, 1210, 890, 1420), fill=(52, 52, 62)); d.ellipse((190, 1330, 890, 1500), fill=(52, 52, 62))
        d.ellipse((240, 1110, 840, 1300), fill=(0, 0, 0))
        for i in range(12): d.line((190 + i * 58, 1290, 190 + i * 58, 1480), fill=(40, 40, 48), width=3)
    elif loc == "door":
        im = vgrad((10, 18, 40), (4, 8, 18)); d = ImageDraw.Draw(im)
        d.rectangle((250, 300, 830, 1500), fill=(20, 60, 110), outline=(8, 20, 40), width=14)
        for x in (540,): d.line((x, 300, x, 1500), fill=(8, 20, 40), width=12)
        for y in range(420, 1500, 220): d.line((250, y, 830, y), fill=(10, 30, 60), width=8)
        d.ellipse((470, 900, 510, 940), fill=(210, 180, 90)); d.ellipse((570, 900, 610, 940), fill=(210, 180, 90))
        im = glow(im, (540, 1500), 380, (90, 120, 200), 0.4)
    else:  # road
        im = vgrad((14, 10, 28), (6, 4, 10)); d = ImageDraw.Draw(im)
        d.ellipse((420, 250, 660, 490), fill=(240, 240, 250)); im = glow(im, (540, 370), 520, (90, 90, 160), 0.5); d = ImageDraw.Draw(im)
        d.polygon([(0, H), (W, H), (640, 1000), (440, 1000)], fill=(22, 20, 30))
        tree(d, 120, 1250, 1.7, (4, 4, 8)); tree(d, 960, 1220, 1.5, (4, 4, 8)); tree(d, 380, 1000, .8, (4, 4, 8)); tree(d, 700, 1000, .8, (4, 4, 8))
    return im
def vignette():
    y, x = np.ogrid[:H, :W]; r = np.sqrt(((x - W / 2) / (W * .62)) ** 2 + ((y - H / 2) / (H * .62)) ** 2)
    return np.clip(1.25 - r ** 1.8 * .9, .05, 1)[..., None].astype(np.float32)
def fogtex():
    rng = np.random.default_rng(5); n = rng.random((60, 160)).astype(np.float32)
    im = Image.fromarray((n * 255).astype(np.uint8)).resize((W * 2, H // 2), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(im, np.float32) / 255; a = (a - a.min()) / (a.max() - a.min() + 1e-6); return a
DEFAULT_CH = {"skin": [224, 172, 140], "shawl": [170, 24, 40], "hair": [18, 12, 12], "ghost": False}
def draw_face(im, ch, expr, t, scale=1.0, cy=900, shake=(0, 0)):
    d = ImageDraw.Draw(im); cx = 540 + shake[0]; cy = cy + shake[1] + math.sin(t * 1.6) * 6
    skin = tuple(ch["skin"]); shawl = tuple(ch["shawl"]); hair = tuple(ch["hair"]); ghost = ch.get("ghost", False)
    s = scale
    def E(x0, y0, x1, y1, **k): d.ellipse((cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s), **k)
    E(-420, -330, 420, 760, fill=tuple(int(v * .55) for v in shawl)); E(-380, -300, 380, 700, fill=shawl)
    d.pieslice((cx - 420 * s, cy - 330 * s, cx + 420 * s, cy + 300 * s), 180, 360, fill=tuple(int(v * .8) for v in shawl))
    if ghost:
        for i in range(-9, 10):
            x = i * 34; d.line((cx + x * s, cy - 200 * s, cx + (x * 1.5) * s, cy + 900 * s), fill=hair, width=int(14 * s))
    E(-300, -420, 300, 120, fill=hair)
    E(-255, -310, 255, 310, fill=tuple(int(v * .78) for v in skin)); E(-245, -305, 235, 300, fill=skin)
    E(-120, -300, 120, -120, fill=tuple(min(255, int(v * 1.06)) for v in skin))
    d.pieslice((cx - 262 * s, cy - 350 * s, cx + 262 * s, cy + 40 * s), 180, 360, fill=hair)
    d.line((cx, cy - 345 * s, cx, cy - 190 * s), fill=tuple(int(v * 1.5 + 30) for v in hair), width=int(5 * s))
    blink = (t % 3.7) < 0.12
    for sx in (-1, 1):
        ex = sx * 100; ey = -35
        eh = 4 if blink else {"scared": 66, "shock": 74, "creepy": 44}.get(expr, 46)
        if ghost:
            E(ex - 64, ey - 50, ex + 64, ey + 50, fill=(6, 6, 10))
            if not blink:
                for k in range(5, 0, -1): E(ex - 14 - k * 5, ey - 14 - k * 5, ex + 14 + k * 5, ey + 14 + k * 5, fill=(255, 200 - k * 6, 40 + k * 8) if k == 1 else (90 + k * 20, 70, 10))
                E(ex - 12, ey - 12, ex + 12, ey + 12, fill=(255, 235, 120))
        else:
            E(ex - 52, ey - eh / 2, ex + 52, ey + eh / 2, fill=(245, 240, 235)); ir = 12 if expr in ("scared", "shock") else 22
            if not blink: E(ex - ir + sx * 4, ey - ir, ex + ir + sx * 4, ey + ir, fill=(30, 18, 14)); E(ex - 5, ey - 10, ex + 3, ey - 2, fill=(255, 255, 255))
            d.line((cx + (ex - 60) * s, cy + (ey - eh / 2) * s, cx + (ex + 60) * s, cy + (ey - eh / 2) * s), fill=(20, 12, 12), width=int(6 * s))
        up = {"scared": -34, "shock": -40, "creepy": 22, "cry": -22}.get(expr, 0)
        d.line((cx + (ex - sx * 70) * s, cy + (ey - 72 - up * .3) * s, cx + (ex + sx * 62) * s, cy + (ey - 88 + up * sx * 0 - (up if expr in ("scared", "shock", "cry") else -up)) * s), fill=hair if not ghost else (5, 5, 8), width=int(11 * s))
    d.line((cx, cy + 20 * s, cx - 14 * s, cy + 110 * s), fill=tuple(int(v * .6) for v in skin), width=int(6 * s))
    my = 190
    if expr in ("scared", "shock"):
        E(-48, my - 10, 48, my + 80, fill=(40, 6, 10))
    elif expr == "creepy":
        E(-150, my - 40, 150, my + 70, fill=(30, 4, 6))
        for i in range(-6, 7): 
            x = i * 21; d.polygon([(cx + x * s, cy + (my - 34) * s), (cx + (x + 20) * s, cy + (my - 34) * s), (cx + (x + 10) * s, cy + (my + 12) * s)], fill=(235, 230, 215))
    elif expr == "cry":
        d.arc((cx - 60 * s, cy + (my - 10) * s, cx + 60 * s, cy + (my + 60) * s), 200, 340, fill=(70, 20, 24), width=int(8 * s))
        for sx in (-1, 1): d.line((cx + sx * 100 * s, cy + 20 * s, cx + sx * 104 * s, cy + 160 * s), fill=(150, 190, 230), width=int(7 * s))
    else:
        d.arc((cx - 55 * s, cy + (my - 20) * s, cx + 55 * s, cy + (my + 40) * s), 20, 160, fill=(110, 40, 44), width=int(8 * s))
    if not ghost: E(-11, -170, 11, -148, fill=(200, 20, 30))
    return im

# ---------------- audio ----------------
def synth(dur, lines, sr=48000):
    n = int(dur * sr); t = np.arange(n) / sr; rng = np.random.default_rng(2)
    bed = (np.sin(2 * np.pi * 55 * t) + .7 * np.sin(2 * np.pi * 55.7 * t) + .3 * np.sin(2 * np.pi * 110.3 * t)) * (.6 + .4 * np.sin(2 * np.pi * .13 * t))
    wind = np.convolve(rng.standard_normal(n), np.ones(160) / 160, "same") * (.5 + .5 * np.sin(2 * np.pi * .07 * t + 1)) * 1.4
    out = (bed * .05 + wind * .06).astype(np.float32)
    def add(at, x, g):
        i = int(at * sr); x = x[:max(0, n - i)]; out[i:i + len(x)] += x * g
    tt = np.arange(int(.9 * sr)) / sr
    stinger = (rng.standard_normal(len(tt)) * np.exp(-tt * 9) + np.sin(2 * np.pi * (700 - 560 * tt) * tt) * np.exp(-tt * 4) + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 3)).astype(np.float32)
    hb = (np.sin(2 * np.pi * 52 * tt[:int(.25 * sr)]) * np.exp(-tt[:int(.25 * sr)] * 22)).astype(np.float32)
    for l in lines:
        add(l["s0"], np.convolve(rng.standard_normal(int(.35 * sr)), np.ones(14) / 14, "same") * np.sin(np.pi * np.arange(int(.35 * sr)) / int(.35 * sr)) ** 2, .05)
        if l.get("scare"): add(l["t0"], stinger, .5)
        elif l.get("tension"):
            for k in range(int((min(l["s1"], dur) - l["s0"]) / .8)): add(l["s0"] + k * .8, hb, .5); add(l["s0"] + k * .8 + .28, hb, .3)
    return np.clip(out, -1, 1), sr

# ---------------- render ----------------
def render(script_path, voice, out, fps=30, preview=False):
    S = json.load(open(script_path, encoding="utf-8")); lines = S["lines"]
    chars = {k: {**DEFAULT_CH, **v} for k, v in S.get("characters", {}).items()}
    dur = audio_duration(voice); total = dur + 1.2
    lines = timeline(lines, voiced_segments(voice, dur))
    bgs = {}; vig = vignette(); fog = fogtex(); grain_rng = np.random.default_rng(9)
    grains = [grain_rng.standard_normal((H, W, 1)).astype(np.float32) * 4.5 for _ in range(12)]
    pcm, sr = synth(total, lines); tmp = pathlib.Path(out).with_suffix(".wav")
    import wave
    v = subprocess.run(["ffmpeg", "-v", "error", "-i", voice, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    vx = np.frombuffer(v, np.float32); mix = pcm.copy(); mix[:len(vx)] *= 0.55; mix[:len(vx)] += vx * 1.0
    env = np.convolve(np.abs(vx), np.ones(9600) / 9600, "same"); mix[:len(vx)] = pcm[:len(vx)] * (1 - .6 * np.clip(env / .06, 0, 1)) + vx
    mix = np.clip(mix, -1, 1); w = wave.open(str(tmp), "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
    nF = int(total * fps) if not preview else int(min(total, 6) * fps)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", str(tmp),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-maxrate", "3000k", "-bufsize", "6000k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    cur = -1
    for n in range(nF):
        t = n / fps
        i = max([j for j, l in enumerate(lines) if l["s0"] <= t] or [0]); l = lines[i]; u = t - l["s0"]
        loc = l.get("location", "room")
        if loc not in bgs: bgs[loc] = background(loc)
        im = bgs[loc].copy()
        ch = chars.get(l.get("character")) if l.get("character") else None
        scare = bool(l.get("scare")); sh = (0, 0)
        if scare and u < .5: a = (1 - u / .5) * 24; sh = (random.uniform(-a, a), random.uniform(-a, a))
        if ch:
            expr = l.get("expression", "calm"); zoom = 1.0 + (.18 if scare else .06) * ease(u / 2.5)
            im = draw_face(im, ch, expr, t, scale=zoom, shake=sh)
        z = 1.0 + .07 * ease(u / max(1.5, min(6, l["s1"] - l["s0"]))) + (.12 * math.exp(-u * 8) if scare else 0)
        cw, chh = W / z, H / z; x0 = (W - cw) / 2 + math.sin(t * .5) * 10 + sh[0]; y0 = (H - chh) / 2 + sh[1]
        im = im.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + chh), Image.BILINEAR)
        a = np.asarray(im, np.float32)
        off = int((t * 40) % W); fa = fog[:H // 2, off:off + W]; fa = np.repeat(fa, 2, 0)[:H][..., None]
        a = a * (1 - .18 * fa) + 150 * .18 * fa * np.array([.6, .65, .8], np.float32)
        a *= vig * (0.93 + 0.07 * random.random()); a += grains[n % 12]
        if scare and u < .35: f = (1 - u / .35) ** 2; a = a * (1 - f) + np.array([255, 40, 40], np.float32) * f * .75
        dip = clamp(1 - u / .12) * .6 if i > 0 else clamp(1 - t / .6)
        a *= (1 - dip); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        # captions (word by word)
        d = ImageDraw.Draw(im)
        if t < lines[-1]["t1"] + .5:
            ws = l["text"].split(); k = max([q for q, wt in enumerate(l["wt"]) if wt <= t] or [0]); g = k // 4; row = ws[g * 4:g * 4 + 4]
            sz = 66
            while font(sz).getlength(" ".join(row).upper()) > 940: sz -= 3
            tw = font(sz).getlength(" ".join(row).upper()); x = 540 - tw / 2
            d.rounded_rectangle((x - 32, 1480, x + tw + 32, 1600), 34, fill=(8, 3, 4))
            for q, wd in enumerate(row):
                j = g * 4 + q; WD = wd.upper().strip(); wl = font(sz).getlength(WD)
                if j <= k:
                    if j == k: d.rounded_rectangle((x - 12, 1494, x + wl + 12, 1586), 22, fill=(200, 24, 40))
                    d.text((x, 1540 + 14 * (1 - ease((t - l["wt"][j]) / .2))), WD, font=font(sz), fill=(255, 255, 255) if j == k else (255, 214, 90), anchor="lm")
                x += font(sz).getlength(WD + " ")
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait(); tmp.unlink(missing_ok=True)
    print("DONE", out)
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 3: sys.exit(__doc__)
    fps = int(sys.argv[sys.argv.index("--fps") + 1]) if "--fps" in sys.argv else 30
    a = [x for x in a if x != str(fps)]
    render(a[0], a[1], a[2], fps, "--preview" in sys.argv)
