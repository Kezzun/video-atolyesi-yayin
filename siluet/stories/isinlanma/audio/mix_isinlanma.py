# mix.py : voice placement + an original score + sound effects, synthesized with numpy (no samples).
#   python mix.py <story_dir>
# Reads <story>/audio/cues.json (written by render.mjs: DUR, cues, lines), <story>/voice/satir/<id>.wav and
# <story>/voice/satirlar.json (who speaks), writes <story>/audio/{voice,music,sfx,premix,mix}.wav.
# Loudness: the reference hooks measure -14.9 .. -15.6 LUFS, peaks -1.4 .. -1.9 dBFS -> target -15 LUFS, -1.5 dBTP.
import sys, json, subprocess, pathlib, re
import numpy as np

SR = 48000
story = pathlib.Path(sys.argv[1]); AUD = story / 'audio'
cfg = json.load(open(AUD / 'cues.json', encoding='utf-8'))
DUR = cfg['DUR']; N = int(DUR * SR)
who = {L['id']: L.get('kim', 'anlatici') for L in json.load(open(story / 'voice' / 'satirlar.json', encoding='utf-8'))}
rng = np.random.default_rng(11)

def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(p)] + (['-af', af] if af else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).copy()
def save(p, x):
    st = np.stack([x, x], 1) if x.ndim == 1 else x
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', str(p)], input=st.astype(np.float32).tobytes(), check=True)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); return np.fft.irfft(X * m, len(x))
def env(n, a, d):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-4))
def put(buf, t, x, g=1.0):
    i = int(t * SR); j = min(len(buf), i + len(x))
    if 0 <= i < len(buf) and j > i: buf[i:j] += x[:j - i] * g
def hz(n):  # 'D4' -> Hz
    m = re.match(r'([A-G])(b|#)?(-?\d)', n); k = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}[m[1]] + {'b': -1, '#': 1, None: 0}[m[2]]
    return 440 * 2 ** ((k + 12 * (int(m[3]) + 1) - 69) / 12)

# ------------------------------------------------------------------ instruments
def piano(f, dur=2.0, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for k in range(1, 7):
        x += np.sin(2 * np.pi * f * k * (1 + .0004 * k * k) * t) * (1 / k ** 1.4) * np.exp(-t * (1.2 + k * .9))
    return x * env(n, .004, 9) * vel * .35
def bell(f, dur=2.5, vel=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    x = sum(np.sin(2 * np.pi * f * r * t) * a * np.exp(-t * d) for r, a, d in [(1, 1, 1.6), (2.76, .35, 3.5), (5.4, .15, 7), (2, .2, 2.5)])
    return x * env(n, .002, 9) * vel * .22
def pad(fs, dur, amp=.06, bright=1200):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in fs:
        for d in (1, 1.0035, .9968): x += ((t * f * d) % 1 * 2 - 1)
    x = band(x, 60, bright) * amp / len(fs)
    return x * np.minimum(1, np.minimum(t / 1.2, (dur - t) / 1.0)).clip(0, 1)
def pluck(f, dur=.9, bright=.5):
    n = int(dur * SR); p = max(2, int(SR / f)); buf = rng.uniform(-1, 1, p); out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * (.996 + bright * .003)
    return band(out, 80, 5000) * env(n, .001, dur * .6) * .5
def noise(n): return rng.standard_normal(n)
def boom(dur=2.6, f0=55, f1=28, amp=1.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t * 3)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .003, .9)
    x += band(noise(n), 40, 400) * env(n, .002, .25) * .5
    return x * amp
def whoosh(dur=.7, lo=300, hi=3000, amp=.5, rev=False):
    n = int(dur * SR); t = np.arange(n) / SR; x = noise(n)
    k = np.sin(np.pi * t / dur) ** 2; out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        c = lo + (hi - lo) * (i / n if not rev else 1 - i / n); y = band(x[i:i + seg], c * .5, c * 1.6) if len(x[i:i + seg]) > 64 else x[i:i + seg] * 0
        out[i:i + seg] = y
    return out * k * amp
def click(amp=.4):
    n = int(.05 * SR); x = band(noise(n), 1500, 7000) * env(n, .0003, .004)
    y = np.zeros(int(.07 * SR)); y[:n] += x; y[int(.018 * SR):int(.018 * SR) + n] += x * .6; return y * amp
def blip(f=900, dur=.12, amp=.3):
    n = int(dur * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * env(n, .002, dur * .35) * amp
def pop(amp=.35):
    n = int(.09 * SR); t = np.arange(n) / SR; f = 520 * np.exp(-t * 18) + 180; return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .03) * amp
def thud(amp=.5):
    n = int(.25 * SR); t = np.arange(n) / SR; return (np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * .8 + band(noise(n), 200, 2500) * .5) * env(n, .001, .05) * amp
def reverb(x, dec=1.8, mix=.25):
    n = int(dec * SR); ir = noise(n) * np.exp(-np.arange(n) / SR * 6.9 / dec); ir = band(ir, 200, 6000); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n; F = 1 << (L - 1).bit_length(); y = np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)]
    return x * (1 - mix) + y * mix * 3

