"""Müzik + efektler: 'market hoparlörü' bossa nova — elektrik piyano akorları (Fmaj7-Dm7-Gm7-C7), yürüyen bas,
rim/shaker, 126 BPM, Fa majör; bekleme anında yavaşlayıp boğuklaşan müzak, elma saymada marimba tıkırtıları,
üzüntüde Fa minör iniş; final dun-dun-dunnn. (Önceki pizz+fagot / ukulele / chiptune / swing / ney'den farklı.)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../engine"))
from ses import *

T = 18.6
m = Mix(T)
B = 60 / 126          # vuruş
E = B / 2             # sekizlik
CH = [[53, 57, 60, 64], [50, 53, 57, 60], [55, 58, 62, 65], [48, 52, 55, 58]]   # Fmaj7 Dm7 Gm7 C7
BS = [41, 38, 43, 36]
BOSSA = [0, 3, 6, 10, 13]   # 16 sekizlikte akor vuruşları (bossa clave hissi)


def shaker(d=.06):
    return hp(noise(d), .5) * np.exp(-tt(d) * 50) * .4


def bossa(a, b, g=1.0, shift=0, muffle=False, tempo=1.0):
    e = E / tempo; k = 0; at = a
    while at < b - .02:
        bar = (k // 8) % 4
        if k % 8 in (0, 3, 6) and (k % 16) in BOSSA or k % 16 in (0, 6, 10):
            s = chord(epiano, [n + shift for n in CH[bar]], .45)
            if muffle: s = lp(s, .06)
            m.add(s, at, .28 * g, -.15)
        if k % 4 == 0: m.add(bass(BS[bar] + shift, .35), at, .45 * g)
        if k % 4 == 3: m.add(bass(BS[bar] + 7 + shift, .2), at, .3 * g)
        m.add(shaker(), at, .25 * g * (1.3 if k % 2 else .8), .3)
        if k % 8 in (3, 6): m.add(clap(.03) * .6, at, .25 * g, -.3)
        at += e; k += 1


# 0-2.2 anne konuşur, 2.2-3.5 gider: müzak bossa + adımlar
bossa(0, 3.45)
sfx_steps(m, 2.3, 3.4, .16, .4)
m.add(sfx_ding(93, .3), 2.35, .2)   # "Tamam anne!"

# 3.5 saat: whoosh + hızlı tik tak + yükselen kaydırma
m.add(sfx_whoosh(.4), 3.45, .5)
for j, at in enumerate(np.arange(3.55, 4.75, .1)):
    m.add(sfx_ding(108 if j % 2 else 101, .04), at, .22)
m.add(sfx_slide(300, 1400, 1.2), 3.55, .15)

# 4.8-6.5 sıkılma: aynı müzak yavaş, boğuk ve düşük (esneyen hoparlör)
bossa(4.8, 6.45, g=.8, shift=-2, muffle=True, tempo=.75)
m.add(sfx_slide(500, 260, .8), 5.7, .2)   # esneme

# 6.5-8.3 elma sayma: marimba tıkırtıları (her sayıda bir nota)
sc = [65, 67, 69, 70, 72, 74, 76, 77]
for j, at in enumerate(np.arange(6.55, 8.25, .12)):
    m.add(marimba(sc[j % 8] + (12 if j >= 8 else 0), .25), at, .3, .2 if j % 2 else -.2)
    if j % 4 == 0: m.add(bass(41 if j < 8 else 48, .25), at, .35)

# 8.3-9.8 arabayla kayma: yükselen fiuuu + hızlı bossa
m.add(sfx_slide(250, 1600, .7), 8.3, .3); m.add(sfx_whoosh(.6), 8.6, .5)
bossa(8.3, 9.75, g=1.0, shift=2, tempo=1.4)
m.add(sfx_boing(), 9.3, .35)

# 9.8 ANNEEE?!: dur + vuruş + gerilim
m.add(sfx_scratch(), 9.75, .5); m.add(sfx_thud(), 9.85, .8)
m.add(chord(brass, [41, 48, 53], .5), 9.85, .35)
m.add(sfx_tremolo(68, 1.0), 10.0, .12)

# 10.9-12.5 ağlama: Fa minör inen elektrik piyano
for j, (n, at) in enumerate(zip([68, 67, 65, 63, 61, 60], np.arange(10.95, 12.5, .26))):
    m.add(epiano(n, .6), at, .3)
    if j % 2 == 0: m.add(chord(epiano, [41, 48, 56], .6), at, .15)

# 12.5 annem! + 13.0 eve gidiyoruz: parlak marimba bossa + kalabalık
m.add(sfx_ding(96, .6), 12.5, .3); m.add(sfx_crowd(1.2), 13.0, .3)
bossa(12.5, 14.25, g=1.0, shift=0, tempo=1.15)
for j, at in enumerate(np.arange(13.0, 14.25, E / 2)):
    m.add(marimba([77, 81, 84, 89][j % 4], .2), at, .18, .3 if j % 2 else -.3)

# 14.3 "ekmeği unuttum": plak cızırtısı + iki alçak nota
m.add(sfx_scratch(.3), 14.25, .5); m.add(sfx_ding(89, .5), 14.6, .25)
m.add(bass(41, .5), 14.7, .4); m.add(bass(40, .5), 15.3, .4); m.add(bass(39, .6), 15.8, .4)

# 16.3 HAYIIR: dun dun dunnn
dun_dun_dunnn(m, 16.35, root=41, g=.45)
m.add(lp(noise(.8), .02) * 4 * np.exp(-tt(.8) * 3), 16.35, .4)

m.write(sys.argv[1] if len(sys.argv) > 1 else "muzik.wav")
print("ok", T)
