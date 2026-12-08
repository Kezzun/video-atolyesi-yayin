"""Öğretmen 'Tahtaya kim kalkmak ister?' dediğinde — küp kafa meme, ~17 sn."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../engine"))
from kupkafa import *

TOP = ["Öğretmen “Tahtaya kim", "kalkmak ister?” dediğinde"]

# ------------------------------------------------------------ setler
WALL = (246, 226, 170); WALL2 = (236, 212, 150); FLOOR = (168, 112, 70); BOARD = (46, 92, 70); WOOD = (150, 96, 56)


def classroom():
    im = Image.new("RGB", (W, H), WALL); d = ImageDraw.Draw(im)
    d.rectangle([0, 1240, W, 1290], fill=WALL2)
    d.rectangle([0, 1290, W, H], fill=FLOOR)
    for x in range(0, W, 180): d.line([(x, 1290), (x - 120, H)], fill=(150, 98, 60), width=6)
    # kara tahta (solda)
    d.rounded_rectangle([40, 520, 620, 960], radius=16, fill=WOOD)
    d.rectangle([60, 540, 600, 940], fill=BOARD)
    d.rectangle([60, 940, 600, 962], fill=(120, 76, 44))
    d.text((100, 580), "2 + 2 = 4", font=ImageFont.truetype(FB, 60), fill=(230, 240, 230))
    # pencere (sağ üst)
    d.rectangle([720, 470, 1020, 840], fill=WHITE); d.rectangle([738, 488, 1002, 822], fill=(170, 220, 250))
    d.line([(870, 488), (870, 822)], fill=WHITE, width=14); d.line([(738, 655), (1002, 655)], fill=WHITE, width=14)
    # saat
    d.ellipse([340, 380, 440, 480], fill=WHITE, outline=INK, width=6); d.line([(390, 430), (390, 395)], fill=INK, width=6); d.line([(390, 430), (420, 440)], fill=INK, width=6)
    return im


def close_bg(col=WALL):
    im = Image.new("RGB", (W, H), col); d = ImageDraw.Draw(im)
    d.rectangle([0, 1380, W, H], fill=WOOD); d.rectangle([0, 1380, W, 1420], fill=(176, 120, 72))
    return im


def board_close():
    im = Image.new("RGB", (W, H), WOOD); d = ImageDraw.Draw(im)
    d.rectangle([30, 380, W - 30, 1500], fill=BOARD)
    f = ImageFont.truetype(FB, 120)
    for i, l in enumerate(("3x + 5 = 47", "x = ?")):
        d.text(((W - f.getlength(l)) / 2, 560 + i * 190), l, font=f, fill=(235, 242, 235))
    d.rectangle([0, 1500, W, H], fill=FLOOR)
    return im


BG_CLASS = classroom(); BG_CLOSE = close_bg(); BG_BOARD = board_close()

TEACHER = dict(hair=(60, 60, 70), top=(70, 150, 110), hair_style="bun", hoodie=False, glasses=True, pants=(60, 60, 70))


def desk(k=1.0):
    def dr(d, P, kk):
        d.rounded_rectangle(P(0, 0, 520, 60), radius=12 * kk, fill=(196, 140, 86))
        d.rectangle(P(20, 60, 500, 90), fill=(160, 104, 60))
        d.rectangle(P(40, 90, 80, 330), fill=(120, 120, 130)); d.rectangle(P(440, 90, 480, 330), fill=(120, 120, 130))
    return sprite(520, 330, k, dr)


def book(k=1.0):
    def dr(d, P, kk):
        d.rounded_rectangle(P(0, 0, 420, 520), radius=18 * kk, fill=(200, 60, 60))
        d.rectangle(P(196, 0, 224, 520), fill=(150, 40, 40))
        f = ImageFont.truetype(FB, int(58 * kk))
        for i, w in enumerate(("MATE", "MATİK")):
            d.text(((210 * kk - f.getlength(w) / 2), (170 + i * 80) * kk), w, font=f, fill=(255, 236, 200))
    return sprite(420, 520, k, dr)


# ------------------------------------------------------------ hazır sprite'lar
T_MID = {e: char(e, 1.5, **TEACHER) for e in ("talk", "smug", "normal")}
T_POINT = char("angry", 1.5, arm="point", **TEACHER)
T_BIG = {e: char(e, 2.6, body=False, **TEACHER) for e in ("talk", "smug", "angry")}
H_MID = {e: char(e, 1.35) for e in ("normal", "nervous", "sweat", "smug")}
H_BIG = {e: char(e, 2.6, body=False) for e in ("nervous", "shock", "sweat", "dizzy", "happy", "smug")}
H_WAVE = char("happy", 1.6, arm="wave")
SMUG_LOOK = char("smug", 1.35)
DESK = desk(1.4); DESK_BIG = desk(2.1); BOOK = book(1.7)


# ------------------------------------------------------------ çekimler
def shot_ask(t, d):
    im = BG_CLASS.convert("RGBA")
    put(im, T_MID["talk" if int(t * 8) % 2 else "normal"], 270, 1080)
    put(im, H_MID["normal"], 830, 1180); put(im, DESK, 830, 1420)
    if t > .25: bubble(im, "Tahtaya kim kalkmak ister?", 540, 330, t - .25, tail_x=-200, font=ImageFont.truetype(FB, 62))
    return im


def shot_eyvah(t, d):
    im = burst_bg((240, 90, 80), (225, 70, 64), rotate=t * .3)
    speed_lines(im, t)
    put(im, H_BIG["shock"], 540 + shake(t, 8, 60), 1000)
    sfx_text(im, "EYVAH!", 540, 520, t, col=(255, 230, 60))
    return im


def shot_book(t, d):          # deneme 1: kitabın arkasına saklan
    im = BG_CLOSE.convert("RGBA")
    up = ease(t / .3)
    put(im, H_BIG["nervous"], 540, 1000)
    put(im, BOOK, 540, lerp(1700, 1130, up))
    put(im, DESK_BIG, 540, 1560)
    if t > .5: bubble(im, "Beni görmüyor…", 560, 380, t - .5, tail_x=0)
    return im


def shot_duck(t, d):          # deneme 2: sıranın altına eğil
    im = BG_CLOSE.convert("RGBA")
    y = lerp(1000, 1500, ease((t - .2) / .25))
    put(im, H_BIG["sweat"], 540, y)
    put(im, DESK_BIG, 540, 1560)
    if t > .45: sfx_text(im, "HOP!", 760, 760, t - .45, col=(120, 220, 255), rot_=8)
    if t > .7: bubble(im, "Bağcığım çözülmüş…", 520, 380, t - .7, tail_x=-60)
    return im


def shot_window(t, d):        # deneme 3: pencereden dışarı bak, ıslık
    im = BG_CLASS.convert("RGBA")
    put(im, T_MID["normal"], 270, 1080)
    put(im, SMUG_LOOK, 830, 1180 + 4 * math.sin(t * 6)); put(im, DESK, 830, 1420)
    sfx_text(im, "Fıı fıı…", 780, 420, t, col=WHITE, rot_=4, size=100)
    return im


def shot_point(t, d):
    im = burst_bg((80, 150, 110), (66, 132, 96))
    put(im, T_BIG["angry"], 540, 1000 + shake(t, 4, 40))
    if t > .2: bubble(im, "SEN! Arka sıra!", 540, 380, t - .2, tail_x=0, font=ImageFont.truetype(FB, 84))
    return im


def shot_walk(t, d):
    im = BG_CLASS.convert("RGBA")
    put(im, T_MID["smug"], 200, 1080)
    x = lerp(900, 560, t / d); bob = abs(math.sin(t * 6)) * 14
    put(im, H_MID["sweat"], x, 1180 - bob)
    sfx_text(im, "TIK… TIK…", 760, 420, t, col=WHITE, rot_=0, size=90)
    return im


def shot_board(t, d):
    im = BG_BOARD.convert("RGBA")
    e = "sweat" if t < .8 else "dizzy"
    put(im, H_BIG[e], 540 + (shake(t, 10, 70) if e == "dizzy" else 0), 1320)
    if t > .8: sfx_text(im, "?!?!", 820, 1000, t - .8, col=(255, 230, 60), rot_=12)
    return im


def shot_bell(t, d):
    im = burst_bg((255, 214, 70), (255, 196, 40), rotate=t * .8)
    if t < .55:
        put(im, H_BIG["dizzy"], 540, 1000)
        sfx_text(im, "ZIRRRR!", 540, 520, t, col=(255, 80, 70), rot_=-6)
    else:
        u = t - .55
        put(im, H_WAVE, 540, 1260 - abs(math.sin(u * 9)) * 70)
        sfx_text(im, "KURTULDUM!", 540, 520, u, col=(120, 230, 110), rot_=-6, size=110)
    return im


def shot_tomorrow(t, d):
    im = BG_CLOSE.convert("RGBA")
    put(im, T_BIG["smug" if t < .35 or int(t * 8) % 2 == 0 else "talk"], 540, 1000)
    if t > .25: bubble(im, "Yarın ilk sen kalkıyorsun!", 540, 380, t - .25, tail_x=0, font=ImageFont.truetype(FB, 66))
    return im


def shot_no(t, d):
    im = BG_CLOSE.convert("RGBA")
    speed_lines(im, t)
    z = 1 + 0.5 * ease(t / .5)
    put(im, scale(H_BIG["shock"], z), 540 + shake(t, 8, 60), 1040)
    sfx_text(im, "HAYIIR!", 540, 460, t, col=(255, 80, 70))
    return im


SHOTS = [(2.1, shot_ask), (1.1, shot_eyvah), (1.7, shot_book), (1.8, shot_duck), (1.6, shot_window),
         (1.5, shot_point), (1.6, shot_walk), (1.9, shot_board), (1.7, shot_bell), (1.9, shot_tomorrow), (2.3, shot_no)]

if __name__ == "__main__":
    main(SHOTS, TOP)