# ------------------------------------------------------------------ voice
voice = np.zeros(N)
# One voice for everybody (a single TTS voice): the friend and "you" are told apart by pitch.
# A separate voice per role (voice/ses.json {"ayri_sesler": true}, e.g. AI Studio): no shift.
ses = story / 'voice' / 'ses.json'
SHIFT = {} if ses.exists() and json.load(open(ses, encoding='utf-8')).get('ayri_sesler') else \
        {'arkadas': 'rubberband=pitch=1.26:tempo=1.0', 'sen': 'rubberband=pitch=1.12:tempo=1.0'}
spans = []
for lid, t0 in cfg['lines']:
    w = load(story / 'voice' / 'satir' / f'{lid}.wav', SHIFT.get(who.get(lid)))
    w = band(w, 70, 12000); w /= max(1e-6, np.sqrt(np.mean(w ** 2))) / .1
    put(voice, t0, w); spans.append((t0, t0 + len(w) / SR))

# ------------------------------------------------------------------ score: C# minor, 96 bpm, synth bass ostinato + glass arpeggio
# (Işınlanma, 8 Aralık 2026). Lifts to E major for the title, a hovering choir pad for the universe, a music box for the end.
B = 60 / 96
mus = np.zeros(N)
def chord(t, names, dur, amp=.06, bright=1200): put(mus, t, pad([hz(n) for n in names], dur, amp, bright))
def sbass(f, dur, amp=.16):                     # a soft square-ish synth bass note
    n = int(dur * SR); tt = np.arange(n) / SR; x = np.tanh(2.2 * np.sin(2 * np.pi * f * tt)) + .3 * np.sin(4 * np.pi * f * tt)
    return band(x, 40, 900) * env(n, .006, dur * .5) * amp
def glass(f, dur=1.0, vel=1.0):                  # glassy FM pluck
    n = int(dur * SR); tt = np.arange(n) / SR; m = np.sin(2 * np.pi * f * 3.5 * tt) * 1.4 * np.exp(-tt * 6)
    return np.sin(2 * np.pi * f * tt + m) * env(n, .002, dur * .35) * vel * .16
def choir(fs, dur, amp=.05):
    n = int(dur * SR); tt = np.arange(n) / SR; x = np.zeros(n)
    for f in fs:
        for d, v in ((1, 1), (1.004, .7), (.996, .7)): x += np.sin(2 * np.pi * f * d * tt + .4 * np.sin(2 * np.pi * 5.2 * tt)) * v
    return band(x, 150, 2600) * amp / len(fs) * np.minimum(1, np.minimum(tt / 1.5, (dur - tt) / 1.2)).clip(0, 1)
def lowhit(amp=.5):
    n = int(1.2 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(70 * np.exp(-tt * 4) + 38) / SR) * env(n, .002, .35) * amp
