"""Küp kafa stili: müzik + efekt sesi kütüphanesi (tamamen sentez, telifsiz).

Kullanım (hikâyenin music.py'si):
    from ses import *
    mix = Mix(T)                       # T = video süresi (sn)
    mix.add(pluck(64, .3), 1.25, g=.2, pan=-.3)
    mix.add(sfx_pop(), 3.6, .7)
    mix.write("muzik.wav")             # normalize + son 0,25 sn fade
Her videoda müzik FARKLI olmalı (panel auto/state.kup.musicUsed + siluet.musicUsed son 5'i): ton, tempo, enstrüman, ritim.
"""
import wave
import numpy as np
from scipy.signal import lfilter

SR = 44100
_rng = np.random.default_rng(7)


def hz(m): return 440 * 2 ** ((m - 69) / 12)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, a):
    """Tek kutuplu alçak geçiren (a küçük → daha boğuk)."""
    return lfilter([a], [1, -(1 - a)], x)
def hp(x, a): return x - lp(x, a)
def env(n, att=.005, dec=7.0):
    return np.minimum(1, n / max(att, 1e-4)) * np.exp(-n * dec)
def noise(d): return _rng.standard_normal(len(tt(d)))


class Mix:
    def __init__(self, T):
        self.T = T; self.N = int(SR * T); self.L = np.zeros(self.N); self.R = np.zeros(self.N)

    def add(self, s, at, g=1.0, pan=0.0):
        i = int(at * SR); j = min(self.N, i + len(s))
        if j <= i or i < 0: return
        self.L[i:j] += s[:j - i] * g * (1 - pan); self.R[i:j] += s[:j - i] * g * (1 + pan)

    def write(self, path, fade=.25, peak=.9):
        out = np.stack([self.L, self.R], 1)
        fo = int(fade * SR); out[-fo:] *= np.linspace(1, 0, fo)[:, None]
        out = out / (np.abs(out).max() + 1e-9) * peak
        w = wave.open(path, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()


# ------------------------------------------------------------ enstrümanlar
def pluck(m, d=.4, bright=1.0, dec=7):
    """Ukulele/pizzicato benzeri çekme."""
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + .5*bright*np.sin(4*np.pi*f*t)*np.exp(-t*12) + .25*np.sin(6*np.pi*f*t)*np.exp(-t*18)) * env(t, .003, dec)

def square(m, d=.2, duty=.5, dec=4):
    """8-bit kare dalga."""
    t = tt(d); ph = (t * hz(m)) % 1
    return np.where(ph < duty, 1., -1.) * env(t, .002, dec) * .5

def triangle(m, d=.3, dec=3):
    t = tt(d); ph = (t * hz(m)) % 1
    return (4 * np.abs(ph - .5) - 1) * env(t, .002, dec)

def saw(m, d=.3, cut=.15, dec=3):
    t = tt(d); ph = (t * hz(m)) % 1
    return lp(2 * ph - 1, cut) * env(t, .005, dec)

def brass(m, d=.35):
    t = tt(d); f = hz(m)
    s = sum(np.sign(np.sin(2*np.pi*f*h*t)) / h for h in (1, 2, 3))
    return lp(s, .08) * np.minimum(1, t/.02) * np.exp(-t*(1.5 if d > 1 else 4))

def organ(m, d=.3):
    t = tt(d); f = hz(m)
    s = np.sin(2*np.pi*f*t) + .5*np.sin(4*np.pi*f*t) + .3*np.sin(6*np.pi*f*t) + .2*np.sin(8*np.pi*f*t)
    return s * np.minimum(1, t/.01) * np.minimum(1, (d - t)/.02).clip(0, 1) * .5

def marimba(m, d=.5):
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*f*4*t)*np.exp(-t*30)) * env(t, .002, 9)

def epiano(m, d=.8):
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t + .8*np.sin(2*np.pi*f*t)*np.exp(-t*4))) * env(t, .004, 3)

def bell(m, d=1.2):
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t + 2*np.sin(2*np.pi*f*3.5*t)*np.exp(-t*3))) * env(t, .002, 3)

def whistle(m, d=.4, vib=6):
    t = tt(d); f = hz(m) * (1 + .01 * np.sin(2*np.pi*vib*t))
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.minimum(1, t/.04) * np.minimum(1, (d - t)/.05).clip(0, 1) * .6

def bass(m, d=.3, dec=6):
    t = tt(d); f = hz(m)
    return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t)) * env(t, .004, dec)

