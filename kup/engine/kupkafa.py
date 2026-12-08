"""Küp kafa meme stili: ortak görüntü kütüphanesi.

Düz 2B, köşeleri yuvarlatılmış blok karakterler, canlı düz renkli setler, üstte sabit 2 satırlık beyaz başlık
(siyah kontur), büyük konturlu ses efekti yazıları (GÜM!, HAYIIR!), ~1-2 sn'lik kesmeler, her kesmede hafif zoom.
Dış ses YOK: yalnız müzik + efekt sesleri (ses.py). Dikey 1080x1920, 30 fps.

Kullanım (bir hikâyenin render.py'si):
    from kupkafa import *
    SHOTS = [(1.5, shot_a), (1.2, shot_b), ...]     # (süre sn, fonksiyon(t, d) -> RGBA görüntü)
    TOP = ["Öğretmen", "'tahtaya kim kalkmak ister?' dediğinde"]
    main(SHOTS, TOP)          # python3 render.py out.mp4   |   python3 render.py stills 0.5 3.2 ...
"""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_TOP = ImageFont.truetype(FB, 70)
F_SFX = ImageFont.truetype(FB, 120)
F_BUB = ImageFont.truetype(FB, 72)
F_SIGN = ImageFont.truetype(FB, 54)

# ------------------------------------------------------------ renkler
SKIN = (255, 212, 168)
INK = (30, 22, 20)
WHITE = (255, 255, 255)
MOUTH = (110, 30, 40)
BLUSH = (255, 165, 155)
SWEAT = (120, 190, 255)

# Varsayılan kahraman (her videoda AYNI ana karakter: kahverengi diken saç, turuncu kapüşonlu, lacivert pantolon)
HERO = dict(hair=(70, 44, 30), top=(255, 138, 40), top_d=(220, 104, 24), pants=(52, 66, 120), hair_style="spiky", hoodie=True)


def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)


def lerp(a, b, t): return a + (b - a) * t


def shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])


# ------------------------------------------------------------ karakter
EXPRS = ("normal", "happy", "nervous", "squeeze", "sick", "gulp", "relief", "shock", "angry", "smug", "sleep",
         "sweat", "cry", "dizzy", "talk")