# street (0 - 7.5): ostinato on C#, held tension, a tick of hi-hat; grows into the vanishing
prog = [('C#2', ['C#3', 'E3', 'G#3']), ('A1', ['A2', 'C#3', 'E3']), ('F#1', ['F#2', 'A2', 'C#3']), ('G#1', ['G#2', 'B#2', 'D#3'])]
t = .0; k = 0
while t < 7.4:
    root, notes = prog[k % 4]; bar = 4 * B
    chord(t, notes, bar + .4, .045, 900)
    for j in range(8): put(mus, t + j * B / 2, sbass(hz(root), B / 2 * .9, .13 if j % 2 else .17))
    if t > 2.5:
        for j in range(8): put(mus, t + j * B / 2, glass(hz(notes[j % 3].replace('2', '5').replace('3', '5')), .8, .5 + .4 * (t > 4.8)))
    t += bar; k += 1
for j in range(int(7.4 / (B / 2))): put(mus, j * B / 2 + B / 4, band(noise(int(.03 * SR)), 6000, 12000) * env(int(.03 * SR), .001, .01) * .06)
rs = int(1.6 * SR); put(mus, 5.8, band(noise(rs), 1500, 9000) * np.linspace(0, 1, rs) ** 3 * .14)
# office (7.5 - 11.7): bright, light, staccato glass in E major, a bump at the spill
chord(7.55, ['E3', 'G#3', 'B3', 'E4'], 2.4, .05, 2200); chord(9.95, ['A2', 'C#3', 'E3', 'A3'], 1.8, .05, 1800)
for i, n in enumerate(['B5', 'G#5', 'E5', 'G#5', 'B5', 'E6', 'D#6', 'B5']): put(mus, 7.6 + i * B / 2, glass(hz(n), .6, .7))
# number (11.7 - 18.9): low drone + clock pulse that speeds up, silence before the zero
chord(11.75, ['C#2', 'G#2', 'C#3'], 6.3, .07, 500)
tt = 12.2; step = B
while tt < 17.9: put(mus, tt, sbass(hz('C#2'), .25, .12)); tt += step; step = max(B / 4, step * .93)
put(mus, 18.08, lowhit(.6))
# title (18.9 - 21.7): E major swell
chord(19.0, ['E2', 'B2', 'G#3', 'E4'], 2.9, .08, 1800)
for i, n in enumerate(['E5', 'G#5', 'B5', 'E6', 'B5', 'G#5']): put(mus, 19.75 + i * B / 2, glass(hz(n), 1.0, .8))
# the problem (21.7 - 28.2): data pulse, minor again, arpeggio running faster
t = 21.7; k = 0
while t < 28.1:
    root, notes = prog[k % 4]; bar = 4 * B
    chord(t, notes, bar + .3, .04, 1000)
    for j in range(16): put(mus, t + j * B / 4, glass(hz(notes[j % 3].replace('2', '5').replace('3', '6')), .4, .35))
    for j in range(4): put(mus, t + j * B, sbass(hz(root), B * .8, .14))
    t += bar; k += 1
# universe (28.2 - 33.7): a hovering choir, no beat
put(mus, 28.2, choir([hz(n) for n in ['C#3', 'G#3', 'E4', 'B4']], 5.7, .07)); chord(28.2, ['C#2', 'G#2'], 5.6, .06, 400)
put(mus, 32.4, lowhit(.5))
# never arrive (33.7 - 37.1): a lonely music box, slowing
tt = 33.9
for i, n in enumerate(['G#5', 'E5', 'C#5', 'B4', 'C#5', 'E5', 'D#5']): put(mus, tt, bell(hz(n), 1.8, .55)); tt += .42 + i * .04
chord(33.8, ['A2', 'E3', 'C#4'], 3.4, .04, 900)
# end (37.1 - 42): ostinato back, resolves on E major
t = 37.1
for j in range(16): put(mus, t + j * B / 2, sbass(hz('C#2' if j < 8 else 'E2'), B / 2 * .9, .12))
chord(37.1, ['C#3', 'E3', 'G#3'], 2.6, .05, 1000); chord(39.6, ['E3', 'G#3', 'B3', 'E4'], 2.4, .06, 1600)
for i, n in enumerate(['E5', 'B4', 'G#4', 'E4']): put(mus, 39.7 + i * B, glass(hz(n), 1.4, .6))
mus = reverb(mus, 2.2, .3)

