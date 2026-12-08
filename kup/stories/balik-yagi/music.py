import numpy as np, wave
SR = 44100; T = 12.0; N = int(SR * T)
rng = np.random.default_rng(2)
L = np.zeros(N); R = np.zeros(N)
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def lp(x, a):
    y = np.empty_like(x); c = 0.0
    for i in range(len(x)): c += a * (x[i] - c); y[i] = c
    return y
def add(s, at, g=1.0, pan=0.0):
    i = int(at * SR); j = min(N, i + len(s))
    if j <= i: return
    L[i:j] += s[:j - i] * g * (1 - pan); R[i:j] += s[:j - i] * g * (1 + pan)
def tt(d): return np.arange(int(d * SR)) / SR
def pluck(m, d=.4, bright=1.0):
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + .5*bright*np.sin(4*np.pi*f*t)*np.exp(-t*12) + .25*np.sin(6*np.pi*f*t)*np.exp(-t*18)) * np.exp(-t*7) * np.minimum(1, t/.003)

# bouncy music 0-9.7 (C major ukulele-ish), tense section 1.5-3.0 minor pizz
beat = 60 / 128 / 2
prog = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]
t0 = 0.0; k = 0
while t0 < 9.6:
    if 1.5 <= t0 < 4.4:
        m = [57, 60, 63, 60][k % 4] - 12
        add(pluck(m, .25, .5), t0, .22, -.2)
        if k % 2 == 0: add(pluck(m - 12, .3, .2), t0, .25)
    elif 4.4 <= t0 < 5.7:
        m = [56, 55, 54, 53][k % 4]
        add(pluck(m - 12, .3), t0, .18)
    else:
        ch = prog[(k // 8) % 4]
        add(pluck(ch[k % 3] + 12, .35), t0, .16, .3 if k % 2 else -.3)
        if k % 4 == 0: add(pluck(ch[0] - 12, .5, .3), t0, .3)
        if k % 4 == 2:  # snap/clap
            n = tt(.06); add(lp(rng.standard_normal(len(n)), .5) * np.exp(-n * 60), t0, .25)
    t0 += beat; k += 1

# pour glugs 0.45-1.4
for i, at in enumerate(np.arange(.45, 1.45, .16)):
    n = tt(.12); f = 180 + 60 * np.sin(n * 40) + i * 8
    add(np.sin(2*np.pi*np.cumsum(f*0+180+i*10)/SR) * np.exp(-n*25) * np.sin(np.pi*n/.12), at, .45)
# nervous: tremolo string 1.5-3.0
n = tt(1.5); s = np.sin(2*np.pi*hz(75)*n) * (0.5 + .5*np.sin(2*np.pi*14*n)) * np.minimum(1, n/.3)
add(s, 1.5, .12, .2)
# spoon clink 2.0
n = tt(.5); add((np.sin(2*np.pi*2600*n) + .6*np.sin(2*np.pi*3900*n)) * np.exp(-n*12), 2.05, .18)
# gluk pop 3.6
n = tt(.18); f = 900 * np.exp(-n * 18) + 120
add(np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-n*14), 3.6, .7)
# brrr 4.4-5.7
n = tt(1.25); buzz = np.sign(np.sin(2*np.pi*95*n)) * (0.5 + .5*np.sign(np.sin(2*np.pi*28*n)))
add(lp(buzz, .12) * np.minimum(1, n/.05) * np.minimum(1, (1.25 - n)/.1), 4.42, .5)
# running footsteps 5.7-6.9 + whoosh
for at in np.arange(5.72, 6.9, .1):
    n = tt(.05); add(lp(rng.standard_normal(len(n)), .25) * np.exp(-n*70), at, .7, rng.uniform(-.3, .3))
n = tt(.5); add(lp(rng.standard_normal(len(n)), .1) * np.sin(np.pi*n/.5)**2, 5.6, .8)
# gulps 6.9-8.6
for at in np.arange(6.95, 8.55, .25):
    n = tt(.14); f = 260 * np.exp(-n * 10) + 70
    add(np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-n*18) * np.minimum(1, n/.01), at, .85)
# relief "ahh" 8.6-9.6 (breathy vowel)
n = tt(1.0); src = rng.standard_normal(len(n)) * .3 + np.sign(np.sin(2*np.pi*np.cumsum(150 - 30*n)/SR))
v = lp(src, .08) * np.minimum(1, n/.1) * np.exp(-n*1.6)
add(v, 8.62, .35)
for k2, m in enumerate([72, 76, 79]): add(pluck(m, .8), 8.7 + k2*.08, .14)
# record scratch 9.7
n = tt(.3); f = 1200 * (1 - n/.3) + 200
add(lp(rng.standard_normal(len(n)), .3) * np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-n*6), 9.72, .5)
# "bir kaşık daha" ding 10.1
n = tt(.4); add(np.sin(2*np.pi*1400*n) * np.exp(-n*10), 10.12, .2)
# dramatic dun dun dunnn 10.6
def brass(m, d):
    n = tt(d); f = hz(m)
    s = sum(np.sign(np.sin(2*np.pi*f*h*n)) / h for h in (1, 2, 3))
    return lp(s, .08) * np.minimum(1, n/.02) * np.exp(-n*(1.5 if d > 1 else 4))
add(brass(43, .35) + brass(50, .35), 10.6, .4)
add(brass(42, .35) + brass(49, .35), 10.98, .4)
add(brass(41, 1.2) + brass(48, 1.2) + brass(53, 1.2), 11.36, .45)
n = tt(.8); add(lp(rng.standard_normal(len(n)), .02) * 4 * np.exp(-n*3), 10.6, .4)

out = np.stack([L, R], 1)
fade = np.ones(N); fo = int(.25 * SR); fade[-fo:] = np.linspace(1, 0, fo)
out *= fade[:, None]
out = out / np.abs(out).max() * .9
w = wave.open("meme_sfx.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close(); print("ok")
