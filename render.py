#!/usr/bin/env python3
"""Render the Sunday 29 November 2026 news front page (1024x1024).

Draws a dense newspaper front page with Pillow only. All layout, text and
artwork are drawn in code; no photos are used. Output: entry.png next to
this file. Rendering is deterministic: same input, same bytes.
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# ---- palette ----
CREAM = (246, 241, 227)
PAPER = (252, 249, 240)
NAVY = (16, 28, 58)
NAVY2 = (28, 48, 92)
RED = (178, 34, 34)
DARKRED = (128, 20, 20)
GOLD = (212, 175, 55)
INK = (24, 24, 24)
GREY = (90, 90, 90)
LINE = (120, 110, 88)
TAN = (222, 205, 165)
TAN2 = (205, 186, 140)
BLUE = (52, 96, 168)
TEAL = (32, 128, 128)
GREEN = (46, 125, 50)


def font(name, size):
    path = os.path.join(FONT_DIR, name)
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap_text(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width` px."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading=None, max_lines=None):
    """Draw lines top-down; returns the y just below the last drawn line."""
    if leading is None:
        leading = int(fnt.size * 1.18)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label, fg, bg):
    """Small rounded confidence/source badge; returns its right edge."""
    fnt = SANS_B(8)
    pad = 4
    w = int(fnt.getlength(label)) + pad * 2
    h = 13
    draw.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=bg)
    draw.text((x + pad, y + 2), label, font=fnt, fill=fg)
    return x + w


def num_disc(draw, cx, cy, n, r=11, fill=RED, fg=(255, 255, 255)):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    fnt = SANS_B(11)
    tw = fnt.getlength(str(n))
    draw.text((cx - tw / 2, cy - 8), str(n), font=fnt, fill=fg)


# ---------------------------------------------------------------- scenes
# Every scene is a small band of simple Pillow shapes, drawn per card.

def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY2)
    # ballot box (art kept right so the big number can sit at the left)
    bx, by, bw, bh = x + 238, y + h - 34, 40, 30
    d.rectangle([bx, by, bx + bw, by + bh], fill=(255, 255, 255), outline=NAVY)
    d.rectangle([bx + 8, by - 6, bx + bw - 8, by + 2], fill=(255, 255, 255), outline=NAVY)
    d.line([bx + 10, by + bh - 12, bx + 20, by + bh - 4, bx + 36, by + 8],
           fill=(34, 139, 34), width=4)
    # paper slip going in
    d.rectangle([bx + bw + 14, by - 2, bx + bw + 34, by + 16], fill=(255, 255, 255))
    d.line([bx + bw + 18, by + 4, bx + bw + 30, by + 4], fill=NAVY, width=2)
    d.line([bx + bw + 18, by + 9, bx + bw + 30, by + 9], fill=NAVY, width=2)


def scene_drones(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(12, 18, 38))
    # city skyline
    import random
    rnd = random.Random(7)
    bx = x + 6
    while bx < x + w - 8:
        bw = rnd.randint(12, 26)
        bh = rnd.randint(14, 34)
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(38, 52, 88))
        for wy in range(y + h - bh + 4, y + h - 4, 7):
            for wx in range(bx + 3, bx + bw - 3, 6):
                if rnd.random() < 0.45:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=(255, 214, 90))
        bx += bw + 3
    # drones: small crosses with lights (kept right of the big number)
    for dx, dy in [(x + 170, y + 12), (x + 220, y + 20), (x + 260, y + 10),
                   (x + 295, y + 22)]:
        d.line([dx - 8, dy, dx + 8, dy], fill=(255, 255, 255), width=2)
        d.line([dx, dy - 5, dx, dy + 5], fill=(255, 255, 255), width=2)
        d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 80, 80))
    # moon
    d.ellipse([x + w - 34, y + 6, x + w - 12, y + 28], fill=(240, 230, 190))


def scene_motogp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=DARKRED)
    # chequered strip
    s = 10
    for i in range(0, w, s):
        for j in range(0, 20, s):
            if (i // s + j // s) % 2 == 0:
                d.rectangle([x + i, y + j, x + i + s, y + j + s], fill=(255, 255, 255))
            else:
                d.rectangle([x + i, y + j, x + i + s, y + j + s], fill=(20, 20, 20))
    # bike silhouette: two wheels + frame (kept right of the big number)
    wy = y + h - 16
    for wx in (x + 202, x + 268):
        d.ellipse([wx - 11, wy - 11, wx + 11, wy + 11], outline=(255, 255, 255), width=3)
    d.line([x + 202, wy, x + 230, wy - 20, x + 268, wy], fill=(255, 255, 255), width=3)
    d.line([x + 230, wy - 20, x + 242, wy - 24], fill=(255, 255, 255), width=3)
    d.line([x + 222, wy - 8, x + 242, wy - 24], fill=(255, 255, 255), width=2)


def scene_parliament(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(58, 74, 110))
    # columns
    for i in range(5):
        cx = x + 12 + i * 34
        d.rectangle([cx, y + 8, cx + 16, y + h - 4], fill=(235, 230, 215))
    d.rectangle([x + 6, y + 3, x + w - 6, y + 8], fill=(235, 230, 215))
    d.polygon([(x + w / 2 - 24, y + 3), (x + w / 2 + 24, y + 3),
               (x + w / 2, y)], fill=(235, 230, 215))


def scene_ship(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(36, 84, 120))
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(24, 60, 92))
    # hull
    d.polygon([(x + 14, y + h - 6), (x + w - 14, y + h - 6),
               (x + w - 30, y + h - 13), (x + 30, y + h - 13)],
              fill=(150, 40, 40))
    # containers
    for i, col in enumerate([(220, 120, 40), (60, 160, 90), (220, 120, 40)]):
        d.rectangle([x + 34 + i * 40, y + h - 21, x + 34 + i * 40 + 36,
                     y + h - 13], fill=col, outline=(255, 255, 255))
    d.rectangle([x + w - 52, y + 2, x + w - 40, max(y + 8, y + h - 21)],
                fill=(230, 230, 230))


def scene_oil(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(20, 60, 44))
    # barrel
    d.ellipse([x + 24, y + 4, x + 74, y + 14], fill=(90, 90, 90))
    d.rectangle([x + 24, y + 9, x + 74, y + h - 4], fill=(70, 70, 70))
    d.ellipse([x + 24, y + h - 12, x + 74, y + h - 2], fill=(50, 50, 50))
    d.text((x + 92, y + 2), "$", font=SERIF_B(16 if h <= 30 else 26), fill=GOLD)
    d.line([x + 92, y + h - 6, x + w - 12, y + h - 6], fill=GOLD, width=2)


def scene_flood(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(120, 160, 200))
    # house
    d.polygon([(x + 30, y + 8), (x + 90, y + 8), (x + 60, y + 1)], fill=(150, 60, 40))
    d.rectangle([x + 34, y + 8, x + 86, y + h - 8], fill=(240, 225, 200))
    d.rectangle([x + 52, y + 14, x + 68, y + h - 8], fill=(90, 60, 30))
    # waves
    for wy in (y + h - 7,):
        for wx in range(x + 4, x + w - 10, 22):
            d.arc([wx, wy, wx + 22, wy + 8], 180, 360, fill=(255, 255, 255), width=2)
    # rain
    for rx in range(x + 8, x + w - 6, 18):
        d.line([rx, y + 1, rx - 4, y + 7], fill=(220, 235, 245), width=2)


def scene_football(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 44))
    # goal posts
    d.rectangle([x + 14, y + 4, x + 18, y + h - 6], fill=(255, 255, 255))
    d.rectangle([x + 14, y + 4, x + 66, y + 8], fill=(255, 255, 255))
    d.rectangle([x + 62, y + 4, x + 66, y + h - 6], fill=(255, 255, 255))
    # ball
    cx, cy = x + w - 44, y + h // 2 + 2
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(255, 255, 255),
              outline=(30, 30, 30), width=2)
    d.polygon([(cx, cy - 6), (cx + 6, cy - 2), (cx + 4, cy + 5),
               (cx - 4, cy + 5), (cx - 6, cy - 2)], fill=(30, 30, 30))
    # pitch lines
    d.line([x + 90, y + 4, x + 90, y + h - 4], fill=(255, 255, 255), width=1)


def scene_pole(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 40))
    # chequered flag
    s = 6
    for i in range(6):
        for j in range(3):
            col = (255, 255, 255) if (i + j) % 2 == 0 else (15, 15, 15)
            d.rectangle([x + 12 + i * s, y + 3 + j * s,
                         x + 12 + (i + 1) * s, y + 3 + (j + 1) * s], fill=col)
    d.line([x + 12, y + 3, x + 12, y + h - 3], fill=(200, 200, 200), width=2)
    # speed lines + car body
    for ly in (y + 6, y + 10):
        d.line([x + 66, ly, x + w - 16, ly], fill=GOLD, width=2)
    d.rounded_rectangle([x + 92, y + h - 12, x + w - 14, y + h - 4],
                        radius=4, fill=(190, 30, 30))
    d.ellipse([x + 100, y + h - 8, x + 112, y + h - 1], fill=(15, 15, 15))
    d.ellipse([x + w - 32, y + h - 8, x + w - 20, y + h - 1], fill=(15, 15, 15))


def scene_tennis(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 90, 160))
    # court lines
    d.rectangle([x + 10, y + 4, x + w - 10, y + h - 4], outline=(255, 255, 255), width=2)
    d.line([x + 10, y + h // 2, x + w - 10, y + h // 2], fill=(255, 255, 255), width=2)
    # ball
    cx, cy = x + w - 34, y + h // 2
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(190, 220, 60),
              outline=(255, 255, 255), width=2)
    d.arc([cx - 12, cy - 12, cx + 12, cy + 12], 300, 60, fill=(255, 255, 255), width=2)
    d.arc([cx - 12, cy - 12, cx + 12, cy + 12], 120, 240, fill=(255, 255, 255), width=2)


def scene_vial(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 30, 30))
    # vial
    d.rectangle([x + 30, y + 4, x + 62, y + h - 3], fill=(235, 235, 235))
    d.rectangle([x + 26, y + 2, x + 66, y + 7], fill=(200, 200, 200))
    d.rectangle([x + 36, y + 10, x + 56, y + h - 5], fill=(170, 40, 40))
    # red cross
    cx, cy = x + w - 40, y + h // 2
    d.rectangle([cx - 4, cy - 8, cx + 4, cy + 8], fill=(255, 255, 255))
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(255, 255, 255))


def scene_cloud(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(44, 52, 74))
    # cloud
    cx, cy = x + 58, y + h // 2 - 3
    d.ellipse([cx - 22, cy - 6, cx + 2, cy + 8], fill=(235, 235, 240))
    d.ellipse([cx - 6, cy - 11, cx + 20, cy + 7], fill=(235, 235, 240))
    d.ellipse([cx + 10, cy - 4, cx + 32, cy + 8], fill=(235, 235, 240))
    d.rectangle([cx - 20, cy + 1, cx + 30, cy + 8], fill=(235, 235, 240))
    # lightning
    d.polygon([(cx + 4, cy + 8), (cx - 2, cy + 16), (cx + 6, cy + 16),
               (cx + 2, cy + 24), (cx + 14, cy + 12), (cx + 6, cy + 12)],
              fill=GOLD)


def scene_ports(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(96, 44, 20))
    # sea
    d.rectangle([x, y + h - 6, x + w, y + h], fill=(30, 80, 130))
    for wx in range(x + 6, x + w - 8, 20):
        d.arc([wx, y + h - 6, wx + 16, y + h], 180, 360, fill=(255, 255, 255), width=2)
    # warning triangle
    cx = x + w // 2
    d.polygon([(cx, y + 2), (cx + 15, y + 17), (cx - 15, y + 17)],
              outline=(255, 210, 60), width=2)
    d.text((cx - 3, y + 5), "!", font=SANS_B(11), fill=(255, 210, 60))
    # cranes
    d.line([x + 12, y + h - 6, x + 12, y + 4], fill=(220, 220, 220), width=2)
    d.line([x + 12, y + 4, x + 38, y + 4], fill=(220, 220, 220), width=2)


# ---------------------------------------------------------------- content

LEADS = [
    dict(n=1, city="MADRID, SPAIN", badge="CONFIRMED · REUTERS",
         head="Spain votes in snap election; PP tipped first",
         deck="About 39m voters cast ballots; polls close 20:00 CET. "
               "Vox is in reach of power for the first time.",
         src="Reuters · AP · El País", scene=scene_ballot,
         big="39M", tag="VOTERS · PP TIPPED FIRST"),
    dict(n=2, city="MOSCOW, RUSSIA", badge="CLAIM · MOSCOW",
         head="Russia claims 1,017 drones downed overnight",
         deck="Second straight night over 1,000. Ukraine says 140 drones "
               "hit its cities; 101 were downed.",
         src="Reuters · Kyiv Independent", scene=scene_drones,
         big="1,017", tag="DRONES DOWNED · 2ND NIGHT"),
    dict(n=3, city="VALENCIA, SPAIN", badge="CONFIRMED · MOTOGP",
         head="Fernández wins finale as Márquez bows out P2",
         deck="The retiring eight-time champion led lap 1, then chased "
               "home. Aprilia takes the constructors' crown.",
         src="MotoGP · Autosport", scene=scene_motogp,
         big="93", tag="MÁRQUEZ BOWS OUT · P2"),
]

MIDS = [
    dict(n=4, city="JERUSALEM", badge="CONFIRMED · BBC", label="1ST",
         head="Netanyahu offers Eisenkot first turn as PM",
         deck="Two hours of talks end with no deal; gaps called “significant”.",
         src="BBC · NPR · NBC", scene=scene_parliament),
    dict(n=5, city="RIYADH", badge="CONFIRMED · REUTERS", label="TROOPS",
         head="Pakistan sends troops to Saudi Arabia",
         deck="Deployment follows Houthi attacks; Riyadh vows a response.",
         src="Reuters · SPA", scene=scene_ship),
    dict(n=6, city="VIENNA", badge="CONFIRMED · REUTERS", label="$95.44",
         head="OPEC+ holds output; 2027 quotas deferred",
         deck="Targets frozen for Q1 2027 as the Iran war disrupts Gulf exports.",
         src="Reuters · Bloomberg", scene=scene_oil),
    dict(n=7, city="PIURA", badge="CONFIRMED · AL JAZEERA", label="143MM",
         head="El Niño floods swamp Piura after record rain",
         deck="143mm in a day; 400 rescued. Red alert extended to Monday.",
         src="Al Jazeera · AFP", scene=scene_flood),
    dict(n=8, city="LIVERPOOL", badge="CONFIRMED · SKY", label="1–1",
         head="Everton 1–1 Liverpool in Merseyside derby",
         deck="Szoboszlai's runner cancelled by a Frimpong own goal.",
         src="Sky Sports · Reuters", scene=scene_football),
    dict(n=9, city="LUSAIL", badge="CONFIRMED · F1", label="POLE",
         head="Russell takes Qatar GP pole; Mercedes 1–2",
         deck="Antonelli 0.128s behind on the front row; Norris and Piastri next.",
         src="Formula1.com", scene=scene_pole),
    dict(n=10, city="BOLOGNA", badge="CONFIRMED · BBC", label="FINAL",
         head="Davis Cup final under way: Italy v Spain",
         deck="Holders Italy chase a fourth straight title; Alcaraz leads Spain.",
         src="BBC · Sportstar", scene=scene_tennis),
    dict(n=11, city="KINSHASA", badge="REPORTED · DRC GOVT", label="6,025",
         head="Ebola toll passes 6,000 dead in DR Congo",
         deck="12,254 cases across eight provinces; fighting in Ituri hampers response.",
         src="DRC govt figures", scene=scene_vial),
    dict(n=12, city="WASHINGTON", badge="REPORTED · REUTERS", label="BREACH",
         head="Hackers breach US Air Force cloud platform",
         deck="US Cyber Command assesses the Cloud One breach; the Air Force is named.",
         src="Reuters", scene=scene_cloud),
    dict(n=13, city="SANAA", badge="REPORTED · HOUTHIS", label="THREAT",
         head="Houthis threaten Saudi Red Sea ports",
         deck="Jeddah and all Saudi Red Sea ports named.",
         src="Al Jazeera · Reuters", scene=scene_ports),
]

UTC_STRIP = [
    ("OVERNIGHT", "1,017 drones downed"),
    ("08:00", "Spain polls open"),
    ("MIDDAY", "Márquez bows out P2"),
    ("13:00", "OPEC+ meets"),
    ("14:00", "Davis Cup begins"),
    ("15:47", "NASA rig lifts off"),
    ("EVENING", "Derby 1–1; Qatar pole"),
]

NUMBERS = [
    ("39M", "Spaniards vote"),
    ("1,017", "drones claimed downed"),
    ("143mm", "record rain in Piura"),
    ("$95.44", "Brent, output held"),
    ("6,025", "dead in Ebola outbreak"),
    ("18–3", "tribunal rejects oil bid"),
]

# 37 one-liners, numbered 14-50. (place, text, source)
ALSO = [
    ("Madrid", "Exit poll puts PP on 131–136 seats, Vox 44–48 — combined 175–184, on the cusp of 176.", "Reuters"),
    ("Madrid", "Turnout hit 45.7% by 14:00, up from 40.5% at the same point in 2023.", "Interior Min."),
    ("Madrid", "PSOE forecast 119–124 seats, the hard-left Broad Front 10–11.", "RTVE"),
    ("Kyiv", "Ukraine downs 101 of 140 Russian drones overnight; hits at 27 sites.", "Air Force"),
    ("Zaporizhzhia", "Glide bombs kill a woman; her 14-year-old daughter is pulled alive from rubble.", "Zelenskyy"),
    ("Odesa", "Drone sets fire to a 14-storey block; a woman killed, three hurt.", "local officials"),
    ("Kharkiv", "Drone hits an industrial district; 11 hurt, two of them small children.", "officials"),
    ("Fastiv", "Morning strike sets a market ablaze in Kyiv Oblast.", "military admin"),
    ("Moscow", "542 drones headed for the capital region; 105 destroyed on approach.", "Sobyanin"),
    ("Samara", "Drones hit the Tolyatti chemical plant; a fire is reported.", "RFE/RL"),
    ("Kyiv", "Zelenskyy: Russia fired 1,960 drones and 1,600 glide bombs in a week.", "X"),
    ("Odesa", "Russia claims strikes on a logistics hub and a Black Sea cargo ship.", "Def. Min."),
    ("Kyiv", "Press limits on reporting critical-infrastructure damage take effect.", "NSDC"),
    ("Astana", "Kazakhstan joins Iraq in fighting its OPEC+ capacity rating.", "Reuters"),
    ("Markets", "Brent $95.44 for January; February settles $90.84 — a $4.60 contract roll.", "CNBC"),
    ("Gulf", "Hormuz oil flows run at 31% of pre-war levels as the Iran war bites.", "Kpler"),
    ("Lusail", "Russell's pole lap 1:21.695; Antonelli 0.128s back, Norris and Piastri next.", "F1"),
    ("Valencia", "Márquez leads lap 1; Fernández pounces at Turn 14 on lap 2.", "MotoGP"),
    ("Valencia", "Acosta takes P3 in his last KTM ride; Bezzecchi P4.", "MotoGP"),
    ("Valencia", "Alex Márquez withdraws with severe bronchospasm, then returns to hug his brother.", "Autosport"),
    ("Valencia", "Rins, Morbidelli and Miller ride their last MotoGP races.", "Supersport"),
    ("Bologna", "Holders Italy chase a fourth straight Davis Cup; Alcaraz leads Spain.", "BBC"),
    ("Liverpool", "Szoboszlai's runner, a Frimpong own goal; the 249th derby.", "Sky"),
    ("Piura", "2,000 families affected; a dozen people still trapped in flooded homes.", "civil defence"),
    ("Ecuador", "34 dead since late August; 47,000 people affected by the rains.", "risk agency"),
    ("Tumbes", "River overflows and floods part of the Pan-American Highway.", "AP"),
    ("Lima", "Inflation passes 5% in October, the highest in three years.", "central bank"),
    ("Kinshasa", "Ebola cases reach 12,254 across eight provinces.", "DRC govt"),
    ("Cairo", "Driver detained after a tanker crash and inferno killed 31.", "Yahoo"),
    ("Comayagua", "Bus crash kills at least nine; the vehicle falls into a ravine.", "AppiSToS"),
    ("Sydney", "Bondi hero Ahmed al Ahmed takes Australia's top bravery award.", "BBC"),
    ("Beijing", "China: “reunification cannot be stopped” after Taiwan's local vote.", "Reuters"),
    ("Taipei", "Mayor Chiang Wan-an re-elected in a tight race.", "Focus Taiwan"),
    ("Seoul", "Spy agency denies offering China intel on Taiwan.", "Straits Times"),
    ("Seoul", "Korea approves 4.3tn won for AI; 2.2tn for Hyundai's 20,000 GPUs.", "AI Worldwire"),
    ("Dhaka", "Awami League activist killed in clashes with BNP supporters.", "WH News"),
    ("Dhaka", "Garment factories disrupted as protests run a third day.", "Al Jazeera"),
    ("Manila", "Japan's Takaichi hails a week of Quad and ASEAN summits.", "VideoFoxNews"),
]

DATE_CHECK_LEFT = ("LEFT OUT — NOT 29 NOV: Kamchatka M6.7 quake · Afghan school blast · "
    "1,246-drone claim · Taiwan vote · Labor loses Victoria · EU budget failure · "
    "Canaries boat deaths · Myanmar wedding strike · two MSF staff killed in Gaza · "
    "Peru helicopter crash · Macy's 100th parade · Uganda mRNA Ebola trial · "
    "Dan Carney dies · central Japan quake · India's hockey title · Kim's Yalu "
    "crossing · Davis Cup semi · Black Friday sales.")
DATE_CHECK_NEXT = ("NOT YET — MONDAY 30 NOV: Qatar GP race result (qualifying only at build "
    "time) · Davis Cup final (in progress) · Spain's official results (from 20:00 GMT) · "
    "OPEC+ formal statement.")

# lon, lat for the 13 numbered pins
PINS = [
    (-3.7, 40.4), (37.6, 55.8), (-0.38, 39.47), (35.2, 31.8), (46.7, 24.7),
    (16.4, 48.2), (-80.6, -5.2), (-3.0, 53.4), (51.5, 25.4), (11.3, 44.5),
    (15.3, -4.3), (-77.0, 38.9), (44.2, 15.4),
]
# extra dots: lon, lat
DOTS = [
    (139.7, 35.7), (116.4, 39.9), (121.6, 25.0), (127.0, 37.5), (90.4, 23.8),
    (151.2, -33.9), (100.5, 13.8), (31.2, 30.0), (-87.9, 14.8), (71.4, 51.1),
    (55.3, 25.2), (-99.1, 19.4), (28.0, -26.2), (103.8, 1.35), (77.2, 28.6),
]

REGION_LEGEND = [
    ("Europe", 24), ("Middle East", 6), ("North America", 2), ("East Asia", 4),
    ("South Asia", 2), ("Oceania", 1), ("SE Asia", 1), ("South America", 5),
    ("Africa", 3), ("Central Asia", 1), ("Central America", 1),
]


# ---------------------------------------------------------------- drawing

def draw_top_bar(d):
    d.rectangle([0, 0, W, 20], fill=NAVY)
    d.text((10, 4), "THE WORLD IN ONE DAY", font=SANS_B(11), fill=GOLD)
    right = "50 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM SUNDAY 29 NOVEMBER 2026"
    fnt = SANS_B(10)
    d.text((W - 10 - fnt.getlength(right), 5), right, font=fnt, fill=(255, 255, 255))


def draw_masthead(d):
    fnt = SERIF_B(54)
    title = "Sunday 29 November 2026"
    d.text(((W - fnt.getlength(title)) / 2, 20), title, font=fnt, fill=NAVY)
    sub = ("Spain votes in snap election  ◆  Russia claims 1,017 drones downed  ◆  "
           "Márquez bows out second at Valencia")
    fnt2 = SERIF(17)
    d.text(((W - fnt2.getlength(sub)) / 2, 82), sub, font=fnt2, fill=RED)


def draw_utc_strip(d, y0=106, h=34):
    d.rectangle([8, y0, W - 8, y0 + h], fill=NAVY)
    d.text((14, y0 + 3), "THE DAY", font=SANS_B(10), fill=GOLD)
    d.text((14, y0 + 17), "IN UTC", font=SANS_B(10), fill=GOLD)
    x = 78
    cell_w = (W - 16 - 78) / len(UTC_STRIP)
    for i, (t, txt) in enumerate(UTC_STRIP):
        cx = x + i * cell_w
        if i:
            d.line([cx, y0 + 4, cx, y0 + h - 4], fill=(70, 80, 110), width=1)
        d.text((cx + 6, y0 + 3), t, font=SANS_B(11), fill=GOLD)
        d.text((cx + 6, y0 + 18), txt, font=SANS(10), fill=(255, 255, 255))


def draw_numbers(d, y0=142, h=38):
    cell_w = (W - 16) / len(NUMBERS)
    for i, (num, cap) in enumerate(NUMBERS):
        x = 8 + i * cell_w
        if i:
            d.line([x, y0 + 4, x, y0 + h - 4], fill=LINE, width=1)
        fnt = SERIF_B(24)
        d.text((x + (cell_w - fnt.getlength(num)) / 2, y0 + 2), num,
               font=fnt, fill=NAVY)
        fnt2 = SANS(9)
        d.text((x + (cell_w - fnt2.getlength(cap)) / 2, y0 + 28), cap,
               font=fnt2, fill=GREY)


def draw_lead(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=2)
    # scene band with the big number and tag drawn inside it
    card["scene"](d, x + 2, y + 2, w - 4, 54)
    big_fnt = SERIF_B(28)
    d.text((x + 10, y + 12), card["big"], font=big_fnt, fill=(255, 255, 255))
    tag_fnt = SANS_B(9)
    tag_x = x + 10 + big_fnt.getlength(card["big"]) + 8
    d.text((tag_x, y + 24), card["tag"], font=tag_fnt, fill=(255, 255, 255))
    # meta row
    my = y + 60
    num_disc(d, x + 14, my + 7, card["n"], r=10)
    d.text((x + 28, my), card["city"], font=SANS_B(10), fill=NAVY)
    badge(d, x + w - 8 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255), NAVY)
    # headline + deck
    lines = wrap_text(card["head"], SERIF_B(19), w - 20)
    y2 = text_block(d, x + 10, my + 20, lines, SERIF_B(19), INK, leading=20,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(11), w - 20)
    y2 = text_block(d, x + 10, y2 + 2, deck, SANS(11), (50, 50, 50),
                    leading=12, max_lines=2)
    d.text((x + 10, y + h - 13), card["src"], font=SANS(9), fill=GREY)


def draw_mid(d, card, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    # scene band with a dark label chip so the label stays legible
    card["scene"](d, x + 1, y + 1, w - 2, 22)
    lab_fnt = SANS_B(10)
    lab_w = int(lab_fnt.getlength(card["label"])) + 10
    d.rounded_rectangle([x + 4, y + 4, x + 4 + lab_w, y + 19], radius=4,
                        fill=(12, 16, 34))
    d.text((x + 9, y + 6), card["label"], font=lab_fnt, fill=(255, 255, 255))
    # meta row
    my = y + 25
    num_disc(d, x + 11, my + 6, card["n"], r=9)
    d.text((x + 24, my), card["city"], font=SANS_B(8), fill=NAVY)
    badge(d, x + w - 6 - SANS_B(8).getlength(card["badge"]) - 8, my - 1,
          card["badge"], (255, 255, 255),
          RED if card["badge"].startswith("REPORTED") else NAVY)
    # headline (2 lines) + deck (2 lines); the badge already names the source
    lines = wrap_text(card["head"], SANS_B(11), w - 12)
    y2 = text_block(d, x + 6, my + 13, lines, SANS_B(11), INK, leading=10,
                    max_lines=2)
    deck = wrap_text(card["deck"], SANS(9), w - 12)
    text_block(d, x + 6, y2 + 1, deck, SANS(9), (60, 60, 60), leading=9,
               max_lines=2)


def draw_map_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "WHERE IT HAPPENED — pin = story number",
           font=SANS_B(11), fill=NAVY)
    mx, my, mw, mh = x + 8, y + 24, w - 16, h - 88
    d.rectangle([mx, my, mx + mw, my + mh], fill=(232, 226, 205),
                outline=LINE, width=1)

    def to_xy(lon, lat):
        px = mx + (lon + 180) / 360.0 * mw
        py = my + (75 - lat) / 130.0 * mh
        return px, py

    # rough continent blobs (equirectangular sketch)
    def blob(points, fill):
        d.polygon([(mx + px / 480.0 * mw, my + py / 300.0 * mh)
                   for px, py in points], fill=fill, outline=(150, 135, 100))

    blob([(20, 60), (60, 30), (110, 25), (150, 45), (140, 80), (120, 110),
          (90, 130), (60, 120), (30, 100)], TAN)                       # N America
    blob([(88, 148), (128, 142), (152, 168), (148, 205), (132, 248),
          (114, 258), (100, 222), (86, 182)], TAN)                    # S America
    blob([(225, 70), (255, 55), (280, 70), (275, 95), (250, 105),
          (230, 95)], TAN)                                              # Europe
    blob([(235, 120), (275, 115), (295, 140), (285, 185), (260, 210),
          (240, 180), (228, 145)], TAN2)                                # Africa
    blob([(285, 60), (340, 30), (420, 35), (460, 70), (440, 110),
          (400, 130), (360, 120), (330, 140), (310, 110), (290, 85)], TAN)  # Asia
    blob([(400, 215), (440, 210), (450, 235), (420, 250), (395, 235)], TAN2)  # Oceania

    # graticule
    for gx in range(1, 6):
        gx0 = mx + gx * mw / 6
        d.line([gx0, my, gx0, my + mh], fill=(210, 200, 170), width=1)
    for gy in range(1, 4):
        gy0 = my + gy * mh / 4
        d.line([mx, gy0, mx + mw, gy0], fill=(210, 200, 170), width=1)

    # dots first, then numbered pins (with small nudges so close pins separate)
    for lon, lat in DOTS:
        px, py = to_xy(lon, lat)
        d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=TEAL)
    PIN_NUDGE = {1: (-13, -9), 2: (8, -8), 3: (13, 7), 4: (-12, -7),
                 5: (-9, 8), 6: (9, -9), 8: (-9, -11), 9: (12, -9),
                 10: (11, 9), 13: (3, 11)}
    for i, (lon, lat) in enumerate(PINS, start=1):
        px, py = to_xy(lon, lat)
        dx, dy = PIN_NUDGE.get(i, (0, 0))
        num_disc(d, px + dx, py + dy, i, r=9)

    # region legend, two lines
    ly = y + h - 58
    d.text((x + 8, ly), "REGIONS — stories per region:", font=SANS_B(9), fill=NAVY)
    parts = [f"{name} {n}" for name, n in REGION_LEGEND]
    line1 = "  ·  ".join(parts[:6])
    line2 = "  ·  ".join(parts[6:])
    d.text((x + 8, ly + 13), line1, font=SANS(9), fill=INK)
    d.text((x + 8, ly + 26), line2, font=SANS(9), fill=INK)
    d.text((x + 8, ly + 42), "● numbered pin = one of the 13 card stories   ● dot = one of the 37 more",
           font=SANS(8), fill=GREY)


def draw_also_panel(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], outline=NAVY, width=1)
    d.text((x + 8, y + 5), "ALSO ON SUNDAY — 37 MORE STORIES",
           font=SANS_B(11), fill=NAVY)
    d.text((x + w - 8 - SANS(9).getlength("nos. 14–50"), y + 6),
           "nos. 14–50", font=SANS(9), fill=GREY)
    col_w = (w - 24) // 2
    fnt = SANS(8)
    fnt_b = SANS_B(8)
    top = y + 24
    for col in range(2):
        items = ALSO[col * 19:(col + 1) * 19]
        cy = top
        for k, (place, text, src) in enumerate(items):
            n = 14 + col * 19 + k
            d.text((x + 8 + col * (col_w + 8), cy), f"{n}.",
                   font=fnt_b, fill=RED)
            tx = x + 30 + col * (col_w + 8)
            full = f"{place}: {text} — {src}"
            lines = wrap_text(full, fnt, col_w - 24)
            cy = text_block(d, tx, cy, lines, fnt, INK, leading=9,
                            max_lines=2)
    d.text((x + 8, y + h - 14),
           "Every story first reported on Sunday 29 November 2026 (UTC).",
           font=SANS(8), fill=GREY)


def draw_date_check(d, y0, h):
    d.rectangle([8, y0, W - 8, y0 + h], outline=RED, width=2)
    d.rectangle([8, y0, 96, y0 + h], fill=RED)
    d.text((14, y0 + 4), "DATE", font=SANS_B(11), fill=(255, 255, 255))
    d.text((14, y0 + 16), "CHECK", font=SANS_B(11), fill=(255, 255, 255))
    fnt = SANS(8)
    l1 = wrap_text(DATE_CHECK_LEFT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 3, l1, fnt, INK, leading=10, max_lines=2)
    l2 = wrap_text(DATE_CHECK_NEXT, fnt, W - 8 - 104 - 8)
    text_block(d, 104, y0 + 25, l2, fnt, INK, leading=10, max_lines=2)


def draw_footer(d, y0):
    d.text((8, y0), "CONFIRMED 2+ outlets  ·  OFFICIAL on the record  ·  "
                    "REPORTED one outlet  ·  CLAIM one side's word",
           font=SANS_B(9), fill=NAVY)
    right = "Times UTC · c. = approximate · pictures and map drawn in code, not photos"
    fnt = SANS(9)
    d.text((W - 8 - fnt.getlength(right), y0), right, font=fnt, fill=GREY)


def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    draw_top_bar(d)
    draw_masthead(d)
    draw_utc_strip(d)
    draw_numbers(d)

    # three lead cards
    lead_w, lead_h = 328, 158
    for i, card in enumerate(LEADS):
        draw_lead(d, card, 8 + i * (lead_w + 8), 182, lead_w, lead_h)

    # ten more
    d.text((8, 344), "THE DAY IN TEN MORE — Sunday's other big stories, across eleven regions",
           font=SANS_B(12), fill=NAVY)
    d.text((W - 8 - SANS(9).getlength("10 stories · 11 regions"), 346),
           "10 stories · 11 regions", font=SANS(9), fill=GREY)
    mid_w, mid_h = 198, 80
    for i, card in enumerate(MIDS):
        row, col = divmod(i, 5)
        draw_mid(d, card, 8 + col * (mid_w + 7), 360 + row * (mid_h + 4),
                 mid_w, mid_h)

    # bottom split: map + also
    draw_map_panel(d, 8, 530, 500, 418)
    draw_also_panel(d, 516, 530, 500, 418)

    draw_date_check(d, 954, 48)
    draw_footer(d, 1006)

    img.save(OUT_PATH, format="PNG")
    print("wrote", OUT_PATH)


if __name__ == "__main__":
    main()