# ------------------------------------------------------------------ sfx
sfx = np.zeros(N)
for c in cfg['cues']:
    t0, s, g = c['t'], c['s'], c.get('g', 1.0)
    if s == 'klik': put(sfx, t0, click(.25), g)
    elif s == 'whoosh': put(sfx, t0 - .35, whoosh(.8, 250, 3500, .35))
    elif s == 'whoosh2': put(sfx, t0 - .3, whoosh(.7, 3000, 300, .3, rev=True))
    elif s == 'cut': put(sfx, t0 - .1, whoosh(.3, 800, 3000, .12))
    elif s == 'pop': put(sfx, t0, pop(.35)); put(sfx, t0 + .02, thud(.25))
    elif s == 'strum':
        for j, n in enumerate(['D3', 'A3', 'D4', 'F4']): put(sfx, t0 + j * .014, pluck(hz(n), 1.1, .7), .45)
    elif s == 'ticks':
        tt = t0
        while tt < 13.0: put(sfx, tt, band(noise(int(.012 * SR)), 2500, 9000) * env(int(.012 * SR), .0005, .003) * .5); tt += max(.035, .16 - (tt - t0) * .11)
    elif s == 'kana': put(sfx, t0, blip(1320, .14, .18)); put(sfx, t0 + .05, blip(1760, .1, .1))
    elif s == 'shimmer':
        for j, n in enumerate(['A5', 'C6', 'E6', 'A6', 'C7']): put(sfx, t0 + j * .09, bell(hz(n), 1.5, .35))
    elif s == 'door':
        n = int(.6 * SR); tt = np.arange(n) / SR; f = 180 + 90 * np.sin(tt * 9) + 60 * tt
        put(sfx, t0, band(((np.cumsum(f) / SR) % 1 * 2 - 1) * (1 + .5 * noise(n)), 300, 2500) * env(n, .05, .3) * .07); put(sfx, t0 + .55, click(.2))
    elif s == 'yawn': pass
    elif s == 'sting': put(sfx, t0, piano(hz('D3'), 1.4, .9) + piano(hz('Ab3'), 1.4, .7) + piano(hz('D4'), 1.4, .6)); put(sfx, t0, band(noise(int(.4 * SR)), 300, 6000) * env(int(.4 * SR), .002, .08) * .15)
    elif s == 'crash':
        for j in range(22): put(sfx, t0 + .02 + j * .035 + rng.uniform(0, .02), thud(.4 * rng.uniform(.5, 1)))
        put(sfx, t0 + .7, thud(.6))
    elif s == 'tick': put(sfx, t0, blip(2200, .05, .15))
    elif s == 'hit': put(sfx, t0, boom(1.6, 70, 35, .55)); put(sfx, t0, band(noise(int(.3 * SR)), 800, 8000) * env(int(.3 * SR), .001, .06) * .3)
    elif s == 'boom':
        rs = int(1.4 * SR); put(sfx, t0 - 1.4, band(noise(rs), 1500, 9000) * np.linspace(0, 1, rs) ** 3 * .25)
        put(sfx, t0, boom(3.0, 60, 30, .8))
    elif s == 'horn':
        n = int(.45 * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * 415 * tt)) + np.sign(np.sin(2 * np.pi * 523 * tt))
        put(sfx, t0, band(x, 300, 3000) * env(n, .01, .3) * .035, g)
    elif s == 'horn2':
        n = int(.25 * SR); tt = np.arange(n) / SR; x = np.sign(np.sin(2 * np.pi * 370 * tt))
        put(sfx, t0, band(x, 300, 2500) * env(n, .01, .15) * .03); put(sfx, t0 + .3, band(x, 300, 2500) * env(n, .01, .15) * .03)
    elif s == 'zap':
        n = int(.7 * SR); tt = np.arange(n) / SR; f = 300 + 2600 * tt / .7
        put(sfx, t0 - .2, np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .2, .3) * .12); put(sfx, t0, whoosh(.6, 500, 6000, .25))
        for j, nn in enumerate(['C#6', 'E6', 'G#6', 'C#7']): put(sfx, t0 + .1 + j * .05, bell(hz(nn), 1.0, .3))
    elif s == 'arrive':
        put(sfx, t0, whoosh(.5, 6000, 400, .22, rev=True)); put(sfx, t0 + .05, thud(.25))
        for j, nn in enumerate(['G#6', 'E6', 'C#6']): put(sfx, t0 + .05 + j * .05, bell(hz(nn), .8, .25))
    elif s == 'spill':
        put(sfx, t0, click(.3))
        for j in range(10): put(sfx, t0 + .25 + j * .03 + rng.uniform(0, .03), band(noise(int(.03 * SR)), 1500, 6000) * env(int(.03 * SR), .001, .01) * .12)
    elif s == 'data':
        for j in range(60):
            tt0 = t0 + j * .075; put(sfx, tt0, blip(1200 + 900 * (j % 5), .05, .05))
    elif s == 'room': pass
    # the bars close: a low swell that rises under the cut (the reference gets 5-7 dB louder and its low band peaks there)
    elif s == 'dar':
        n = int(1.6 * SR); tt = np.arange(n) / SR; f = 44 + 28 * np.exp(-tt * 2.5); ph = 2 * np.pi * np.cumsum(f) / SR
        e = np.minimum(1, tt / .14) * np.exp(-tt / .55)
        put(sfx, t0 - .08, (np.sin(ph) * .52 + np.sin(2 * ph) * .18 + band(noise(n), 60, 320) * .25) * e)
        put(sfx, t0 - .3, whoosh(.55, 900, 140, .16, rev=True))
    # the bars open: a short breath of air
    elif s == 'ac': put(sfx, t0, whoosh(.4, 500, 2600, .07))
