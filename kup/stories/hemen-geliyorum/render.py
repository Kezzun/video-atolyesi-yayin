"""Annen markette 'Burada bekle, hemen geliyorum' dediğinde — küp kafa meme, ~18 sn."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../engine"))
from kupkafa import *

TOP = ["Annen markette “Burada bekle,", "hemen geliyorum” dediğinde"]

# ------------------------------------------------------------ setler
WALL = (232, 240, 248); FLOOR = (214, 220, 226); FLOOR2 = (196, 204, 212); SHELF = (236, 120, 70); SHELF_D = (200, 92, 52)
PRODUCTS = [(230, 70, 70), (250, 200, 60), (80, 170, 230), (110, 200, 120), (180, 110, 210), (255, 150, 60), (240, 240, 240)]


def shelf_unit(d, x0, x1, y0, y1, seed):
    r = np.random.default_rng(seed)
    d.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=SHELF_D)
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1], fill=(250, 246, 236))
    rows = 4; rh = (y1 - y0 - 14) / rows
    for i in range(rows):
        by = y0 + 14 + (i + 1) * rh
        x = x0 + 24
        while x < x1 - 60:
            w = int(r.uniform(40, 80)); h = int(r.uniform(rh * .45, rh * .8))
            c = PRODUCTS[int(r.integers(len(PRODUCTS)))]
            d.rounded_rectangle([x, by - 16 - h, x + w, by - 16], radius=6, fill=c)
            d.rectangle([x + 8, by - 16 - h * .6, x + w - 8, by - 16 - h * .4], fill=shade(c, 1.3) if sum(c) < 600 else (200, 60, 60))
            x += w + 8
        d.rectangle([x0 + 14, by - 18, x1 - 14, by], fill=SHELF)
        # fiyat etiketleri
        for px in range(int(x0 + 40), int(x1 - 80), 150):
            d.rectangle([px, by - 14, px + 56, by - 2], fill=(255, 230, 60))


def market():
    im = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 360], fill=(210, 224, 238))
    for x in (120, 540, 960): d.rounded_rectangle([x - 110, 380, x + 110, 400], radius=8, fill=WHITE)  # lambalar
    shelf_unit(d, -40, 500, 500, 1300, 3)
    shelf_unit(d, 580, 1120, 500, 1300, 9)
    d.rectangle([0, 1300, W, H], fill=FLOOR)
    for y in range(1300, H, 110): d.line([(0, y), (W, y)], fill=FLOOR2, width=5)
    for x in range(0, W + 200, 200): d.line([(x, 1300), (x + (x - 540) * .6, H)], fill=FLOOR2, width=5)
    # asılı reyon tabelası (markasız)
    d.line([(540, 360), (540, 420)], fill=INK, width=6)
    d.rounded_rectangle([360, 420, 720, 490], radius=14, fill=(60, 150, 90))
    f = ImageFont.truetype(FB, 46); d.text((540 - f.getlength("KAHVALTILIK") / 2, 430), "KAHVALTILIK", font=f, fill=WHITE)
    return im


def close_bg():
    im = Image.new("RGB", (W, H), (250, 246, 236)); d = ImageDraw.Draw(im)
    shelf_unit(d, -60, W + 60, 300, 1500, 21)
    d.rectangle([0, 1500, W, H], fill=FLOOR)
    im = Image.blend(im, Image.new("RGB", (W, H), (250, 246, 236)), .35)
    return im


def apple_bg():
    im = Image.new("RGB", (W, H), (120, 190, 120)); d = ImageDraw.Draw(im)
    d.rectangle([0, 1380, W, H], fill=(150, 100, 60)); d.rectangle([0, 1380, W, 1420], fill=(176, 124, 80))
    return im


BG_MARKET = market(); BG_CLOSE = close_bg(); BG_APPLE = apple_bg()

MOM = dict(hair=(90, 50, 40), top=(190, 70, 130), hair_style="long", hoodie=False, pants=(70, 60, 90))


def cart(k=1.0):
    def dr(d, P, kk):
        g = (150, 160, 175); gd = (110, 120, 135)
        d.polygon(P(0, 20, 460, 20, 420, 260, 50, 260), fill=(0, 0, 0, 0), outline=gd, width=int(14 * kk))
        for x in range(40, 440, 50): d.line(P(x, 24, x * .92 + 30, 256), fill=g, width=int(6 * kk))
        for y in range(70, 250, 55): d.line(P(10 + y * .15, y, 450 - y * .15, y), fill=g, width=int(6 * kk))
        d.line(P(460, 20, 520, -40), fill=gd, width=int(14 * kk)); d.rounded_rectangle(P(500, -60, 560, -30), radius=10 * kk, fill=(220, 60, 60))
        d.line(P(70, 260, 60, 330), fill=gd, width=int(12 * kk)); d.line(P(400, 260, 410, 330), fill=gd, width=int(12 * kk))
        d.line(P(40, 330, 440, 330), fill=gd, width=int(12 * kk))
        for x in (60, 410): d.ellipse(P(x - 26, 336, x + 26, 388), fill=INK)
    im = sprite(580, 400, k, dr)
    out = Image.new("RGBA", (im.width, im.height + int(70 * k)), (0, 0, 0, 0)); out.alpha_composite(im, (0, int(70 * k)))
    return out


def clock(k=1.0, ang=0.0, ang2=0.0):
    def dr(d, P, kk):
        d.ellipse(P(0, 0, 400, 400), fill=WHITE, outline=INK, width=int(16 * kk))
        for i in range(12):
            a = i * math.tau / 12
            d.line(P(200 + 160 * math.sin(a), 200 - 160 * math.cos(a), 200 + 180 * math.sin(a), 200 - 180 * math.cos(a)), fill=INK, width=int(10 * kk))
        d.line(P(200, 200, 200 + 110 * math.sin(ang2), 200 - 110 * math.cos(ang2)), fill=INK, width=int(18 * kk))
        d.line(P(200, 200, 200 + 160 * math.sin(ang), 200 - 160 * math.cos(ang)), fill=(220, 60, 60), width=int(10 * kk))
        d.ellipse(P(184, 184, 216, 216), fill=INK)
    return sprite(400, 400, k, dr)


def apples(k=1.0):
    def dr(d, P, kk):
        r = 44
        for row in range(5):
            n = 7 - row
            for i in range(n):
                cx = 60 + row * r + i * 2 * r; cy = 470 - row * 76
                d.ellipse(P(cx - r, cy - r, cx + r, cy + r), fill=(220, 50, 50) if (i + row) % 3 else (240, 90, 60), outline=(160, 30, 30), width=int(4 * kk))
                d.ellipse(P(cx - 22, cy - 26, cx - 6, cy - 10), fill=(255, 160, 150))
                d.line(P(cx, cy - r + 4, cx + 6, cy - r - 14), fill=(100, 70, 40), width=int(6 * kk))
    return sprite(660, 530, k, dr)


def bread(k=1.0):
    def dr(d, P, kk):
        d.rounded_rectangle(P(0, 0, 360, 150), radius=70 * kk, fill=(220, 160, 80))
        for x in (80, 160, 240): d.line(P(x, 30, x + 40, 110), fill=(180, 120, 50), width=int(12 * kk))
    return sprite(360, 150, k, dr)


# ------------------------------------------------------------ hazır sprite'lar
M_MID = {e: char(e, 1.35, **MOM) for e in ("talk", "normal", "happy")}
M_BIG = {e: char(e, 2.6, body=False, **MOM) for e in ("talk", "happy", "smug")}
H_MID = {e: char(e, 1.35) for e in ("happy", "normal", "sleep", "smug")}
H_BIG = {e: char(e, 2.6, body=False) for e in ("shock", "sleep", "nervous", "cry", "relief", "happy", "dizzy")}
H_WAVE = char("happy", 1.5, arm="wave")
H_POINT = char("smug", 1.6, arm="point")
CART = cart(1.35); CART_BIG = cart(1.9); APPLES = apples(1.4); BREAD = bread(1.6)


# ------------------------------------------------------------ çekimler
def shot_ask(t, d):
    im = BG_MARKET.convert("RGBA")
    put(im, M_MID["talk" if int(t * 8) % 2 else "normal"], 300, 1230)
    put(im, H_MID["normal"], 760, 1270); put(im, CART, 820, 1520)
    if t > .25: bubble(im, "Burada bekle, hemen geliyorum!", 540, 560, t - .25, tail_x=-220, font=ImageFont.truetype(FB, 60))
    return im


def shot_leave(t, d):
    im = BG_MARKET.convert("RGBA")
    x = lerp(300, -260, ease(t / d)); bob = abs(math.sin(t * 9)) * 16
    put(im, M_MID["happy"], x, 1230 - bob)
    put(im, H_WAVE, 760, 1250); put(im, CART, 820, 1560)
    if t > .2: bubble(im, "Tamam anne!", 760, 560, t - .2, tail_x=0)
    return im


def shot_clock(t, d):
    im = burst_bg((90, 160, 220), (76, 144, 204), rotate=t * .4)
    a = t * 14; put(im, clock(2.0, a, a / 12), 540, 1050)
    sfx_text(im, "10 DAKİKA SONRA…", 540, 560, t, col=WHITE, rot_=0, size=84)
    return im


def shot_bored(t, d):
    im = BG_CLOSE.convert("RGBA")
    put(im, H_BIG["sleep"], 540, 1050 + 10 * math.sin(t * 3))
    put(im, CART_BIG, 560, 1650)
    if t > .35: bubble(im, "Nerede kaldı bu?", 540, 520, t - .35, tail_x=0)
    if t > .9: sfx_text(im, "Zzz…", 860, 800, t - .9, col=(120, 200, 255), rot_=10, size=90)
    return im


def shot_apples(t, d):       # deneme 1: elmaları say
    im = BG_APPLE.convert("RGBA")
    put(im, H_MID["smug"], 830, 1130)
    put(im, APPLES, 400, 1160)
    n = 280 + int(t * 20)
    if t > .2: bubble(im, f"Elmaları saydım: {n}", 540, 520, t - .2, tail_x=200)
    return im


def shot_ride(t, d):         # deneme 2: arabaya binip kay
    im = BG_MARKET.convert("RGBA")
    x = lerp(1250, -250, t / d)
    motion_lines(im, x, 1200, n=5, side=1)
    put(im, H_BIG["happy"].resize((int(H_BIG["happy"].width * .62), int(H_BIG["happy"].height * .62))), x + 10, 1250)
    put(im, CART, x + 40, 1520)
    sfx_text(im, "VIIIIN!", 540, 640, t, col=(255, 230, 60), rot_=-6)
    return im


def shot_alone(t, d):        # anne yok!
    im = burst_bg((240, 90, 80), (225, 70, 64), rotate=t * .3)
    speed_lines(im, t)
    put(im, H_BIG["shock"], 540 + shake(t, 8, 60), 1050)
    sfx_text(im, "ANNEEE?!", 540, 580, t, col=(255, 230, 60))
    return im


def shot_cry(t, d):
    im = BG_CLOSE.convert("RGBA")
    put(im, H_BIG["cry"], 540 + shake(t, 3, 30), 1050)
    put(im, CART_BIG, 560, 1650)
    if t > .3: bubble(im, "Beni unuttu galiba…", 540, 520, t - .3, tail_x=0)
    return im


def shot_back(t, d):         # umut: anne geri geldi
    im = burst_bg((255, 214, 70), (255, 196, 40), rotate=t * .8)
    if t < .5:
        put(im, H_BIG["relief"], 540, 1050)
        sfx_text(im, "ANNEM!", 540, 580, t, col=(120, 230, 110), rot_=-6)
    else:
        u = t - .5
        put(im, M_MID["happy"], 300, 1230)
        put(im, H_WAVE, 760, 1240 - abs(math.sin(u * 9)) * 70)
        sfx_text(im, "EVE GİDİYORUZ!", 540, 580, u, col=(120, 230, 110), rot_=-6, size=96)
    return im


def shot_bread(t, d):
    im = BG_CLOSE.convert("RGBA")
    put(im, M_BIG["smug" if t < .3 or int(t * 8) % 2 == 0 else "talk"], 540, 1050)
    if t > .25: bubble(im, "Dur, ekmeği unuttum! Bekle!", 540, 520, t - .25, tail_x=0, font=ImageFont.truetype(FB, 64))
    put(im, rot(BREAD, 10 * math.sin(t * 5)), 830, 1560)
    return im


def shot_no(t, d):
    im = BG_CLOSE.convert("RGBA")
    speed_lines(im, t)
    z = 1 + 0.3 * ease(t / .5)
    put(im, scale(H_BIG["shock"], z), 540 + shake(t, 8, 60), 1090)
    sfx_text(im, "HAYIIR!", 540, 520, t, col=(255, 80, 70))
    return im


SHOTS = [(2.2, shot_ask), (1.3, shot_leave), (1.3, shot_clock), (1.7, shot_bored), (1.8, shot_apples),
         (1.5, shot_ride), (1.1, shot_alone), (1.6, shot_cry), (1.8, shot_back), (2.0, shot_bread), (2.3, shot_no)]

if __name__ == "__main__":
    main(SHOTS, TOP)
