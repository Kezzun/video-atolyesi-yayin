# mix_sadaka.py — original score + effects for "Sadaka Taşı", synthesized with numpy, mixed under the voice.
#   python mix_sadaka.py <story_dir>
# Score: a slow night piece, D Nihavend (minor) at 72 bpm — breathy ney-like lead with vibrato, kanun-like plucked
# arpeggios, a soft bendir; the bakery lifts to quicker plucks; at dawn it turns to D major (Rast colour) and ends on
# an open fifth with a small bell. (Different from earlier videos: no pop pluck/brass, no chiptune, no swing.)
import sys, json, subprocess, pathlib
import numpy as np

SR = 48000
story = pathlib.Path(sys.argv[1])
cues = json.load(open(story / 'audio' / 'cues.json', encoding='utf-8'))
DUR = cues['DUR']; N = int(DUR * SR)
rng = np.random.default_rng(11)
C = {}
for c in cues['cues']: C.setdefault(c['type'], []).append(c)

def load(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()
def save(p, x):
    x = np.clip(x, -1, 1); st = np.stack([x, x], 1)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', str(p)], input=st.astype(np.float32).tobytes(), check=True)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X * m, len(x))
def env_ad(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))
def put(buf, t, x, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if 0 <= i < len(buf) and j > i: buf[i:j] += x[:j - i] * g
def noise(d): return rng.standard_normal(int(round(d * SR)))
def hz(midi): return 440 * 2 ** ((midi - 69) / 12)

# ------------------------------------------------------------------ instruments
def kanun(freq, dur=1.4, bright=.7):           # Karplus-Strong with a brighter, metallic attack
    n = int(dur * SR); p = max(2, int(SR / freq))
    buf = rng.uniform(-1, 1, p); out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * (.996 + bright * .003)
    return band(out, 120, 7000) * env_ad(n, .001, dur * .55)
def ney(freq, dur, amp=1.0):                    # breathy flute: sine + 2nd/3rd partial, slow vibrato that grows, breath noise
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + .006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / .5)
    ph = 2 * np.pi * np.cumsum(freq * vib) / SR
    x = np.sin(ph) + .28 * np.sin(2 * ph) + .1 * np.sin(3 * ph)
    br = band(rng.standard_normal(n), freq * .8, freq * 3) * .35
    e = np.minimum(1, t / .12) * np.minimum(1, (dur - t) / .18)
    return (x + br) * e * amp
def bendir(kind='dum'):
    n = int(.6 * SR); t = np.arange(n) / SR
    if kind == 'dum': return np.sin(2 * np.pi * (62 + 30 * np.exp(-t * 25)) * t) * env_ad(n, .002, .22) + band(rng.standard_normal(n), 200, 1200) * env_ad(n, .001, .03) * .25
    return band(rng.standard_normal(n), 900, 5000) * env_ad(n, .0008, .045) * .45
def drone(freq, dur, amp=.06):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * freq * d * t) for d in (1, 1.003, 1.5, 2.001)) * amp
    return x * np.minimum(1, np.minimum(t / 1.0, (dur - t) / 1.0))
def bell(freq, dur=2.5):
    n = int(dur * SR); t = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * freq * r * t) * env_ad(n, .002, dur * k) * a for r, k, a in [(1, .5, 1), (2.76, .25, .5), (5.4, .12, .3)])