def char(expr="normal", k=1.0, body=True, arm=None, green=0.0, hair=None, top=None, top_d=None, pants=None,
         hair_style=None, hoodie=None, glasses=False, mustache=False, skin=SKIN, look=0):
    """Önden görünüm. Tasarım alanı 400 x 700 birim (body=False ise 400 x 330, yalnız kafa). k = px/birim.
    arm: None | "up" (sağ kol ağza) | "wave" (iki kol yukarı) | "point" (sağ kol yana uzanır)
    hair_style: spiky | bun | long | short | bald.  look: göz bebeği yatay kayma (-1..1)."""
    P0 = HERO.copy()
    for kk_, v in dict(hair=hair, top=top, top_d=top_d, pants=pants, hair_style=hair_style, hoodie=hoodie).items():
        if v is not None: P0[kk_] = v
    if top is not None and top_d is None: P0["top_d"] = shade(top, .85)
    HAIR, TOP, TOP_D, PANTS = P0["hair"], P0["top"], P0["top_d"], P0["pants"]
    S = 2; kk = k * S
    hgt = 700 if body else 330
    im = Image.new("RGBA", (int(480 * kk), int((hgt + 40) * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ox, oy = 40, 40  # kenar payı (diken saç ve kollar taşmasın)
    P = lambda *v: [(x + (ox if i % 2 == 0 else oy)) * kk for i, x in enumerate(v)]
    def rr(b, r, f): d.rounded_rectangle(P(*b), radius=r * kk, fill=f)
    def poly(pts, f): d.polygon(P(*pts), fill=f)
    if body:
        rr((110, 560, 196, 690), 14, PANTS); rr((204, 560, 290, 690), 14, PANTS)
        rr((100, 676, 200, 700), 10, INK); rr((200, 676, 300, 700), 10, INK)
        rr((88, 300, 312, 575), 30, TOP)
        if P0["hoodie"]:
            rr((140, 440, 260, 520), 18, TOP_D)
            d.line(P(175, 310, 172, 400), fill=WHITE, width=int(7 * kk))
            d.line(P(225, 310, 228, 400), fill=WHITE, width=int(7 * kk))
        else:
            poly((160, 300, 240, 300, 200, 360), shade(TOP, 1.25))
        if arm == "up":
            rr((36, 310, 92, 520), 22, TOP); rr((34, 500, 94, 556), 14, skin)
            poly((310, 330, 360, 320, 300, 210, 262, 226), TOP); rr((246, 188, 306, 240), 14, skin)
        elif arm == "wave":
            poly((90, 330, 40, 320, 0, 140, 50, 130), TOP); rr((-6, 96, 54, 150), 14, skin)
            poly((310, 330, 360, 320, 400, 140, 350, 130), TOP); rr((346, 96, 406, 150), 14, skin)
        elif arm == "point":
            rr((36, 310, 92, 520), 22, TOP); rr((34, 500, 94, 556), 14, skin)
            rr((300, 320, 440, 372), 22, TOP); rr((424, 318, 470, 374), 14, skin)
        else:
            rr((36, 310, 92, 520), 22, TOP); rr((308, 310, 364, 520), 22, TOP)
            rr((34, 500, 94, 556), 14, skin); rr((306, 500, 366, 556), 14, skin)
    # kafa
    hc = tuple(int(lerp(c, g, green)) for c, g in zip(skin, (150, 210, 120)))
    rr((60, 30, 340, 310), 44, hc)
    rr((60, 250, 340, 310), 44, shade(hc, .93))
    rr((60, 30, 340, 250), 44, hc)
    # saç
    hs = P0["hair_style"]
    if hs == "spiky":
        rr((46, 10, 354, 96), 30, HAIR)
        for x0 in (60, 130, 200, 270):
            poly((x0, 40, x0 + 40, -14, x0 + 80, 40), HAIR)
        rr((46, 60, 92, 170), 18, HAIR); rr((308, 60, 354, 170), 18, HAIR)
    elif hs == "bun":
        rr((46, 10, 354, 100), 34, HAIR); d.ellipse(P(150, -40, 250, 40), fill=HAIR)
        rr((46, 60, 86, 200), 18, HAIR); rr((314, 60, 354, 200), 18, HAIR)
    elif hs == "long":
        rr((40, 6, 360, 104), 36, HAIR); rr((36, 60, 96, 360), 24, HAIR); rr((304, 60, 364, 360), 24, HAIR)
    elif hs == "short":
        rr((50, 14, 350, 84), 30, HAIR); rr((50, 50, 84, 140), 14, HAIR); rr((316, 50, 350, 140), 14, HAIR)
    elif hs == "bald":
        rr((54, 120, 82, 200), 12, HAIR); rr((318, 120, 346, 200), 12, HAIR)
    ey, lx, rx = 172, 140, 260
    lk = int(look * 10)
    def white_eye(x, r, pr, dx=0, dy=0):
        d.ellipse(P(x - r, ey - r, x + r, ey + r), fill=WHITE, outline=INK, width=int(5 * kk))
        d.ellipse(P(x - pr + dx, ey - pr + dy, x + pr + dx, ey + pr + dy), fill=INK)
    def drop(x, y):
        poly((x, y, x - 14, y + 40, x + 14, y + 40), SWEAT); d.ellipse(P(x - 16, y + 26, x + 16, y + 58), fill=SWEAT)
    if expr in ("normal", "talk"):
        for x in (lx, rx): d.rounded_rectangle(P(x - 12 + lk, ey - 22, x + 12 + lk, ey + 22), radius=12 * kk, fill=INK)
        if expr == "talk": d.ellipse(P(176, 212, 224, 256), fill=MOUTH)
        else: d.arc(P(165, 200, 235, 250), 20, 160, fill=INK, width=int(8 * kk))
    elif expr == "happy":
        for x in (lx, rx): d.arc(P(x - 26, ey - 12, x + 26, ey + 22), 200, 340, fill=INK, width=int(9 * kk))
        d.chord(P(150, 196, 250, 270), 0, 180, fill=MOUTH)
        d.ellipse(P(96, 200, 140, 224), fill=BLUSH); d.ellipse(P(260, 200, 304, 224), fill=BLUSH)
    elif expr in ("nervous", "sweat"):
        white_eye(lx, 34, 9, 4 + lk, 4); white_eye(rx, 34, 9, -4 + lk, 4)
        pts = [(160 + i * 10, 250 + (8 if i % 2 else -8)) for i in range(9)]
        d.line([((x + ox) * kk, (y + oy) * kk) for x, y in pts], fill=INK, width=int(7 * kk))
        drop(330, 70)
        if expr == "sweat": drop(76, 96); drop(300, 230)
    elif expr == "squeeze":
        for x, s in ((lx, 1), (rx, -1)):
            d.line(P(x - 28 * s, ey - 22, x + 20 * s, ey, x - 28 * s, ey + 22), fill=INK, width=int(11 * kk), joint="curve")
        d.rounded_rectangle(P(175, 228, 225, 246), radius=8 * kk, fill=INK)
    elif expr in ("sick", "dizzy"):
        for x in (lx, rx):
            for r in (28, 18, 8):
                d.arc(P(x - r, ey - r, x + r, ey + r), 0, 300, fill=INK, width=int(6 * kk))
        pts = [(150 + i * 12.5, 246 + (10 if i % 2 else -6)) for i in range(9)]
        d.polygon([((x + ox) * kk, (y + oy) * kk) for x, y in pts] + P(250, 270, 150, 270), fill=MOUTH)
    elif expr == "gulp":
        white_eye(lx, 36, 10); white_eye(rx, 36, 10)
        d.ellipse(P(90, 210, 150, 266), fill=BLUSH); d.ellipse(P(250, 210, 310, 266), fill=BLUSH)
    elif expr == "relief":
        for x in (lx, rx): d.arc(P(x - 26, ey - 12, x + 26, ey + 22), 200, 340, fill=INK, width=int(8 * kk))
        d.ellipse(P(186, 222, 214, 252), fill=MOUTH)
        d.ellipse(P(96, 200, 140, 224), fill=BLUSH); d.ellipse(P(260, 200, 304, 224), fill=BLUSH)
    elif expr == "shock":
        white_eye(lx, 46, 6); white_eye(rx, 46, 6)
        d.ellipse(P(168, 222, 232, 304), fill=MOUTH); d.ellipse(P(182, 272, 218, 298), fill=(230, 90, 100))
        d.line(P(105, 108, 165, 122), fill=INK, width=int(9 * kk)); d.line(P(295, 108, 235, 122), fill=INK, width=int(9 * kk))
    elif expr == "angry":
        for x in (lx, rx): d.rounded_rectangle(P(x - 12, ey - 14, x + 12, ey + 22), radius=12 * kk, fill=INK)
        d.line(P(100, 128, 168, 152), fill=INK, width=int(12 * kk)); d.line(P(300, 128, 232, 152), fill=INK, width=int(12 * kk))
        d.arc(P(165, 232, 235, 272), 200, 340, fill=INK, width=int(9 * kk))
    elif expr == "smug":
        for x in (lx, rx):
            d.rounded_rectangle(P(x - 26, ey - 4, x + 26, ey + 14), radius=8 * kk, fill=INK)
        d.arc(P(170, 200, 250, 250), 10, 150, fill=INK, width=int(8 * kk))
    elif expr == "sleep":
        for x in (lx, rx): d.arc(P(x - 24, ey - 14, x + 24, ey + 14), 20, 160, fill=INK, width=int(8 * kk))
        d.ellipse(P(186, 226, 214, 250), fill=MOUTH)
    elif expr == "cry":
        for x in (lx, rx): d.arc(P(x - 26, ey - 16, x + 26, ey + 18), 200, 340, fill=INK, width=int(9 * kk))
        d.rounded_rectangle(P(lx - 14, ey + 10, lx + 6, 300), radius=8 * kk, fill=SWEAT)
        d.rounded_rectangle(P(rx - 6, ey + 10, rx + 14, 300), radius=8 * kk, fill=SWEAT)
        d.chord(P(160, 226, 240, 290), 180, 360, fill=MOUTH)
    if glasses:
        for x in (lx, rx): d.rounded_rectangle(P(x - 44, ey - 36, x + 44, ey + 36), radius=16 * kk, outline=INK, width=int(7 * kk))
        d.line(P(184, ey - 6, 216, ey - 6), fill=INK, width=int(7 * kk))
    if mustache:
        rr((140, 196, 260, 226), 14, P0["hair"])
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


# ------------------------------------------------------------ yardımcılar
def put(im, spr, cx, cy):
    im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))


def scale(spr, s):
    return spr.resize((max(1, int(spr.width * s)), max(1, int(spr.height * s))), Image.BILINEAR)


def rot(spr, a):
    return spr.rotate(a, expand=True, resample=Image.BICUBIC)


def sprite(w, h, k, draw):
    """Prop çizimi için: draw(d, P, kk) tasarım biriminde (w x h) çizer; 2x süper örnekleme."""
    S = 2; kk = k * S
    im = Image.new("RGBA", (int(w * kk), int(h * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda *v: [x * kk for x in v]
    draw(d, P, kk)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)


def burst_bg(c1, c2, n=18, rotate=0.0):
    """Güneş ışını arka planı (şok / sevinç anları)."""
    im = Image.new("RGB", (W, H), c1); d = ImageDraw.Draw(im)
    cx, cy, R = W / 2, H / 2, 2400
    for i in range(n):
        a0 = rotate + i * math.tau / n; a1 = a0 + math.tau / n / 2
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=c2)
    return im.convert("RGBA")


def speed_lines(im, t, color=(255, 255, 255, 140), cx=540, cy=960):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = np.random.default_rng(int(t * 20))
    for _ in range(40):
        a = r.uniform(0, math.tau); r0 = r.uniform(520, 700)
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * 1500, cy + math.sin(a) * 1500)],
               fill=color, width=int(r.uniform(4, 14)))
    im.alpha_composite(lay)