# ambience: street traffic (idling engines + far hum), office room tone, deep space hum
amb = np.zeros(N)
def seg(a, b, x, g): put(amb, a, x[:int((b - a) * SR)] * np.minimum(1, np.minimum(np.arange(int((b - a) * SR)) / (.3 * SR), (int((b - a) * SR) - np.arange(int((b - a) * SR))) / (.3 * SR))), g)
city = band(noise(N), 60, 700); tN = np.arange(N) / SR; idle = band(np.sin(2 * np.pi * 34 * tN) * (1 + .3 * np.sin(2 * np.pi * 2.1 * tN)), 25, 200)
seg(0, 7.5, city + idle * .6, .06); seg(18.95, 21.7, city, .04); seg(37.1, DUR, city + idle * .6, .05)
room = band(noise(N), 60, 400); seg(7.5, 11.75, room, .025)
space = band(np.sin(2 * np.pi * 55 * tN) + .5 * np.sin(2 * np.pi * 82.5 * tN), 30, 300); seg(28.2, 33.75, space, .05)

# ------------------------------------------------------------------ duck music under the voice, sum, loudness
vo_env = np.zeros(N)
for a, b in spans: vo_env[int(a * SR):int(b * SR)] = 1
k = int(.25 * SR); vo_env = np.convolve(vo_env, np.ones(k) / k, mode='same')
music = mus * (1 - .55 * vo_env)
sfx = sfx * (1 - .6 * vo_env)
pre = voice * 1.0 + music * 1.0 + sfx * .75 + amb
save(AUD / 'voice.wav', voice); save(AUD / 'music.wav', music); save(AUD / 'sfx.wav', sfx + amb); save(AUD / 'premix.wav', pre)
m = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(AUD / 'premix.wav'), '-af', 'loudnorm=I=-15:TP=-1.5:LRA=8:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
af = f"loudnorm=I=-15:TP=-1.5:LRA=8:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample=48000"
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(AUD / 'premix.wav'), '-af', af, '-ar', '48000', str(AUD / 'mix.wav')], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(AUD / 'mix.wav'), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print('mix', ' '.join(l.strip() for l in r.splitlines() if l.strip().startswith(('I:', 'Peak:'))))
