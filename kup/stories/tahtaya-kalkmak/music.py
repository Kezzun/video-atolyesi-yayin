"""Müzik + efektler: pizzicato yaylı + fagot benzeri 'sinsi çizgi film' teması, 100 BPM, La minör;
kurtuluşta Do majör hızlı pizz arpeji; final dun-dun-dunnn. (Önceki videolardan farklı: ukulele/chiptune/swing/synth/ney değil.)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../engine"))
from ses import *

T = 19.2
m = Mix(T)
E8 = 60 / 100 / 2   # sekizlik = 0,3 sn

def fagot(n, d=.28): return saw(n, d, cut=.06, dec=5)

# 0-2.1 giriş: hafif pizz, Am - Dm - E
for k, n in enumerate([57, 60, 64, 60, 62, 65, 64, 59]):
    at = k * E8 * .875
    if at < 2.05:
        m.add(pluck(n + 12, .25, .6, 12), at, .2, .25 if k % 2 else -.25)
        if k % 2 == 0: m.add(fagot(n - 12), at, .25)

# 2.1 EYVAH: plak cızırtısı + vuruş + inen kaydırma
m.add(sfx_scratch(), 2.05, .45); m.add(sfx_thud(), 2.12, .7); m.add(sfx_slide(900, 250, .5), 2.2, .25)

# 3.2-8.3 sinsi tema (üç deneme): staccato pizz kromatik yürüyüş + fagot
pat = [57, 0, 60, 0, 64, 63, 62, 0, 57, 0, 60, 0, 65, 64, 63, 0]
k = 0; at = 3.2
while at < 8.25:
    n = pat[k % 16]
    if n: m.add(pluck(n, .18, .4, 16), at, .28, -.2)
    if k % 4 == 0: m.add(fagot([45, 45, 50, 52][(k // 4) % 4], .25), at, .35)
    if k % 4 == 2: m.add(fagot([52, 52, 57, 56][(k // 4) % 4], .2), at, .25)
    if k % 2 == 1: m.add(hat(), at, .12, .3)
    at += E8; k += 1
m.add(sfx_whoosh(.4), 3.25, .5)                    # kitap yukarı
m.add(sfx_boing(), 5.15, .5)                        # HOP (sıranın altına)
for j, n in enumerate([84, 88, 86, 83, 84]):        # ıslık "fıı fıı"
    m.add(whistle(n, .26), 6.75 + j * .28, .32)

# 8.3 SEN!: dur + vuruş
m.add(sfx_scratch(.25), 8.25, .45); m.add(sfx_thud(), 8.35, .8)
m.add(chord(brass, [45, 52, 57], .5), 8.35, .35)

# 9.8-13.3 tahtaya yürüyüş: tremolo gerilim + saat tıkı + kalp atışı
m.add(sfx_tremolo(69, 1.6), 9.8, .12, .2); m.add(sfx_tremolo(72, 1.9), 11.4, .14, -.2)
for j, at in enumerate(np.arange(9.85, 11.4, .4)):
    m.add(sfx_ding(108 if j % 2 else 103, .05), at, .25)
for at in np.arange(11.45, 13.25, .42):
    m.add(kick(.2), at, .6); m.add(kick(.2), at + .16, .4)
m.add(sfx_boing(.6), 12.2, .45)                    # ?!?! sersemleme

# 13.3 zil + 13.85 KURTULDUM: Do majör hızlı pizz + kalabalık sevinci
m.add(sfx_bell_ring(.55), 13.3, .45)
m.add(sfx_crowd(1.1), 13.85, .35)
k = 0; at = 13.85
while at < 14.95:
    ch = [60, 64, 67, 72] if k < 8 else [65, 69, 72, 77]
    m.add(pluck(ch[k % 4] + 12, .2, .8, 10), at, .2, .3 if k % 2 else -.3)
    if k % 2 == 0: m.add(bass(48 if k < 8 else 53, .2), at, .35)
    if k % 4 == 2: m.add(clap(), at, .3)
    at += E8 / 2; k += 1

# 15.0 öğretmen: dur + "ding"
m.add(sfx_scratch(.3), 14.95, .5); m.add(sfx_ding(91, .6), 15.3, .3)
m.add(fagot(45, .6), 15.4, .3); m.add(fagot(44, .6), 16.0, .3)

# 16.9 HAYIIR: dun dun dunnn
dun_dun_dunnn(m, 16.95, root=45, g=.45)
m.add(lp(noise(.8), .02) * 4 * np.exp(-tt(.8) * 3), 16.95, .4)

m.write(sys.argv[1] if len(sys.argv) > 1 else "muzik.wav")
print("ok", T)