def motion_lines(im, x, y, n=6, length=320, gap=80, side=1):
    """Koşan karakterin arkasına yatay hız çizgileri. side=1: çizgiler sağda (sola koşuyor)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    for i in range(n):
        yy = y + i * gap
        x0 = x + 200 * side
        dr.line([(x0, yy), (x0 + length * side, yy)], fill=(255, 255, 255, 200), width=10)
    im.alpha_composite(lay)


def sfx_text(im, txt, x, y, t, col=(255, 230, 60), rot_=-8, size=None):
    """Patlayarak gelen konturlu efekt yazısı. t: yazının göründüğü andan beri geçen sn."""
    a = ease(t / .12); s = 0.6 + 0.4 * a + 0.05 * math.sin(t * 30)
    f = F_SFX if size is None else ImageFont.truetype(FB, size)
    tw = int(f.getlength(txt)) + 40
    lay = Image.new("RGBA", (tw, int(f.size * 1.45)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((20, 10), txt, font=f, fill=col, stroke_width=10, stroke_fill=(30, 20, 20))
    lay = lay.rotate(rot_, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))))
    # ekrandan taşmasın
    x = min(max(x, lay.width / 2 + 20), W - lay.width / 2 - 20)
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


def bubble(im, txt, cx, y, t, tail_x=None, font=None, maxw=980):
    """Konuşma balonu (beyaz, yuvarlak). tail_x: kuyruğun işaret ettiği x (balon merkezine göre px)."""
    f = font or F_BUB
    a = ease(t / .15)
    tw = f.getlength(txt)
    if tw + 120 > maxw:
        f = ImageFont.truetype(FB, int(f.size * (maxw - 120) / tw)); tw = f.getlength(txt)
    bw, bh = int(tw + 120), int(f.size * 1.9)
    bub = Image.new("RGBA", (bw, bh + 50), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
    bd.rounded_rectangle([0, 0, bw, bh], radius=bh // 2, fill=WHITE, outline=INK, width=6)
    tx = bw * .7 if tail_x is None else bw / 2 + tail_x
    bd.polygon([(tx - 40, bh - 6), (tx + 30, bh - 6), (tx + 40, bh + 46)], fill=WHITE)
    bd.line([(tx - 40, bh - 3), (tx + 40, bh + 46), (tx + 30, bh - 3)], fill=INK, width=6)
    bd.text(((bw - tw) / 2, (bh - f.size * 1.2) / 2), txt, font=f, fill=INK)
    bub = bub.resize((max(1, int(bw * a)), max(1, int((bh + 50) * a))))
    cx = min(max(cx, bub.width / 2 + 16), W - bub.width / 2 - 16)
    im.alpha_composite(bub, (int(cx - bub.width / 2), int(y)))


def sign(im, txt_lines, cx, cy, bg=(255, 255, 255), fg=(200, 30, 30), border=(200, 30, 30), font=None):
    f = font or F_SIGN
    tw = max(f.getlength(l) for l in txt_lines); lh = f.size * 1.25
    bw, bh = tw + 70, lh * len(txt_lines) + 50
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], radius=14, fill=bg, outline=border, width=8)
    for i, l in enumerate(txt_lines):
        d.text((cx - f.getlength(l) / 2, cy - bh / 2 + 25 + i * lh), l, font=f, fill=fg)


def shake(t, amp=10, freq=50):
    return amp * math.sin(t * freq)


# ------------------------------------------------------------ çerçeve ve render
def make_frame(SHOTS, TOP, top_y=150):
    starts = np.cumsum([0] + [s[0] for s in SHOTS])
    def frame(t):
        i = int(np.searchsorted(starts, t, side="right") - 1); i = min(max(i, 0), len(SHOTS) - 1)
        lt = t - starts[i]; dur, fn = SHOTS[i]
        im = fn(lt, dur)
        z = 1.06 - 0.06 * ease(lt / .25)          # her kesmede hafif "punch-in"
        if z > 1.001:
            nw, nh = int(W * z), int(H * z)
            im = im.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
        d = ImageDraw.Draw(im)
        for k, line in enumerate(TOP):
            f = F_TOP
            if f.getlength(line) > W - 80: f = ImageFont.truetype(FB, int(70 * (W - 80) / f.getlength(line)))
            d.text(((W - f.getlength(line)) / 2, top_y + k * 88), line, font=f, fill=WHITE, stroke_width=10, stroke_fill=(20, 14, 12))
        return im.convert("RGB")
    return frame, starts


def main(SHOTS, TOP, audio=None):
    """python3 render.py <out.mp4> [müzik.wav]   |   python3 render.py stills t1 t2 ...  (kontrol kareleri: k_XX.XX.jpg)"""
    frame, starts = make_frame(SHOTS, TOP)
    total = float(starts[-1])
    if len(sys.argv) > 1 and sys.argv[1] == "stills":
        ts = [float(x) for x in sys.argv[2:]] or [float(s) + 0.6 for s in starts[:-1]]
        for t in ts:
            frame(t).resize((360, 640)).save(f"k_{t:05.2f}.jpg", quality=88)
        print("süre", total, "kesmeler", [round(float(s), 2) for s in starts]); return
    out = sys.argv[1]
    audio = sys.argv[2] if len(sys.argv) > 2 else audio
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio: cmd += ["-i", audio, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(round(total * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
    print("süre", total, "kesmeler", [round(float(s), 2) for s in starts])
