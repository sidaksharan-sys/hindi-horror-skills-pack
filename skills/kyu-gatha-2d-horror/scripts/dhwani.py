"""Maahaul ki halki aawaazein, code se bani, isliye copyright free.
hawa, goonj, dhadkan, dastak, ghanti, baarish. Whoosh ya riser jaisi nakli aawaaz jaan-boojhkar nahi hai."""
from zaroori import np
SR = 44100
def _band(n, lo, hi, seed):
    r = np.random.default_rng(seed); f = np.fft.rfft(r.normal(0, 1, n)); q = np.fft.rfftfreq(n, 1/SR); w = 1/(1+(lo/np.maximum(q, 1))**4)/(1+(q/hi)**4); y = np.fft.irfft(f*w/np.sqrt(np.maximum(q, 20)), n); return y/(np.abs(y).max()+1e-9)
def _slow(n, per, seed, lo=.35):
    r = np.random.default_rng(seed); k = max(4, int(n/SR/per)+3); p = r.uniform(lo, 1, k); return np.interp(np.arange(n), np.linspace(0, n, k), p)
def hawa(d, seed=1): n = int(d*SR); return _band(n, 140, 780, seed)*_slow(n, 1.6, seed+1)*.8
def goonj(d, seed=2):
    n = int(d*SR); t = np.arange(n)/SR; y = sum(a*np.sin(2*np.pi*f*t+p) for f, a, p in ((43.6, .9, 0), (44.1, .7, 1), (65.4, .5, 2), (87.6, .28, .4), (130.2, .12, 1.7))); return y/2.6*_slow(n, 2.7, seed, .55)
def baarish(d, seed=3): n = int(d*SR); return _band(n, 900, 7000, seed)*.7*_slow(n, 2.2, seed, .7)
def dhadkan(d, seed=4, bpm=66):
    n = int(d*SR); y = np.zeros(n+SR); t = np.arange(int(.22*SR))/SR; b = np.sin(2*np.pi*(62-60*t)*t)*np.exp(-t*21); per = 60/bpm; k = 0.
    while k < d: i = int(k*SR); y[i:i+len(b)] += b; j = i+int(.27*SR); y[j:j+len(b)] += b*.62; k += per
    return y[:n]
def dastak(d=1.4, seed=5, n_=3):
    y = np.zeros(int(d*SR)+SR); r = np.random.default_rng(seed); t = np.arange(int(.3*SR))/SR
    for i in range(n_): k = int((i*.29+r.uniform(-.01, .01))*SR); b = (np.sin(2*np.pi*118*t)*.9+np.sin(2*np.pi*203*t)*.5+np.sin(2*np.pi*377*t)*.22)*np.exp(-t*34)+r.normal(0, 1, len(t))*np.exp(-t*190)*.35; y[k:k+len(b)] += b*(1 if i < n_-1 else 1.25)
    return y[:int(d*SR)]
def ghanti(d=4., seed=6): t = np.arange(int(d*SR))/SR; return sum(a*np.sin(2*np.pi*392*f*t)*np.exp(-t*k) for f, a, k in ((.5, .5, .7), (1, 1, 1.), (1.19, .55, 1.4), (1.5, .4, 1.7), (2, .5, 2.1), (2.74, .28, 3.), (3.76, .16, 4.4)))/3
NAAM = {'hawa': hawa, 'goonj': goonj, 'baarish': baarish, 'dhadkan': dhadkan, 'dastak': dastak, 'ghanti': ghanti}
LEVEL = {'hawa': .05, 'goonj': .10, 'baarish': .05, 'dhadkan': .22, 'dastak': .30, 'ghanti': .12}
def mix(total, items):
    """items: [naam, shuru, ant ya null, zor 0-1.5]"""
    y = np.zeros(int(total*SR)+1, np.float64)
    for i, it in enumerate(items):
        nm, a = it[0], float(it[1]); b = it[2] if len(it) > 2 and it[2] is not None else None; g = it[3] if len(it) > 3 else 1.
        if nm not in NAAM: raise SystemExit(f'"{nm}" naam ki aawaaz nahi hai. Ye hain: '+', '.join(NAAM))
        z = (NAAM[nm]((b-a), i+1) if b else NAAM[nm]())*LEVEL[nm]*g; k = int(a*SR); f = min(len(z)//3, int(.6*SR))
        if b: z[:f] *= np.linspace(0, 1, f); z[-f:] *= np.linspace(1, 0, f)
        z = z[:max(0, len(y)-k)]; y[k:k+len(z)] += z
    return np.clip(y, -1, 1).astype(np.float32)