def chord(fn, notes, d, **kw):
    s = sum(fn(n, d, **kw) for n in notes); return s / len(notes)

# ------------------------------------------------------------ davul
def kick(d=.3):
    t = tt(d); f = 50 + 120 * np.exp(-t * 30)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 9)
def snare(d=.18):
    t = tt(d); return (lp(noise(d), .5) * .8 + np.sin(2*np.pi*190*t) * .4) * np.exp(-t * 22)
def hat(d=.05, open_=False):
    t = tt(d); return hp(noise(d), .3) * np.exp(-t * (15 if open_ else 80)) * .5
def clap(d=.08):
    t = tt(d); return lp(noise(d), .5) * np.exp(-t * 60)
def darbuka(kind="dum", d=.25):
    t = tt(d)
    if kind == "dum":
        f = 90 + 60 * np.exp(-t * 40); return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 10)
    return (np.sin(2*np.pi*520*t) * .6 + hp(noise(d), .4) * .4) * np.exp(-t * 35)

# ------------------------------------------------------------ efektler
def sfx_pop(d=.18):          # "GLUK!", "PAT!" gibi pop
    t = tt(d); f = 900 * np.exp(-t * 18) + 120
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 14)
def sfx_boing(d=.5):
    t = tt(d); f = 200 + 120 * np.sin(2*np.pi*9*t) * np.exp(-t*4)
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 5)
def sfx_whoosh(d=.5):
    t = tt(d); return lp(noise(d), .1) * np.sin(np.pi * t / d) ** 2
def sfx_thud(d=.35):         # "GÜM!"
    t = tt(d); f = 70 + 80 * np.exp(-t * 25)
    return (np.sin(2*np.pi*np.cumsum(f)/SR) + lp(noise(d), .05) * 2) * np.exp(-t * 12)
def sfx_ding(m=94, d=.5):
    t = tt(d); return np.sin(2*np.pi*hz(m)*t) * np.exp(-t * 9)
def sfx_scratch(d=.3):       # plak cızırtısı (durma anı)
    t = tt(d); f = 1200 * (1 - t / d) + 200
    return lp(noise(d), .3) * np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 6)
def sfx_tremolo(m=75, d=1.5):  # gerilim
    t = tt(d); return np.sin(2*np.pi*hz(m)*t) * (.5 + .5*np.sin(2*np.pi*14*t)) * np.minimum(1, t/.3)
def sfx_steps(mix, a, b, every=.1, g=.7):
    for at in np.arange(a, b, every):
        mix.add(lp(noise(.05), .25) * np.exp(-tt(.05) * 70), at, g, _rng.uniform(-.3, .3))
def sfx_gulp(d=.14):
    t = tt(d); f = 260 * np.exp(-t * 10) + 70
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 18) * np.minimum(1, t / .01)
def sfx_bell_ring(d=1.2):    # okul zili / alarm "ZIRRR"
    t = tt(d); s = np.sign(np.sin(2*np.pi*1800*t)) * (.5 + .5*np.sign(np.sin(2*np.pi*30*t)))
    return lp(s, .3) * np.minimum(1, t/.02) * np.minimum(1, (d - t)/.05).clip(0, 1) * .5
def sfx_buzz(d=1.25):        # "BRRRR" titreme
    t = tt(d); b = np.sign(np.sin(2*np.pi*95*t)) * (.5 + .5*np.sign(np.sin(2*np.pi*28*t)))
    return lp(b, .12) * np.minimum(1, t/.05) * np.minimum(1, (d - t)/.1).clip(0, 1)
def sfx_slide(f0=300, f1=1200, d=.4):   # yükselen/inen kaydırma ("fiuuu")
    t = tt(d); f = np.linspace(f0, f1, len(t))
    return np.sin(2*np.pi*np.cumsum(f)/SR) * np.sin(np.pi*t/d) * .6
def sfx_crowd(d=1.0):        # "yeee" kalabalık sevinci (gürültü bandı)
    t = tt(d); return lp(hp(noise(d), .2), .25) * np.sin(np.pi*t/d) * (1 + .3*np.sin(2*np.pi*7*t))
def dun_dun_dunnn(mix, at, root=43, g=.4):
    """Dramatik final: iki kısa + bir uzun brass."""
    mix.add(brass(root, .35) + brass(root + 7, .35), at, g)
    mix.add(brass(root - 1, .35) + brass(root + 6, .35), at + .38, g)
    mix.add(brass(root - 2, 1.2) + brass(root + 5, 1.2) + brass(root + 10, 1.2), at + .76, g * 1.1)