# ------------------------------------------------------------------ score
BPM = 72; beat = 60 / BPM
cut = C['cut'][0]['t']; back = sorted(c['t'] for c in C['whoosh'])[-1]; dawn = C['birds'][0]['t']
# D Nihavend: D E F G A Bb C# D ; chords Dm - Gm - A7 - Dm  |  dawn: D - G - A - D (major)
minor = [[50, 53, 57], [55, 58, 62], [57, 61, 64], [50, 53, 57]]
major = [[50, 54, 57], [55, 59, 62], [57, 61, 64], [50, 54, 57]]
melody_n = [69, 70, 69, 67, 65, 64, 65, 62,   69, 72, 70, 69, 67, 65, 64, 62]     # ney phrase (two bars per chord pair)
melody_m = [66, 69, 71, 69, 74, 73, 71, 69]
music = np.zeros(N)
t = 0.0; b = 0
while t < DUR - .3:
    sec = 'night' if t < cut else 'bakery' if t < back else 'night2' if t < dawn else 'dawn'
    bar = b // 4; chord = (major if sec == 'dawn' else minor)[bar % 4]
    # kanun arpeggio: eighths at night, sixteenths in the bakery
    sub = 4 if sec == 'bakery' else 2
    for k in range(sub):
        tone = chord[(b * sub + k) % 3] + (12 if (k % 2) else 0)
        put(music, t + k * beat / sub, kanun(hz(tone + 12), 1.1, .8 if sec == 'bakery' else .6), .2 if sec != 'bakery' else .17)
    # bendir: düm on 1, tek on the "and" of 2 and on 4
    if b % 4 == 0: put(music, t, bendir('dum'), .5 if sec != 'dawn' else .3)
    if b % 4 == 1: put(music, t + beat / 2, bendir('tek'), .35)
    if b % 4 == 3: put(music, t, bendir('tek'), .3)
    t += beat; b += 1
# ney: one note per beat over the night sections, rests in the bakery, the major phrase at dawn
t = beat * 2; i = 0
while t < cut - .3:
    put(music, t, ney(hz(melody_n[i % len(melody_n)]), beat * 1.05), .13); t += beat; i += 1
t = back + beat * .5; i = 4
while t < dawn - .3:
    put(music, t, ney(hz(melody_n[i % len(melody_n)]), beat * 1.05), .12); t += beat; i += 1
t = dawn + .2; i = 0
while t < DUR - 1.8:
    put(music, t, ney(hz(melody_m[i % len(melody_m)]), beat * 1.05), .13); t += beat; i += 1
put(music, 0, drone(hz(38), cut + .5)); put(music, back - .2, drone(hz(38), dawn - back + .6))
put(music, cut, drone(hz(45), back - cut + .2, .04)); put(music, dawn, drone(hz(38), DUR - dawn, .05))
# ending: open fifth D-A on the kanun + a small bell
for k, m in enumerate([50, 57, 62, 69]): put(music, DUR - 1.6 + k * .06, kanun(hz(m), 1.6, .4), .3)
put(music, DUR - 1.55, bell(hz(86)), .12)

# ------------------------------------------------------------------ effects
sfx = np.zeros(N)
def coin_clink(t0, g=1.0):
    nb = int(.5 * SR); tt = np.arange(nb) / SR
    x = sum(np.sin(2 * np.pi * f * tt) * env_ad(nb, .0005, dc) * a for f, dc, a in [(rng.uniform(2900, 3400), .09, .8), (rng.uniform(4300, 5200), .06, .5), (rng.uniform(6800, 7600), .04, .3)])
    x += band(noise(.5), 3000, 9000)[:nb] * env_ad(nb, .0003, .006) * .6
    put(sfx, t0, x, .32 * g)
