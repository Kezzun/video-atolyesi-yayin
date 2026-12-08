"""'Annen zorla balık yağı içirdiğinde' — blocky character meme, ~12 s."""
import math, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/opentype/inter/Inter-Black.otf"
F_TOP = ImageFont.truetype(FB, 70)
F_SFX = ImageFont.truetype(FB, 120)
F_BUB = ImageFont.truetype(FB, 78)
rng = np.random.default_rng(4)

SKIN = (255, 212, 168); SKIN_D = (232, 180, 136)
HAIR = (70, 44, 30); HOOD = (255, 138, 40); HOOD_D = (220, 104, 24)
PANTS = (52, 66, 120); INK = (30, 22, 20)
OIL = (240, 196, 60)

def ease(x):
    x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t

# ------------------------------------------------------------ character
def char(expr="normal", k=1.0, green=0.0, body=True, arm=None):
    """Front view. Design 400 x 700. k = px per unit (final)."""
    S = 2
    kk = k * S
    im = Image.new("RGBA", (int(400 * kk), int((700 if body else 330) * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    P = lambda *v: [x * kk for x in v]
    def rr(b, r, f): d.rounded_rectangle(P(*b), radius=r * kk, fill=f)
    if body:
        rr((110, 560, 196, 690), 14, PANTS); rr((204, 560, 290, 690), 14, PANTS)
        rr((100, 676, 200, 700), 10, INK); rr((200, 676, 300, 700), 10, INK)
        rr((88, 300, 312, 575), 30, HOOD)
        rr((140, 440, 260, 520), 18, HOOD_D)
        d.line(P(175, 310, 172, 400), fill=(255, 255, 255), width=int(7 * kk))
        d.line(P(225, 310, 228, 400), fill=(255, 255, 255), width=int(7 * kk))
        if arm == "up":  # right arm raised to mouth holding something
            rr((36, 310, 92, 520), 22, HOOD); rr((34, 500, 94, 556), 14, SKIN)
            d.polygon(P(310, 330, 360, 320, 300, 210, 262, 226), fill=HOOD)
            rr((246, 188, 306, 240), 14, SKIN)
        else:
            rr((36, 310, 92, 520), 22, HOOD); rr((308, 310, 364, 520), 22, HOOD)
            rr((34, 500, 94, 556), 14, SKIN); rr((306, 500, 366, 556), 14, SKIN)
    # head
    hc = tuple(int(lerp(c, g, green)) for c, g in zip(SKIN, (150, 210, 120)))
    rr((60, 30, 340, 310), 44, hc)
    rr((60, 250, 340, 310), 44, tuple(int(c * .93) for c in hc))
    rr((60, 30, 340, 250), 44, hc)
    # hair blocks
    rr((46, 10, 354, 96), 30, HAIR)
    for x0 in (60, 130, 200, 270):
        d.polygon(P(x0, 40, x0 + 40, -14, x0 + 80, 40), fill=HAIR)
    rr((46, 60, 92, 170), 18, HAIR); rr((308, 60, 354, 170), 18, HAIR)
    ey, lx, rx = 172, 140, 260
    def white_eye(x, r, pr, dx=0, dy=0):
        d.ellipse(P(x - r, ey - r, x + r, ey + r), fill=(255, 255, 255), outline=INK, width=int(5 * kk))
        d.ellipse(P(x - pr + dx, ey - pr + dy, x + pr + dx, ey + pr + dy), fill=INK)
    if expr == "normal":
        for x in (lx, rx): d.rounded_rectangle(P(x - 12, ey - 22, x + 12, ey + 22), radius=12 * kk, fill=INK)
        d.arc(P(165, 200, 235, 250), 20, 160, fill=INK, width=int(8 * kk))
    elif expr == "nervous":
        white_eye(lx, 34, 9, 4, 4); white_eye(rx, 34, 9, -4, 4)
        pts = [(160 + i * 10, 250 + (8 if i % 2 else -8)) for i in range(9)]
        d.line([(x * kk, y * kk) for x, y in pts], fill=INK, width=int(7 * kk))
        d.polygon(P(330, 70, 316, 110, 344, 110), fill=(120, 190, 255))
        d.ellipse(P(314, 96, 346, 128), fill=(120, 190, 255))
    elif expr == "squeeze":
        for x, s in ((lx, 1), (rx, -1)):
            d.line(P(x - 28 * s, ey - 22, x + 20 * s, ey, x - 28 * s, ey + 22), fill=INK, width=int(11 * kk), joint="curve")
        d.rounded_rectangle(P(175, 228, 225, 246), radius=8 * kk, fill=INK)
    elif expr == "sick":
        for x in (lx, rx):
            for r in (28, 18, 8):
                d.arc(P(x - r, ey - r, x + r, ey + r), 0, 300, fill=INK, width=int(6 * kk))
        pts = [(150 + i * 12.5, 246 + (10 if i % 2 else -6)) for i in range(9)]
        d.polygon([(x * kk, y * kk) for x, y in pts] + [(250 * kk, 270 * kk), (150 * kk, 270 * kk)], fill=(110, 30, 40))
    elif expr == "gulp":
        white_eye(lx, 36, 10); white_eye(rx, 36, 10)
        d.ellipse(P(90, 210, 150, 266), fill=(255, 170, 160)); d.ellipse(P(250, 210, 310, 266), fill=(255, 170, 160))
    elif expr == "relief":
        for x in (lx, rx): d.arc(P(x - 26, ey - 12, x + 26, ey + 22), 200, 340, fill=INK, width=int(8 * kk))
        d.ellipse(P(186, 222, 214, 252), fill=(110, 30, 40))
        d.ellipse(P(96, 200, 140, 224), fill=(255, 160, 150)); d.ellipse(P(260, 200, 304, 224), fill=(255, 160, 150))
    elif expr == "shock":
        white_eye(lx, 46, 6); white_eye(rx, 46, 6)
        d.ellipse(P(168, 222, 232, 304), fill=(110, 30, 40))
        d.ellipse(P(182, 272, 218, 298), fill=(230, 90, 100))
        d.line(P(105, 108, 165, 122), fill=INK, width=int(9 * kk)); d.line(P(295, 108, 235, 122), fill=INK, width=int(9 * kk))
    out = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    return out

# ------------------------------------------------------------ props
def spoon(k=1.0, full=True, angle=0):
    S = 2; kk = k * S
    im = Image.new("RGBA", (int(420 * kk), int(120 * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([110 * kk, 48 * kk, 420 * kk, 72 * kk], radius=12 * kk, fill=(190, 196, 206))
    d.ellipse([0, 10 * kk, 150 * kk, 110 * kk], fill=(205, 210, 220))
    d.ellipse([12 * kk, 22 * kk, 138 * kk, 98 * kk], fill=(170, 176, 188))
    if full:
        d.ellipse([20 * kk, 30 * kk, 130 * kk, 90 * kk], fill=OIL)
        d.ellipse([40 * kk, 38 * kk, 80 * kk, 56 * kk], fill=(255, 236, 150))
    im = im.resize((im.width // S, im.height // S), Image.LANCZOS)
    return im.rotate(angle, expand=True, resample=Image.BICUBIC) if angle else im

def mom_arm(k=1.0):
    S = 2; kk = k * S
    im = Image.new("RGBA", (int(700 * kk), int(200 * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([260 * kk, 50 * kk, 700 * kk, 170 * kk], radius=40 * kk, fill=(214, 70, 120))
    d.rounded_rectangle([250 * kk, 40 * kk, 300 * kk, 180 * kk], radius=20 * kk, fill=(240, 120, 160))
    d.rounded_rectangle([150 * kk, 66 * kk, 270 * kk, 156 * kk], radius=30 * kk, fill=SKIN)
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def bottle(k=1.0):
    S = 2; kk = k * S
    im = Image.new("RGBA", (int(220 * kk), int(480 * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20 * kk, 140 * kk, 200 * kk, 480 * kk], radius=40 * kk, fill=(150, 80, 20))
    d.rounded_rectangle([75 * kk, 40 * kk, 145 * kk, 160 * kk], radius=14 * kk, fill=(150, 80, 20))
    d.rounded_rectangle([65 * kk, 0, 155 * kk, 56 * kk], radius=10 * kk, fill=(240, 240, 240))
    d.rounded_rectangle([34 * kk, 230 * kk, 186 * kk, 390 * kk], radius=10 * kk, fill=(250, 244, 224))
    f = ImageFont.truetype(FB, int(34 * kk))
    for i, w in enumerate(("BALIK", "YAĞI")):
        tw = f.getlength(w)
        d.text(((110 * kk - tw / 2), (250 + i * 52) * kk), w, font=f, fill=(40, 90, 160))
    d.rounded_rectangle([40 * kk, 160 * kk, 62 * kk, 440 * kk], radius=10 * kk, fill=(200, 130, 60))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

def glass(k=1.0, fill=1.0):
    S = 2; kk = k * S
    im = Image.new("RGBA", (int(220 * kk), int(320 * kk)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(10 * kk, 0), (210 * kk, 0), (190 * kk, 320 * kk), (30 * kk, 320 * kk)], fill=(210, 235, 245, 120))
    if fill > 0:
        top = 320 - 290 * fill
        d.polygon([(int(lerp(30, 10, (320 - top) / 320) * kk), int(top * kk)), (int(lerp(190, 210, (320 - top) / 320) * kk), int(top * kk)),
                   (190 * kk, 310 * kk), (30 * kk, 310 * kk)], fill=(250, 250, 244, 255))
        d.ellipse([20 * kk, (top - 10) * kk, 200 * kk, (top + 14) * kk], fill=(255, 255, 255))
    d.line([(10 * kk, 0), (30 * kk, 320 * kk), (190 * kk, 320 * kk), (210 * kk, 0)], fill=(160, 200, 220), width=int(6 * kk))
    d.line([(40 * kk, 30 * kk), (56 * kk, 280 * kk)], fill=(255, 255, 255, 180), width=int(10 * kk))
    return im.resize((im.width // S, im.height // S), Image.LANCZOS)

# ------------------------------------------------------------ backgrounds
def kitchen(close=False):
    im = Image.new("RGB", (W, H), (120, 200, 196))
    d = ImageDraw.Draw(im)
    tile = 120 if not close else 200
    for y in range(0, H, tile):
        for x in range(0, W, tile):
            d.rectangle([x + 3, y + 3, x + tile - 3, y + tile - 3], fill=(136, 214, 208))
    if not close:
        d.rectangle([0, 0, W, 360], fill=(176, 116, 70))
        for x in range(0, W, 270):
            d.rectangle([x + 10, 20, x + 260, 340], fill=(196, 136, 86))
            d.rounded_rectangle([x + 120, 160, x + 150, 230], radius=8, fill=(240, 220, 160))
        d.rectangle([0, 1480, W, H], fill=(176, 116, 70))
        d.rectangle([0, 1440, W, 1500], fill=(70, 80, 90))
        d.rectangle([700, 700, 1000, 1000], fill=(250, 250, 250)); d.rectangle([716, 716, 984, 984], fill=(180, 224, 250))
        d.line([(850, 716), (850, 984)], fill=(250, 250, 250), width=14); d.line([(716, 850), (984, 850)], fill=(250, 250, 250), width=14)
    else:
        d.rectangle([0, 1300, W, H], fill=(70, 80, 90))
        d.rectangle([0, 1300, W, 1340], fill=(96, 106, 116))
    return im

BG_K = kitchen(); BG_C = kitchen(True)

def speed_lines(im, t, color=(255, 255, 255, 140)):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = np.random.default_rng(int(t * 20))
    for _ in range(40):
        a = r.uniform(0, math.tau); r0 = r.uniform(520, 700)
        d.line([(540 + math.cos(a) * r0, 960 + math.sin(a) * r0), (540 + math.cos(a) * 1300, 960 + math.sin(a) * 1300)], fill=color, width=int(r.uniform(4, 14)))
    im.alpha_composite(lay)

def sfx_text(im, txt, x, y, t, col=(255, 230, 60), rot=-8):
    a = ease(t / .12); s = 0.6 + 0.4 * a + 0.05 * math.sin(t * 30)
    f = F_SFX
    tw = int(f.getlength(txt)) + 40
    lay = Image.new("RGBA", (tw, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((20, 10), txt, font=f, fill=col, stroke_width=10, stroke_fill=(30, 20, 20))
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.width * s)), max(1, int(lay.height * s))))
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))

def put(im, spr, cx, cy):
    im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

# ------------------------------------------------------------ prerendered sprites
C_MID = {e: char(e, 1.7) for e in ("normal", "nervous", "shock")}
C_BIG = {e: char(e, 2.9, body=False) for e in ("nervous", "squeeze", "gulp", "relief", "shock")}
C_SICK = [char("sick", 2.9, green=g, body=False) for g in np.linspace(0, 1, 8)]
C_RUN = char("squeeze", 1.4, green=.6)
C_UP = char("gulp", 1.7, arm="up")
SPOON_F = spoon(1.6); SPOON_E = spoon(1.6, full=False)
ARM = mom_arm(1.6); BOT = bottle(1.7); GL = glass(1.2)

# ------------------------------------------------------------ shots
def shot_pour(t, d):  # bottle pours into spoon (close)
    im = BG_C.convert("RGBA")
    put(im, spoon(2.4), 520, 1210)
    bx, by = 600, lerp(520, 560, ease(t / .4))
    b = BOT.rotate(lerp(0, 120, ease(t / .45)), expand=True, resample=Image.BICUBIC)
    put(im, b, bx + 40, by)
    dr = ImageDraw.Draw(im)
    if t > .4:
        w = 22 + 6 * math.sin(t * 20)
        dr.rounded_rectangle([440 - w / 2, 640, 440 + w / 2, 1190], radius=10, fill=OIL)
        dr.ellipse([400, 1170, 490, 1210], fill=OIL)
    return im

def shot_nervous(t, d):
    im = BG_K.convert("RGBA")
    put(im, C_MID["nervous"], 440 + 6 * math.sin(t * 40), 1120)
    x = lerp(1400, 900, ease(t / .6))
    put(im, ARM, x + 140, 945)
    put(im, SPOON_F, x - 230, 955)
    return im

def shot_spoon_in(t, d):
    im = BG_C.convert("RGBA")
    e = "nervous" if t < .55 else "squeeze"
    sh = 10 * math.sin(t * 50) if t > .55 else 0
    put(im, C_BIG[e], 540 + sh, 980)
    x = lerp(1250, 760, ease(t / .5))
    put(im, ARM, x + 300, 1080)
    put(im, SPOON_F if t < .55 else SPOON_E, x - 70, 1090)
    if t > .6:
        sfx_text(im, "GLUK!", 300, 520, t - .6)
    return im

def shot_sick(t, d):
    im = BG_C.convert("RGBA")
    g = min(7, int(t / d * 10))
    sh = 16 * math.sin(t * 70)
    put(im, C_SICK[g], 540 + sh, 980)
    lay = Image.new("RGBA", (W, H), (60, 160, 60, int(70 * ease(t / d)))); im.alpha_composite(lay)
    sfx_text(im, "BRRRR", 540, 470, t, col=(160, 240, 120), rot=6)
    return im

def shot_run(t, d):
    im = BG_K.convert("RGBA")
    x = lerp(1300, -300, t / d)
    bob = abs(math.sin(t * 22)) * 30
    put(im, C_RUN, x, 1130 - bob)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    for i in range(6):
        y = 900 + i * 80
        dr.line([(x + 200, y), (x + 520, y)], fill=(255, 255, 255, 200), width=10)
    im.alpha_composite(lay)
    sfx_text(im, "AYRAN!", 540, 470, t, rot=-6)
    return im

def shot_chug(t, d):
    im = BG_C.convert("RGBA")
    put(im, C_BIG["gulp"], 540, 980 + 8 * math.sin(t * 16))
    lev = max(0.05, 1 - t / d)
    g = glass(1.6, lev).rotate(lerp(20, 60, t / d), expand=True, resample=Image.BICUBIC)
    put(im, g, 600, 1290)
    if int(t * 4) % 2 == 0:
        sfx_text(im, "GLK GLK", 540, 470, (t * 4) % 1, col=(255, 255, 255))
    return im

def shot_relief(t, d):
    im = BG_C.convert("RGBA")
    s = 1 + 0.02 * math.sin(t * 3)
    spr = C_BIG["relief"]
    spr = spr.resize((int(spr.width * s), int(spr.height * s)))
    put(im, spr, 540, 980)
    sfx_text(im, "Ohh...", 540, 500, t, col=(255, 255, 255), rot=0)
    return im

def shot_again(t, d):
    im = BG_K.convert("RGBA")
    if t < .9:
        put(im, C_MID["normal"], 440, 1120)
        x = lerp(1400, 880, ease(t / .45))
        put(im, ARM, x + 140, 945); put(im, SPOON_F, x - 230, 955)
        if t > .4:
            a = ease((t - .4) / .15)
            bub = Image.new("RGBA", (760, 230), (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
            bd.rounded_rectangle([0, 0, 760, 190], radius=60, fill=(255, 255, 255))
            bd.polygon([(560, 180), (640, 180), (650, 230)], fill=(255, 255, 255))
            txt = "Bir kaşık daha!"
            bd.text(((760 - F_BUB.getlength(txt)) / 2, 50), txt, font=F_BUB, fill=(30, 22, 20))
            bub = bub.resize((int(760 * a) or 1, int(230 * a) or 1))
            im.alpha_composite(bub, (int(560 - bub.width / 2), 470))
    else:
        u = t - .9
        z = 1 + 0.5 * ease(u / .5)
        spr = C_BIG["shock"]
        spr = spr.resize((int(spr.width * z), int(spr.height * z)))
        bg = BG_C.convert("RGBA")
        speed_lines(bg, t)
        im = bg
        put(im, spr, 540 + 8 * math.sin(t * 60), 1000)
        sfx_text(im, "HAYIIR!", 540, 420, u, col=(255, 80, 70))
    return im

SHOTS = [(1.5, shot_pour), (1.5, shot_nervous), (1.4, shot_spoon_in), (1.3, shot_sick),
         (1.2, shot_run), (1.7, shot_chug), (1.1, shot_relief), (2.3, shot_again)]
STARTS = np.cumsum([0] + [s[0] for s in SHOTS])
TOTAL = float(STARTS[-1])

TOP = ["Annen zorla", "balık yağı içirdiğinde"]

def frame(t):
    i = int(np.searchsorted(STARTS, t, side="right") - 1); i = min(i, len(SHOTS) - 1)
    lt = t - STARTS[i]; dur, fn = SHOTS[i]
    im = fn(lt, dur)
    # slight punch-in at each cut
    z = 1.06 - 0.06 * ease(lt / .25)
    if z > 1.001:
        nw, nh = int(W * z), int(H * z)
        im = im.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
    d = ImageDraw.Draw(im)
    for k, line in enumerate(TOP):
        d.text(((W - F_TOP.getlength(line)) / 2, 150 + k * 88), line, font=F_TOP, fill=(255, 255, 255), stroke_width=10, stroke_fill=(20, 14, 12))
    return im.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        for ts in sys.argv[2:]:
            frame(float(ts)).resize((270, 480)).save(f"m_{float(ts):05.2f}.jpg")
        sys.exit()
    out = sys.argv[1]
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(int(round(TOTAL * FPS))):
        p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); p.wait()
    print(TOTAL, list(STARTS))