for c in cues['cues']:
    t0, ty, d = c['t'], c['type'], c.get('dur', 1.0)
    if ty == 'whoosh':
        x = noise(.45); tt = np.arange(len(x)) / SR; put(sfx, t0, band(x, 300, 3500) * np.sin(np.pi * tt / .45) ** 2, .35)
    elif ty == 'rise':
        x = noise(d); tt = np.arange(len(x)) / SR; put(sfx, t0, band(x, 250, 2600) * (tt / d) ** 1.7 * np.minimum(1, (d - tt) / .06), .25)
    elif ty == 'coins':
        for k in range(c.get('n', 3)): coin_clink(t0 + k * .07 + rng.uniform(0, .02))
        coin_clink(t0 + c.get('n', 3) * .07 + .05, .5)
    elif ty == 'pick':
        coin_clink(t0, .7); coin_clink(t0 + .09, .5)
    elif ty == 'steps':
        k = 0.0
        while k < d - .1:
            nb = int(.12 * SR); x = band(noise(.12), 120, 900) * env_ad(nb, .002, .03) + np.sin(2 * np.pi * 95 * np.arange(nb) / SR) * env_ad(nb, .001, .025) * .5
            put(sfx, t0 + k, x, .28); k += .36
    elif ty == 'cut':
        put(sfx, t0, np.sin(2 * np.pi * 90 * np.arange(int(.3 * SR)) / SR) * env_ad(int(.3 * SR), .002, .08), .3)
    elif ty == 'oven':
        x = band(noise(d), 300, 3000) * .08
        for _ in range(int(d * 10)):
            j = int(rng.uniform(0, d - .05) * SR); x[j:j + 300] += rng.standard_normal(300) * .5 * np.exp(-np.arange(300) / 50)
        put(sfx, t0, x * np.minimum(1, np.arange(len(x)) / SR / .2), .5)
    elif ty == 'hook':
        nb = int(.3 * SR); tt = np.arange(nb) / SR
        put(sfx, t0, band(noise(.3), 600, 3000)[:nb] * env_ad(nb, .001, .03) + np.sin(2 * np.pi * 1400 * tt) * env_ad(nb, .001, .05) * .3, .4)
    elif ty == 'birds':                          # dawn: short chirps (frequency sweeps)
        for _ in range(int(d * 2.2)):
            tb = t0 + rng.uniform(.3, d - .4); nb = int(rng.uniform(.06, .12) * SR); tt = np.arange(nb) / SR
            f0 = rng.uniform(3000, 4200); x = np.sin(2 * np.pi * np.cumsum(f0 + 1600 * np.sin(np.pi * tt / tt[-1])) / SR) * np.sin(np.pi * tt / tt[-1])
            for r in range(rng.integers(1, 3)): put(sfx, tb + r * .14, x, .1)
    elif ty == 'shimmer':
        nb = int(2.0 * SR); tt = np.arange(nb) / SR
        put(sfx, t0, sum(np.sin(2 * np.pi * f * tt) * env_ad(nb, .01 + i * .05, .8) for i, f in enumerate([1174.7, 1568, 1760, 2349.3])) / 4, .2)
    elif ty == 'night':                          # crickets + a low air
        x = band(noise(d), 80, 500) * .25
        for _ in range(int(d * 3)):
            tb = rng.uniform(0, d - .3); nb = int(.18 * SR); tt = np.arange(nb) / SR
            ch = np.sin(2 * np.pi * 4700 * tt) * (np.sin(2 * np.pi * 45 * tt) > .2) * np.sin(np.pi * tt / tt[-1]) * .25
            j = int(tb * SR); x[j:j + nb] += ch[:max(0, min(nb, len(x) - j))]
        put(sfx, t0, x * np.minimum(1, np.minimum(np.arange(len(x)) / SR / .5, (d - np.arange(len(x)) / SR) / .8)), .1)

# ------------------------------------------------------------------ mix: voice on top, music ducked under it
voice = load(story / 'voice' / 'voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
win = int(.05 * SR); ve = np.sqrt(np.convolve(voice ** 2, np.ones(win) / win, mode='same'))
active = np.convolve((ve > .02).astype(float), np.ones(int(.25 * SR)) / int(.25 * SR), mode='same')
duck = 1 - .45 * np.clip(active, 0, 1)
def rms(x): return np.sqrt(np.mean(x[np.abs(x) > 1e-5] ** 2)) if np.any(np.abs(x) > 1e-5) else 1
vr = rms(voice)
music *= (vr / rms(music)) * 10 ** (-16 / 20)
sfx *= (vr / max(rms(sfx), 1e-6)) * 10 ** (-15 / 20)
mix = voice + music * duck + sfx
fade = np.ones(N); fl = int(.35 * SR); fade[-fl:] = np.linspace(1, 0, fl); mix *= fade
out = story / 'audio'
save(out / 'premix.wav', mix / max(1e-6, np.abs(mix).max()) * .7)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(out / 'premix.wav'), '-af', 'loudnorm=I=-14:TP=-2.3:LRA=11,aresample=48000', str(out / 'mix.wav')], check=True)
print('OK mix.wav', round(DUR, 2), 's')
