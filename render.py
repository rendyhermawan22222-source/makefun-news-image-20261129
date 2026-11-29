#!/usr/bin/env python3
"""Draw the 29 November 2026 front page: 50 dated stories on one 1024x1024
newspaper page.  Everything on the page -- illustrations and the world map --
is drawn in code with Pillow; there are no photos.  Run locally:

    python3 render.py            # writes entry.png next to this file

Deterministic: the same input always produces the same PNG bytes.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 14
CW = W - 2 * MARGIN  # 996

# ---- palette ------------------------------------------------------------
CREAM = (247, 242, 230)
PAPER = (253, 250, 242)
NAVY = (18, 32, 63)
NAVY2 = (28, 48, 92)
RED = (178, 34, 28)
RED_DK = (140, 22, 18)
GOLD = (201, 162, 39)
TEAL = (14, 107, 107)
INK = (26, 26, 26)
GREY = (90, 90, 90)
LINE = (120, 110, 90)
OCEAN = (214, 232, 240)
LAND = (232, 217, 184)
LAND_EDGE = (176, 154, 106)

REGION_COLOURS = {
    "Europe": (31, 78, 156),
    "Middle East": (179, 38, 30),
    "South Asia": (46, 125, 50),
    "East Asia": (194, 24, 91),
    "SE Asia": (230, 81, 0),
    "Africa": (106, 27, 154),
    "North America": (0, 105, 92),
    "South America": (93, 64, 55),
    "Oceania": (69, 90, 100),
    "Central Asia": (255, 193, 7),
    "Caribbean": (0, 188, 212),
}

# ---- fonts --------------------------------------------------------------
def _font(name, size):
    for base in (os.path.join(HERE, "fonts"),
                 "/usr/share/fonts/truetype/dejavu"):
        path = os.path.join(base, name)
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def fonts():
    return {
        "mast": _font("DejaVuSerif-Bold.ttf", 54),
        "mast_sub": _font("DejaVuSerif.ttf", 17),
        "bar": _font("DejaVuSans-Bold.ttf", 11),
        "bar_sm": _font("DejaVuSans-Bold.ttf", 9),
        "utc_t": _font("DejaVuSans-Bold.ttf", 13),
        "utc_e": _font("DejaVuSans.ttf", 9),
        "num_big": _font("DejaVuSerif-Bold.ttf", 26),
        "num_lab": _font("DejaVuSans.ttf", 9),
        "kick": _font("DejaVuSans-Bold.ttf", 9),
        "badge": _font("DejaVuSans-Bold.ttf", 7),
        "head_l": _font("DejaVuSerif-Bold.ttf", 19),
        "head_m": _font("DejaVuSerif-Bold.ttf", 13),
        "dek_l": _font("DejaVuSans.ttf", 10),
        "dek_m": _font("DejaVuSans.ttf", 9),
        "src": _font("DejaVuSans.ttf", 8),
        "big_l": _font("DejaVuSans-Bold.ttf", 26),
        "big_m": _font("DejaVuSans-Bold.ttf", 15),
        "sect": _font("DejaVuSans-Bold.ttf", 11),
        "also": _font("DejaVuSans.ttf", 8),
        "also_n": _font("DejaVuSans-Bold.ttf", 8),
        "dc": _font("DejaVuSans.ttf", 8),
        "dc_h": _font("DejaVuSans-Bold.ttf", 11),
        "foot": _font("DejaVuSans.ttf", 8),
        "pin": _font("DejaVuSans-Bold.ttf", 8),
        "map_lab": _font("DejaVuSans-Bold.ttf", 7),
    }


F = fonts()

# ---- text helpers -------------------------------------------------------
def text_w(d, s, font):
    return d.textlength(s, font=font)


def wrap(d, s, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(d, trial, font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, s, font_name, size, max_w, floor=6):
    """Shrink a font until the string fits; returns (font, size)."""
    while size > floor:
        f = _font(font_name, size)
        if text_w(d, s, f) <= max_w:
            return f, size
        size -= 1
    return _font(font_name, floor), floor


def centre(d, x, y, w, s, font, fill):
    d.text((x + (w - text_w(d, s, font)) / 2, y), s, font=font, fill=fill)


def badge(d, x, y, label, colour):
    """Confidence badge: coloured pill with white text; returns its width."""
    pad = 4
    w = int(text_w(d, label, F["badge"])) + 2 * pad
    h = 12
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=colour)
    d.text((x + pad, y + 1), label, font=F["badge"], fill=(255, 255, 255))
    return w


CONF_COLOUR = {
    "CONFIRMED": (31, 78, 156),
    "OFFICIAL": (14, 107, 107),
    "REPORTED": (230, 81, 0),
    "CLAIM": (140, 22, 18),
}

# ---- the stories --------------------------------------------------------
# Each card: number, place, region, field, confidence, source-in-badge,
# headline, dek, sources line, scene kind, big overlay text, lat, lon.
LEADS = [
    dict(n=1, place="MADRID, SPAIN", region="Europe",
         field="ELECTIONS", conf="CONFIRMED", badge_src="REUTERS",
         head="Spain votes in snap election; PP tipped first",
         dek="About 39m voters cast ballots; polls close 20:00 CET. "
             "Vox is in reach of power for the first time.",
         src="Reuters · AP · El País", scene="ballot", big="39M",
         big_sub="VOTERS · PP TIPPED FIRST", lat=40.4, lon=-3.7),
    dict(n=2, place="MOSCOW, RUSSIA", region="Europe",
         field="WAR", conf="CLAIM", badge_src="MOSCOW",
         head="Russia claims 1,017 drones downed overnight",
         dek="Second straight night over 1,000. Ukraine says 140 drones "
             "hit its cities; 11 hurt in Kharkiv.",
         src="Reuters · Kyiv Independent", scene="drones", big="1,017",
         big_sub="DRONES CLAIMED DOWNED · 2ND NIGHT", lat=55.8, lon=37.6),
    dict(n=3, place="VALENCIA, SPAIN", region="Europe",
         field="MOTORSPORT", conf="CONFIRMED", badge_src="MOTOGP",
         head="Fernández wins finale as Márquez bows out P2",
         dek="The retiring eight-time champion led lap 1, then chased "
             "home. Aprilia takes the constructors' crown.",
         src="MotoGP · Autosport", scene="bike", big="93",
         big_sub="MÁRQUEZ BOWS OUT · P2", lat=39.5, lon=-0.4),
]

MIDS = [
    dict(n=4, place="JERUSALEM", region="Middle East",
         field="POLITICS", conf="CONFIRMED", badge_src="BBC",
         head="Netanyahu offers Eisenkot first turn as PM",
         dek="Rival leaders meet in Jerusalem to break the deadlock.",
         src="BBC · NPR · NBC", scene="flags", big="1ST",
         big_sub="ROTATION OFFER", lat=31.8, lon=35.2),
    dict(n=5, place="RIYADH", region="Middle East",
         field="CONFLICT", conf="CONFIRMED", badge_src="REUTERS",
         head="Pakistan sends troops to Saudi Arabia",
         dek="Deployment follows Houthi attacks; Riyadh vows a response.",
         src="Reuters · SPA", scene="ship", big="TROOPS",
         big_sub="PAKISTAN TO SAUDI ARABIA", lat=24.7, lon=46.7),
    dict(n=6, place="VIENNA, AUSTRIA", region="Europe",
         field="ENERGY", conf="CONFIRMED", badge_src="REUTERS",
         head="OPEC+ holds output; 2027 quotas deferred",
         dek="Targets frozen for Q1 2027 as the Iran war disrupts "
             "Gulf exports.",
         src="Reuters · Bloomberg", scene="barrel", big="$95.44",
         big_sub="BRENT · OUTPUT HELD", lat=48.2, lon=16.4),
    dict(n=7, place="PIURA, PERU", region="South America",
         field="WEATHER", conf="CONFIRMED", badge_src="AL JAZEERA",
         head="El Niño floods swamp Piura after record rain",
         dek="143mm in a day; 400 rescued. Red alert extended "
             "to Monday.",
         src="Al Jazeera · AFP", scene="flood", big="143MM",
         big_sub="RECORD RAIN · 34 DEAD IN ECUADOR", lat=-5.2, lon=-80.6),
    dict(n=8, place="LIVERPOOL", region="Europe",
         field="FOOTBALL", conf="CONFIRMED", badge_src="SKY",
         head="Everton 1-1 Liverpool in Merseyside derby",
         dek="Szoboszlai's stunner cancelled by a Frimpong own goal.",
         src="Sky Sports · Reuters", scene="ball", big="1-1",
         big_sub="DERBY DRAW · 249TH MEETING", lat=53.4, lon=-3.0),
    dict(n=9, place="LUSAIL, QATAR", region="Middle East",
         field="MOTORSPORT", conf="CONFIRMED", badge_src="F1",
         head="Russell takes Qatar GP pole; Mercedes 1-2",
         dek="Antonelli 0.128s behind on the front row; Norris and "
             "Piastri third and fourth for the night race.",
         src="Formula1.com", scene="f1car", big="POLE",
         big_sub="RUSSELL · MERCEDES LOCKOUT", lat=25.5, lon=51.5),
    dict(n=10, place="BOLOGNA, ITALY", region="Europe",
         field="TENNIS", conf="CONFIRMED", badge_src="BBC",
         head="Davis Cup final under way: Italy v Spain",
         dek="Holders Italy chase a fourth straight title; Alcaraz "
             "leads Spain.",
         src="BBC · Sportstar", scene="tennis", big="FINAL",
         big_sub="ITALY v SPAIN · BOLOGNA", lat=44.5, lon=11.3),
    dict(n=11, place="KINSHASA", region="Africa",
         field="HEALTH", conf="REPORTED", badge_src="DRC GOVT",
         head="Ebola toll passes 6,000 dead in DR Congo",
         dek="12,254 cases across eight provinces; fighting in Ituri "
             "hampers the response.",
         src="DRC govt figures", scene="vial", big="6,025",
         big_sub="DEAD · 12,254 CASES", lat=-4.3, lon=15.3),
    dict(n=12, place="WASHINGTON, US", region="North America",
         field="CYBER", conf="REPORTED", badge_src="REUTERS",
         head="Hackers breach US Air Force cloud platform",
         dek="US Cyber Command assesses the Cloud One breach; the "
             "Air Force's primary cloud system.",
         src="Reuters", scene="cloud", big="BREACH",
         big_sub="AIR FORCE CLOUD ONE", lat=38.9, lon=-77.0),
    dict(n=13, place="SANAA, YEMEN", region="Middle East",
         field="CONFLICT", conf="REPORTED", badge_src="HOUTHIS",
         head="Houthis threaten Saudi Red Sea ports",
         dek="Jeddah and all Saudi Red Sea ports named.",
         src="Al Jazeera · Reuters", scene="missile", big="THREAT",
         big_sub="JEDDAH & RED SEA PORTS", lat=15.4, lon=44.2),
]

# One-liners 14-50: number, place, text, source, region, lat, lon.
ALSO = [
    (14, "Odesa", "Drone hits 14-storey block; market burns in Fastiv", "Reuters",
     "Europe", 46.5, 30.7),
    (15, "Kyiv", "Ukraine sanctions 148 people, firms tied to Russia defence", "Reuters",
     "Europe", 50.4, 30.5),
    (16, "Tehran", "Iran downs recon drone over Hormuz; Strait stays shut", "IRNA",
     "Middle East", 35.7, 51.4),
    (17, "Tehran", "Iran warns Iraq not to be Trump's 'tool'; crossings shut", "Reuters",
     "Middle East", 35.7, 51.4),
    (18, "Washington", "WaPo: Iran used Starlink in attacks on US forces", "Wash. Post",
     "North America", 38.9, -77.0),
    (19, "Gaza", "Board of Peace threatens to quit Gaza mandate", "JNS",
     "Middle East", 31.5, 34.5),
    (20, "Ramallah", "Eight governments press Abbas on PA elections by 2027", "JNS",
     "Middle East", 31.9, 35.2),
    (21, "Damascus", "Syria seizes hundreds of millions of Captagon pills", "LWJ",
     "Middle East", 33.5, 36.3),
    (22, "Baghdad", "Iraqi court jails seven French ISIS men for life", "MEF",
     "Middle East", 33.3, 44.4),
    (23, "West Bank", "Settlers attack Spanish journalist filming violence", "EFE",
     "Middle East", 32.0, 35.2),
    (24, "Tehran", "Iran flogs singer Parastoo; clerics in crisis", "Reuters",
     "Middle East", 35.7, 51.4),
    (25, "Riyadh", "Coalition downs Houthi missiles, hits launch site", "SPA",
     "Middle East", 24.7, 46.7),
    (26, "Tbilisi", "Big rally backs Georgia's pro-European course", "Euronews",
     "Europe", 41.7, 44.8),
    (27, "Bern", "Switzerland votes on looser arms-export rules", "Reuters",
     "Europe", 46.9, 7.4),
    (28, "Hamburg", "Tribunal rejects Argentina bid to halt Sea Lion oil, 18-3", "ITLOS",
     "Europe", 53.6, 10.0),
    (29, "England", "US forces repel about six drones at UK air base", "AP",
     "Europe", 52.2, 0.5),
    (30, "Astana", "Kazakhstan challenges OPEC capacity rating", "Reuters",
     "Central Asia", 51.2, 71.4),
    (31, "Cairo", "Driver held over tanker crash that killed 31", "Yahoo",
     "Africa", 30.0, 31.2),
    (32, "Bissau", "Junta delays Guinea-Bissau elections to Nov 2028", "AFP",
     "Africa", 11.9, -15.6),
    (33, "Niamey", "Niger pulls Agadem oilfields from China's CNPC", "AFP",
     "Africa", 13.5, 2.1),
    (34, "Washington", "DEA opens cartel tip hotline; Mexico cries interference", "CBS",
     "North America", 38.9, -77.0),
    (35, "San Juan", "Puerto Rico protests as living standards slide", "AFP",
     "Caribbean", 18.5, -66.1),
    (36, "US", "Beach Boys co-founder Mike Love dies at 85", "AP",
     "North America", 39.0, -98.0),
    (37, "Cape Canaveral", "NASA launches Ohalo III crop rig to the ISS", "NASA",
     "North America", 28.4, -80.6),
    (38, "Alaska", "M3.1 quake recorded near Houston, Alaska", "USGS",
     "North America", 61.6, -149.8),
    (39, "Dhaka", "Bangladesh rescues 317 from Malaysia-bound boat", "Reuters",
     "South Asia", 23.8, 90.4),
    (40, "Dhaka", "Garment factories hit as protests run to third day", "Al Jazeera",
     "South Asia", 23.8, 90.4),
    (41, "Colombo", "Sri Lanka A v Pakistan A Rising Stars final under way", "Sportstar",
     "South Asia", 6.9, 79.9),
    (42, "Christchurch", "IND v NZ: Krishna in as concussion sub for Akash Deep", "Sportstar",
     "Oceania", -43.5, 172.6),
    (43, "Canberra", "Australian wrestler Bronson Reed dies aged 38", "WH News",
     "Oceania", -35.3, 149.1),
    (44, "Wellington", "NZ PM Luxon holds coalition talks with Opportunity's Wong", "Reuters",
     "Oceania", -41.3, 174.8),
    (45, "Beijing", "China answers Taiwan vote with new 'reunification' call", "Reuters",
     "East Asia", 39.9, 116.4),
    (46, "Shanghai", "Chinese firms installed Nvidia Blackwell chips", "Bloomberg",
     "East Asia", 31.2, 121.5),
    (47, "Beijing", "Bayer to invest €500m in Beijing plant", "Bayer",
     "East Asia", 39.9, 116.4),
    (48, "Beijing", "Tetra Pak hit with record damages in China antitrust case", "Reuters",
     "East Asia", 39.9, 116.4),
    (49, "Washington", "Nvidia boss to face Congress over chips and China", "Reuters",
     "North America", 38.9, -77.0),
    (50, "Manila", "Philippines VP Duterte to testify at impeachment trial", "Reuters",
     "SE Asia", 14.6, 121.0),
]

UTC_STRIP = [
    ("OVERNIGHT", "1,017 drones downed"),
    ("08:00", "Spain polls open; 39m vote"),
    ("12:00", "Márquez bows out P2"),
    ("13:00", "OPEC+ meets; output held"),
    ("14:00", "Davis Cup final begins"),
    ("15:47", "NASA crop rig lifts off"),
    ("EVENING", "Derby ends 1-1; Qatar GP"),
]

NUMBERS = [
    ("39M", "Spaniards vote in snap election"),
    ("1,017", "drones Russia claims downed"),
    ("143mm", "record rain in Piura in a day"),
    ("$95.44", "Brent as OPEC+ holds output"),
    ("6,025", "dead in DR Congo Ebola outbreak"),
    ("18–3", "tribunal rejects Argentina oil bid"),
]

DATE_CHECK_OUT = (
    "Kamchatka: M6.7 quake, no tsunami threat (13:15 UTC Sat 28 Nov) · "
    "Kunar: blast beside Afghan school kills 10 (Sat 28 Nov) · Moscow: "
    "Russia claims 1,246 drones downed (Sat 28 Nov) · Taipei: DPP gains "
    "in local vote; KMT keeps Taipei (Sat 28 Nov) · Melbourne: Labor "
    "loses Victoria after 12 years (Sat 28 Nov) · Brussels: EU budget "
    "talks fail (Sat 28 Nov) · El Hierro: 14 dead on migrant boat off "
    "Canaries (Sat 28 Nov) · Myanmar: wedding airstrike kills about 20 "
    "(Sat 28 Nov) · Gaza: strike kills two MSF staff (Sat 28 Nov) · "
    "Vraem: Peru helicopter crash kills 8 (Sat 28 Nov) · New York: "
    "Macy's 100th parade (Sat 28 Nov) · Kampala: Uganda launches "
    "Africa's first mRNA Ebola trial (Fri 27 Nov) · Wichita: Pizza Hut "
    "co-founder Dan Carney dies at 95 (Thu 27 Nov) · Aichi: M5.7 quake "
    "injures 22 in central Japan (Sat 28 Nov UTC) · Bhopal: India beat "
    "China 3-1, Women's Asian Champions Trophy (Sat 28 Nov) · Dandong: "
    "Kim Jong Un crosses new Yalu bridge into China (Sat 28 Nov) · "
    "Bologna: Spain beat Britain 2-0, Davis Cup semi (Sat 28 Nov) · "
    "Washington: Black Friday online sales $13.1bn (Fri 28 Nov)"
)
DATE_CHECK_NEXT = (
    "Madrid — Spain count under way; PP-Vox majority in doubt (Mon 30 Nov) · "
    "The Hague — Duterte ICC trial opens (Mon 30 Nov) · Lusail — Qatar GP "
    "under lights (Sun evening) · London — Arsenal v Man City, late "
    "kick-off (Sun 16:30) · Bologna — Davis Cup final: Italy v Spain "
    "(Sun, in progress) · Vienna — OPEC+ formal statement (Sun evening) · "
    "US — NFL Week 12: ten games across Sunday · Piura — El Niño red "
    "alert runs to Mon 30 Nov"
)

# ---- world map shapes (rough lon/lat outlines, equirectangular) ---------
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16),
     (-92, 14), (-83, 9), (-79, 9), (-85, 12), (-95, 16), (-105, 20),
     (-110, 24), (-117, 33), (-125, 40), (-125, 49), (-135, 58),
     (-155, 60), (-168, 66)],
    # South America
    [(-79, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -40), (-70, -52),
     (-73, -50), (-70, -30), (-70, -18), (-77, -12), (-81, -5), (-79, 9)],
    # Africa
    [(-17, 15), (-10, 30), (-5, 35), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (51, 11), (48, 2), (40, -10), (35, -18),
     (28, -33), (18, -35), (12, -18), (9, 4), (-8, 4), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (35, 65),
     (45, 68), (55, 68), (68, 73), (75, 73), (90, 75), (110, 76),
     (130, 72), (150, 70), (170, 67), (178, 65), (170, 60), (162, 56),
     (158, 52), (150, 60), (142, 55), (140, 45), (135, 35), (130, 33),
     (127, 35), (122, 38), (120, 32), (115, 23), (108, 18), (105, 10),
     (100, 8), (98, 12), (95, 16), (92, 21), (88, 22), (80, 15),
     (77, 8), (73, 20), (68, 23), (62, 25), (57, 26), (52, 28),
     (48, 30), (44, 29), (40, 36), (36, 36), (30, 36), (26, 38),
     (22, 37), (19, 40), (15, 44), (12, 44), (8, 44), (3, 43),
     (-1, 38), (-9, 37), (-10, 36)],
    # Australia
    [(113, -22), (114, -30), (115, -35), (124, -33), (132, -32), (137, -35),
     (140, -38), (146, -39), (150, -37), (153, -32), (153, -27),
     (146, -19), (142, -11), (135, -12), (130, -13), (126, -14),
     (122, -17), (118, -20), (113, -22)],
    # Greenland
    [(-45, 60), (-30, 68), (-20, 70), (-25, 76), (-40, 80), (-55, 76),
     (-58, 70), (-52, 64), (-45, 60)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 37), (141, 39),
     (143, 42), (145, 44), (142, 44), (140, 41), (138, 38), (136, 36),
     (133, 34), (130, 31)],
    # New Zealand
    [(167, -45), (170, -43), (173, -41), (175, -38), (177, -38),
     (174, -41), (171, -43), (167, -45)],
    # Taiwan
    [(120, 22), (121, 23), (121, 25), (120, 25), (120, 22)],
]

# ---- flat illustrations ---------------------------------------------------
def _burst(d, cx, cy, r, fill):
    """Starburst: alternating long/short spikes around a centre."""
    import math
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=fill)


def paint_scene(d, kind, x, y, w, h, story):
    """Draw one flat informative scene inside (x, y, w, h)."""
    if kind == "school":
        d.rectangle([x, y, x + w, y + h], fill=(58, 48, 38))
        d.ellipse([x + w - 52, y + 8, x + w - 22, y + 38], fill=GOLD)
        # schoolhouse
        d.rectangle([x + 14, y + h - 42, x + 86, y + h - 8], fill=(196, 164, 120))
        d.polygon([(x + 8, y + h - 42), (x + 50, y + h - 62),
                   (x + 92, y + h - 42)], fill=(122, 62, 40))
        for wx in (x + 24, x + 46, x + 68):
            d.rectangle([wx, y + h - 34, wx + 12, y + h - 20], fill=(40, 40, 60))
        d.rectangle([x + 44, y + h - 18, x + 56, y + h - 8], fill=(60, 40, 26))
        # blast burst at the depot, right of the school
        _burst(d, x + w - 78, y + h - 30, 26, (255, 170, 40))
        _burst(d, x + w - 78, y + h - 30, 14, (255, 230, 120))
        d.ellipse([x + w - 84, y + h - 36, x + w - 72, y + h - 24],
                  fill=(255, 255, 255))
    elif kind == "drones":
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 54))
        d.ellipse([x + w - 46, y + 6, x + w - 18, y + 34], fill=(240, 236, 210))
        # skyline
        import random
        rnd = random.Random(28)
        bx = x + 6
        while bx < x + w - 10:
            bw = rnd.randint(12, 22)
            bh = rnd.randint(18, 48)
            d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=(32, 44, 84))
            for wy in range(y + h - bh + 5, y + h - 4, 9):
                if rnd.random() < 0.5:
                    d.rectangle([bx + 3, wy, bx + 7, wy + 4], fill=(255, 210, 90))
            bx += bw + 3
        # drones: dots with dotted trails
        for dx, dy in ((0.55, 0.18), (0.70, 0.30), (0.85, 0.14), (0.62, 0.42)):
            px, py = x + w * dx, y + h * dy
            for t in range(0, 18, 4):
                d.ellipse([px - t - 1, py - 1, px - t + 1, py + 1],
                          fill=(255, 220, 120))
            d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 255, 255))
    elif kind == "ballot":
        d.rectangle([x, y, x + w, y + h], fill=(28, 68, 150))
        # jets: white triangles with trails
        for jx, jy, s in ((0.55, 0.22, 1.0), (0.72, 0.38, 0.8), (0.86, 0.16, 0.9)):
            px, py = x + w * jx, y + h * jy
            d.polygon([(px, py - 7 * s), (px + 22 * s, py), (px, py + 7 * s)],
                      fill=(255, 255, 255))
            d.line([px - 26 * s, py, px - 4 * s, py], fill=(255, 255, 255),
                   width=2)
        # ballot box with a green tick, kept clear of the overlay text
        d.rectangle([x + 12, y + h - 36, x + 66, y + h - 6], fill=(255, 255, 255))
        d.rectangle([x + 6, y + h - 46, x + 72, y + h - 34], fill=(220, 226, 240))
        d.line([x + 24, y + h - 22, x + 34, y + h - 12, x + 56, y + h - 30],
               fill=(34, 139, 34), width=5)
    elif kind == "arrow":
        d.rectangle([x, y, x + w, y + h], fill=NAVY2)
        # big red down arrow
        ax, ay = x + w - 62, y + 6
        d.polygon([(ax, ay), (ax + 34, ay), (ax + 34, ay + 20),
                   (ax + 48, ay + 20), (ax + 17, ay + 44),
                   (ax - 14, ay + 20), (ax, ay + 20)], fill=RED)
        # small ballot box
        d.rectangle([x + 10, y + h - 26, x + 44, y + h - 6], fill=(255, 255, 255))
        d.rectangle([x + 6, y + h - 31, x + 48, y + h - 23], fill=(220, 226, 240))
    elif kind == "stars":
        d.rectangle([x, y, x + w, y + h], fill=(16, 40, 110))
        import math
        cx, cy, r = x + w - 34, y + h / 2, 18
        for i in range(12):
            ang = 2 * math.pi * i / 12 - math.pi / 2
            sx, sy = cx + r * math.cos(ang), cy + r * math.sin(ang)
            d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=GOLD)
        d.line([cx - 12, cy - 12, cx + 12, cy + 12], fill=RED, width=4)
        d.line([cx - 12, cy + 12, cx + 12, cy - 12], fill=RED, width=4)
    elif kind == "boat":
        d.rectangle([x, y, x + w, y + h], fill=(70, 130, 180))
        for wy in (y + h - 14, y + h - 8):
            d.line([x + 4, wy, x + w - 4, wy], fill=(255, 255, 255), width=2)
        # small boat with mast
        bx, by = x + w - 78, y + h - 30
        d.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 12),
                   (bx + 8, by + 12)], fill=(122, 62, 40))
        d.line([bx + 26, by, bx + 26, by - 22], fill=(60, 40, 26), width=3)
        d.polygon([(bx + 28, by - 22), (bx + 28, by - 4), (bx + 44, by - 4)],
                  fill=(255, 255, 255))
    elif kind == "wedding":
        d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
        # arch with flowers
        ax, ay = x + w - 62, y + 8
        d.arc([ax, ay, ax + 44, ay + 40], 180, 360, fill=(180, 140, 90),
              width=4)
        d.line([ax, ay + 20, ax, ay + 40], fill=(180, 140, 90), width=4)
        d.line([ax + 44, ay + 20, ax + 44, ay + 40], fill=(180, 140, 90),
               width=4)
        for fx, fy in ((ax + 4, ay + 6), (ax + 22, ay - 2), (ax + 40, ay + 6),
                       (ax, ay + 22), (ax + 44, ay + 22)):
            d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(220, 120, 160))
        # dark burst, bottom left, clear of the overlay text
        _burst(d, x + 16, y + h - 12, 10, (60, 60, 60))
    elif kind == "tent":
        d.rectangle([x, y, x + w, y + h], fill=(120, 160, 110))
        # medical tent
        tx, ty = x + w - 70, y + h - 34
        d.polygon([(tx, ty), (tx + 56, ty), (tx + 44, ty - 22),
                   (tx + 12, ty - 22)], fill=(255, 255, 255))
        d.rectangle([tx + 24, ty - 16, tx + 32, ty - 2], fill=RED)
        d.rectangle([tx + 19, ty - 11, tx + 37, ty - 7], fill=RED)
        d.line([x + 6, y + h - 4, x + w - 6, y + h - 4], fill=(90, 120, 80),
               width=3)
    elif kind == "heli":
        d.rectangle([x, y, x + w, y + h], fill=(150, 190, 210))
        # mountains
        d.polygon([(x, y + h), (x + 30, y + 12), (x + 60, y + h)],
                  fill=(110, 130, 150))
        d.polygon([(x + 40, y + h), (x + 78, y + 6), (x + w, y + h)],
                  fill=(90, 110, 130))
        d.polygon([(x + 66, y + 18), (x + 78, y + 6), (x + 90, y + 18)],
                  fill=(255, 255, 255))
        # helicopter silhouette
        hx, hy = x + w - 66, y + 12
        d.ellipse([hx, hy + 6, hx + 34, hy + 20], fill=(40, 40, 40))
        d.line([hx + 32, hy + 12, hx + 52, hy + 8], fill=(40, 40, 40), width=3)
        d.line([hx + 2, hy + 4, hx + 32, hy + 4], fill=(40, 40, 40), width=2)
        d.line([hx + 16, hy + 20, hx + 12, hy + 28], fill=(40, 40, 40),
               width=2)
        d.line([hx + 24, hy + 20, hx + 28, hy + 28], fill=(40, 40, 40),
               width=2)
    elif kind == "balloon":
        d.rectangle([x, y, x + w, y + h], fill=(150, 195, 225))
        # skyline
        for sx, sh in ((x + 4, 12), (x + 20, 18), (x + 38, 10), (x + 54, 16)):
            d.rectangle([sx, y + h - sh, sx + 14, y + h], fill=(90, 110, 140))
        # striped balloon
        bx, by = x + w - 52, y + 4
        d.ellipse([bx, by, bx + 34, by + 30], fill=(220, 60, 50))
        d.ellipse([bx + 11, by, bx + 23, by + 30], fill=(255, 255, 255))
        d.line([bx + 14, by + 30, bx + 12, by + 38], fill=(60, 60, 60), width=2)
        d.line([bx + 20, by + 30, bx + 22, by + 38], fill=(60, 60, 60), width=2)
        d.rectangle([bx + 10, by + 38, bx + 24, by + 44], fill=(122, 82, 40))
        # confetti
        for cx, cy, c in ((x + 8, y + 8, RED), (x + 22, y + 16, GOLD),
                          (x + 40, y + 6, TEAL), (x + 62, y + 12, RED),
                          (x + 76, y + 6, GOLD)):
            d.rectangle([cx, cy, cx + 4, cy + 2], fill=c)
    elif kind == "bike":
        d.rectangle([x, y, x + w, y + h], fill=(140, 20, 20))
        # chequered start line, top right
        for i in range(6):
            for j in range(2):
                c = (255, 255, 255) if (i + j) % 2 == 0 else (20, 20, 20)
                d.rectangle([x + w - 46 + i * 7, y + 6 + j * 7,
                             x + w - 39 + i * 7, y + 13 + j * 7], fill=c)
        # motorcycle: white-ringed wheels, frame lines, rider
        wy = y + h - 24
        for wx in (x + 16, x + 70):
            d.ellipse([wx, wy, wx + 22, wy + 22], fill=(20, 20, 20),
                      outline=(255, 255, 255), width=3)
        d.line([x + 27, wy + 4, x + 44, wy - 14], fill=(255, 255, 255),
               width=3)
        d.line([x + 44, wy - 14, x + 62, wy - 16], fill=(255, 255, 255),
               width=3)
        d.line([x + 62, wy - 16, x + 81, wy + 4], fill=(255, 255, 255),
               width=3)
        d.line([x + 81, wy + 4, x + 88, wy - 8], fill=(255, 255, 255),
               width=3)
        d.polygon([(x + 40, wy - 16), (x + 58, wy - 18), (x + 60, wy - 8),
                   (x + 44, wy - 6)], fill=(255, 255, 255))
        # rider: helmet + leaning body
        d.ellipse([x + 50, wy - 34, x + 62, wy - 22], fill=(255, 255, 255))
        d.line([x + 56, wy - 22, x + 46, wy - 12], fill=(255, 255, 255),
               width=4)
    elif kind == "flags":
        d.rectangle([x, y, x + w, y + h], fill=(28, 48, 92))
        # two crossed flags on poles, right side, clear of the overlay text
        d.line([x + w - 66, y + 8, x + w - 66, y + h - 8], fill=(255, 255, 255),
               width=3)
        d.line([x + w - 30, y + 8, x + w - 30, y + h - 8], fill=(255, 255, 255),
               width=3)
        d.polygon([(x + w - 64, y + 8), (x + w - 36, y + 16),
                   (x + w - 64, y + 26)], fill=(255, 255, 255))
        d.polygon([(x + w - 32, y + 8), (x + w - 60, y + 16),
                   (x + w - 32, y + 26)], fill=(0, 120, 180))
        # handshake, bottom left, below the overlay text
        d.ellipse([x + 12, y + h - 16, x + 40, y + h - 2],
                  fill=(230, 190, 150))
        d.line([x + 12, y + h - 9, x + 40, y + h - 9],
               fill=(180, 130, 90), width=2)
    elif kind == "ship":
        d.rectangle([x, y, x + w, y + h], fill=(70, 130, 180))
        for wy in (y + h - 14, y + h - 8):
            d.line([x + 4, wy, x + w - 4, wy], fill=(255, 255, 255), width=2)
        # troop ship with containers
        bx, by = x + w - 84, y + h - 34
        d.polygon([(bx, by), (bx + 68, by), (bx + 60, by + 14),
                   (bx + 8, by + 14)], fill=(60, 60, 70))
        for cx in (bx + 10, bx + 26, bx + 42):
            d.rectangle([cx, by - 12, cx + 14, by - 2], fill=(200, 60, 40))
        d.rectangle([bx + 52, by - 22, bx + 66, by - 12], fill=(255, 255, 255))
    elif kind == "barrel":
        d.rectangle([x, y, x + w, y + h], fill=(30, 30, 34))
        # oil barrel with dollar sign
        bx, by = x + w - 62, y + 6
        d.rectangle([bx, by, bx + 36, by + 44], fill=(40, 90, 160))
        d.ellipse([bx - 2, by - 4, bx + 38, by + 6], fill=(70, 130, 200))
        d.line([bx, by + 14, bx + 36, by + 14], fill=(20, 50, 100), width=2)
        d.line([bx, by + 30, bx + 36, by + 30], fill=(20, 50, 100), width=2)
        d.text((bx + 12, by + 16), "$", font=F["big_m"], fill=(255, 255, 255))
    elif kind == "flood":
        d.rectangle([x, y, x + w, y + h], fill=(90, 140, 190))
        # one wave row at the top right, clear of the overlay text
        for wx in range(x + w - 64, x + w - 10, 18):
            d.arc([wx, y + 12, wx + 16, y + 22], 180, 360,
                  fill=(255, 255, 255), width=2)
        # rooftops poking out of the water, below the overlay text
        for rx in (x + 10, x + 52, x + w - 52):
            d.polygon([(rx, y + h - 12), (rx + 18, y + h - 26),
                       (rx + 36, y + h - 12)], fill=(150, 60, 40))
            d.rectangle([rx + 4, y + h - 12, rx + 32, y + h - 4],
                        fill=(220, 200, 170))
    elif kind == "ball":
        d.rectangle([x, y, x + w, y + h], fill=(20, 110, 60))
        # pitch stripes
        for i in range(5):
            d.rectangle([x + i * (w // 5), y, x + (i + 1) * (w // 5), y + h],
                        fill=(24, 120, 66) if i % 2 else (20, 110, 60))
        # halfway line and centre circle, kept below the overlay text
        d.line([x + w // 2, y + 36, x + w // 2, y + h], fill=(255, 255, 255),
               width=2)
        d.ellipse([x + w // 2 - 10, y + h - 14, x + w // 2 + 10, y + h + 6],
                  outline=(255, 255, 255), width=2)
        # football
        bx, by = x + w - 46, y + 8
        d.ellipse([bx, by, bx + 30, by + 30], fill=(255, 255, 255))
        d.polygon([(bx + 15, by + 11), (bx + 20, by + 15), (bx + 18, by + 21),
                   (bx + 12, by + 21), (bx + 10, by + 15)], fill=(20, 20, 20))
    elif kind == "f1car":
        d.rectangle([x, y, x + w, y + h], fill=(16, 24, 54))
        # floodlights
        for lx in (x + 12, x + w - 20):
            d.line([lx, y + 6, lx, y + 16], fill=(200, 200, 200), width=2)
            d.ellipse([lx - 4, y + 2, lx + 4, y + 10], fill=(255, 240, 160))
        # F1 car silhouette, side view
        cx, cy = x + 12, y + h - 30
        d.rectangle([cx, cy + 6, cx + 74, cy + 16], fill=(220, 0, 40))
        d.polygon([(cx + 20, cy + 6), (cx + 34, cy - 4), (cx + 52, cy - 4),
                   (cx + 58, cy + 6)], fill=(220, 0, 40))
        d.line([cx + 70, cy + 2, cx + 78, cy + 2], fill=(255, 255, 255),
               width=3)
        d.line([cx + 2, cy + 4, cx + 10, cy + 4], fill=(255, 255, 255),
               width=3)
        d.ellipse([cx + 8, cy + 12, cx + 24, cy + 28], fill=(20, 20, 20))
        d.ellipse([cx + 52, cy + 12, cx + 68, cy + 28], fill=(20, 20, 20))
        d.ellipse([cx + 12, cy + 16, cx + 20, cy + 24], fill=(120, 120, 120))
        d.ellipse([cx + 56, cy + 16, cx + 64, cy + 24], fill=(120, 120, 120))
    elif kind == "tennis":
        d.rectangle([x, y, x + w, y + h], fill=(30, 90, 160))
        # court lines
        d.rectangle([x + 8, y + 8, x + w - 8, y + h - 8], outline=(255, 255, 255),
                    width=2)
        d.line([x + 8, y + h // 2, x + w - 8, y + h // 2], fill=(255, 255, 255),
               width=2)
        # big tennis ball
        bx, by = x + w - 48, y + 6
        d.ellipse([bx, by, bx + 34, by + 34], fill=(200, 230, 60))
        d.arc([bx + 4, by + 6, bx + 30, by + 28], 300, 60, fill=(255, 255, 255),
              width=3)
        d.arc([bx + 4, by + 6, bx + 30, by + 28], 120, 240, fill=(255, 255, 255),
              width=3)
    elif kind == "vial":
        d.rectangle([x, y, x + w, y + h], fill=(240, 240, 235))
        # vaccine vial with label
        vx, vy = x + w - 52, y + 8
        d.rectangle([vx + 8, vy, vx + 28, vy + 6], fill=(120, 120, 120))
        d.rectangle([vx, vy + 6, vx + 36, vy + 40], fill=(200, 225, 240),
                    outline=(60, 90, 120), width=2)
        d.rectangle([vx + 2, vy + 16, vx + 34, vy + 32], fill=(255, 255, 255))
        d.line([vx + 6, vy + 21, vx + 30, vy + 21], fill=(200, 40, 40), width=2)
        d.line([vx + 6, vy + 27, vx + 30, vy + 27], fill=(90, 90, 90), width=2)
        # small red cross, bottom left, clear of the overlay text
        cx, cy = x + 22, y + h - 12
        d.rectangle([cx - 3, cy - 8, cx + 3, cy + 8], fill=RED)
        d.rectangle([cx - 8, cy - 3, cx + 8, cy + 3], fill=RED)
    elif kind == "cloud":
        d.rectangle([x, y, x + w, y + h], fill=(20, 40, 80))
        # server racks, bottom, below the overlay text
        for rx in (x + 10, x + 34, x + 58):
            d.rectangle([rx, y + h - 18, rx + 18, y + h - 4], fill=(60, 80, 120))
            for ry in range(y + h - 15, y + h - 6, 6):
                d.rectangle([rx + 3, ry, rx + 8, ry + 2], fill=(120, 220, 120))
        # cloud with a crack / warning
        cx, cy = x + w - 40, y + 12
        d.ellipse([cx - 14, cy, cx + 14, cy + 16], fill=(255, 255, 255))
        d.ellipse([cx - 22, cy + 6, cx + 2, cy + 22], fill=(255, 255, 255))
        d.ellipse([cx - 2, cy + 6, cx + 22, cy + 22], fill=(255, 255, 255))
        d.text((cx - 3, cy + 8), "!", font=F["big_m"], fill=RED)
    elif kind == "missile":
        d.rectangle([x, y, x + w, y + h], fill=(60, 30, 30))
        # port cranes, left
        d.line([x + 12, y + h - 8, x + 12, y + 12], fill=(220, 180, 80),
               width=3)
        d.line([x + 12, y + 12, x + 44, y + 12], fill=(220, 180, 80), width=3)
        d.line([x + 44, y + 12, x + 44, y + 22], fill=(220, 180, 80), width=2)
        # missile with flame trail, right
        mx, my = x + w - 56, y + 10
        d.polygon([(mx, my), (mx + 26, my + 8), (mx, my + 16)], fill=(255, 255, 255))
        d.rectangle([mx - 18, my + 4, mx, my + 12], fill=(200, 200, 200))
        d.polygon([(mx - 18, my + 4), (mx - 28, my + 2), (mx - 28, my + 14),
                   (mx - 18, my + 12)], fill=(255, 170, 40))
        d.polygon([(mx - 28, my + 2), (mx - 36, my + 8), (mx - 28, my + 14)],
                  fill=(255, 230, 120))

# ---- layout -----------------------------------------------------------------
def draw_topbar(d):
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((MARGIN, 5), "THE WORLD IN ONE DAY", font=F["bar"], fill=GOLD)
    right = ("50 STORIES · 11 REGIONS · 24 FIELDS · EVERY ONE FROM "
             "SUNDAY 29 NOVEMBER 2026")
    d.text((W - MARGIN - text_w(d, right, F["bar_sm"]), 6), right,
           font=F["bar_sm"], fill=(255, 255, 255))


def draw_masthead(d):
    title = "Sunday 29 November 2026"
    centre(d, 0, 26, W, title, F["mast"], NAVY)
    sub = ("Spain votes in snap election  ◆  Russia claims 1,017 drones "
           "downed  ◆  Márquez bows out second at Valencia")
    centre(d, 0, 88, W, sub, F["mast_sub"], RED)


def draw_utc(d, y0):
    d.rectangle([MARGIN, y0, MARGIN + CW, y0 + 42], fill=NAVY)
    d.text((MARGIN + 8, y0 + 13), "THE DAY\nIN UTC", font=F["bar_sm"],
           fill=GOLD)
    x0 = MARGIN + 92
    cw = (CW - 92) // 7
    for i, (t, ev) in enumerate(UTC_STRIP):
        x = x0 + i * cw
        if i:
            d.line([x, y0 + 5, x, y0 + 37], fill=(90, 110, 150), width=1)
        d.text((x + 6, y0 + 4), t, font=F["utc_t"], fill=GOLD)
        for j, ln in enumerate(wrap(d, ev, F["utc_e"], cw - 12)):
            d.text((x + 6, y0 + 20 + j * 11), ln, font=F["utc_e"],
                   fill=(255, 255, 255))


def draw_numbers(d, y0):
    d.line([MARGIN, y0, MARGIN + CW, y0], fill=NAVY, width=2)
    d.line([MARGIN, y0 + 44, MARGIN + CW, y0 + 44], fill=NAVY, width=2)
    cw = CW // 6
    for i, (big, lab) in enumerate(NUMBERS):
        x = MARGIN + i * cw
        if i:
            d.line([x, y0 + 5, x, y0 + 39], fill=(200, 190, 170), width=1)
        centre(d, x, y0 + 2, cw, big, F["num_big"], NAVY)
        for j, ln in enumerate(wrap(d, lab, F["num_lab"], cw - 10)):
            centre(d, x, y0 + 30 + j * 10, cw, ln, F["num_lab"], GREY)


def num_circle(d, cx, cy, n, colour):
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(255, 255, 255),
              outline=colour, width=2)
    s = str(n)
    d.text((cx - text_w(d, s, F["pin"]) / 2, cy - 6), s, font=F["pin"],
           fill=NAVY)


def draw_lead(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    paint_scene(d, s["scene"], x + 1, y + 1, w - 2, 96, s)
    col = REGION_COLOURS[s["region"]]
    # big overlay on the scene, white with a navy stroke so it reads anywhere
    d.text((x + 10, y + 8), s["big"], font=F["big_l"], fill=(255, 255, 255),
           stroke_width=2, stroke_fill=NAVY)
    d.text((x + 10, y + 40), s["big_sub"], font=F["kick"],
           fill=(255, 255, 255), stroke_width=2, stroke_fill=NAVY)
    ky = y + 102
    num_circle(d, x + 14, ky + 6, s["n"], col)
    px = x + 28
    # kicker line: place text, then the confidence badge at the right edge
    label = "%s · %s" % (s["conf"], s["badge_src"])
    bw = int(text_w(d, label, F["badge"])) + 8
    badge(d, x + w - 8 - bw, ky, label, CONF_COLOUR[s["conf"]])
    place = s["place"]
    pf, _ = fit_font(d, place, "DejaVuSans-Bold.ttf", 9,
                     x + w - 8 - bw - px - 6)
    d.text((px, ky + 1), place, font=pf, fill=col)
    hy = y + 120
    for j, ln in enumerate(wrap(d, s["head"], F["head_l"], w - 16)[:2]):
        d.text((x + 8, hy + j * 21), ln, font=F["head_l"], fill=INK)
    dy = y + 164
    for j, ln in enumerate(wrap(d, s["dek"], F["dek_l"], w - 16)[:2]):
        d.text((x + 8, dy + j * 12), ln, font=F["dek_l"], fill=(60, 60, 60))
    d.text((x + 8, y + h - 13), s["src"], font=F["src"], fill=GREY)


def draw_mid(d, s, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    paint_scene(d, s["scene"], x + 1, y + 1, w - 2, 52, s)
    col = REGION_COLOURS[s["region"]]
    d.text((x + 8, y + 5), s["big"], font=F["big_m"], fill=(255, 255, 255),
           stroke_width=2, stroke_fill=NAVY)
    d.text((x + 8, y + 26), s["big_sub"], font=F["badge"],
           fill=(255, 255, 255), stroke_width=1, stroke_fill=NAVY)
    ky = y + 58
    num_circle(d, x + 12, ky + 6, s["n"], col)
    px = x + 26
    label = "%s · %s" % (s["conf"], s["badge_src"])
    bw = int(text_w(d, label, F["badge"])) + 8
    badge(d, x + w - 6 - bw, ky, label, CONF_COLOUR[s["conf"]])
    pf, _ = fit_font(d, s["place"], "DejaVuSans-Bold.ttf", 9,
                     x + w - 6 - bw - px - 4)
    d.text((px, ky + 1), s["place"], font=pf, fill=col)
    hy = y + 74
    for j, ln in enumerate(wrap(d, s["head"], F["head_m"], w - 14)[:2]):
        d.text((x + 7, hy + j * 16), ln, font=F["head_m"], fill=INK)
    dy = y + 108
    for j, ln in enumerate(wrap(d, s["dek"], F["dek_m"], w - 14)[:2]):
        d.text((x + 7, dy + j * 11), ln, font=F["dek_m"], fill=(60, 60, 60))
    d.text((x + 7, y + h - 12), s["src"], font=F["src"], fill=GREY)


def draw_map(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    d.text((x + 8, y + 4), "WHERE IT HAPPENED — pin = story number",
           font=F["sect"], fill=NAVY)
    mx, my, mw, mh = x + 6, y + 20, w - 12, h - 52
    d.rectangle([mx, my, mx + mw, my + mh], fill=OCEAN)
    # equirectangular projection, uniform scale, centred
    lon0, lon1, lat0, lat1 = -170, 190, 78, -58
    sc = min(mw / (lon1 - lon0), mh / (lat0 - lat1))
    ox = mx + (mw - (lon1 - lon0) * sc) / 2
    oy = my + (mh - (lat0 - lat1) * sc) / 2

    def proj(lon, lat):
        return ox + (lon - lon0) * sc, oy + (lat0 - lat) * sc

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    # small dots for the one-liner stories
    for (n, place, text, src, region, lat, lon) in ALSO:
        px, py = proj(lon, lat)
        r = 2.5
        d.ellipse([px - r, py - r, px + r, py + r],
                  fill=REGION_COLOURS[region])
    # numbered pins for the 11 card stories
    offsets = {1: (-16, -10), 2: (10, -12), 3: (16, 12), 4: (32, 8),
               5: (-2, 4), 6: (-14, -12), 9: (2, -20), 10: (14, 12),
               13: (-16, 10)}
    for s in LEADS + MIDS:
        px, py = proj(s["lon"], s["lat"])
        dx, dy = offsets.get(s["n"], (0, 0))
        if (dx, dy) != (0, 0):
            d.line([px, py, px + dx, py + dy], fill=NAVY, width=1)
        num_circle(d, px + dx, py + dy, s["n"], REGION_COLOURS[s["region"]])
    # region legend with counts, wrapped to fit the box width
    counts = {}
    for s in LEADS + MIDS:
        counts[s["region"]] = counts.get(s["region"], 0) + 1
    for (n, place, text, src, region, lat, lon) in ALSO:
        counts[region] = counts.get(region, 0) + 1
    order = sorted(counts, key=lambda r: -counts[r])
    legend = ["%s %d" % (r, counts[r]) for r in order]
    rows, cur, cur_w = [], "", 0
    for lab in legend:
        add = (18 + int(text_w(d, lab, F["map_lab"]))) if cur else (
            18 + int(text_w(d, lab, F["map_lab"])))
        if cur and cur_w + add > w - 16:
            rows.append(cur)
            cur, cur_w = lab, add
        else:
            cur = (cur + "   " + lab) if cur else lab
            cur_w += add
    if cur:
        rows.append(cur)
    for ri, row in enumerate(rows[:2]):
        lx = x + 8
        ly = y + h - 26 + ri * 11
        for lab in row.split("   "):
            region = lab.rsplit(" ", 1)[0]
            d.ellipse([lx, ly + 1, lx + 7, ly + 8],
                      fill=REGION_COLOURS[region])
            d.text((lx + 10, ly), lab, font=F["map_lab"], fill=INK)
            lx += 10 + int(text_w(d, lab, F["map_lab"])) + 8


def draw_also(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=PAPER, outline=NAVY, width=1)
    d.text((x + 8, y + 4), "ALSO ON SUNDAY 29 NOVEMBER — 37 MORE STORIES",
           font=F["sect"], fill=NAVY)
    col_w = (w - 16 - 10) // 2
    row_h = 9.0
    top = y + 20
    for i, item in enumerate(ALSO):
        n, place, text, src, region, lat, lon = item
        col = i // 19
        row = i % 19
        lx = x + 8 + col * (col_w + 10)
        ly = top + row * row_h
        head = "%d %s: " % (n, place)
        tail = " — %s" % src
        # shrink the font, then trim the text, until the line fits
        size = 8
        font = _font("DejaVuSans.ttf", size)
        bfont = _font("DejaVuSans-Bold.ttf", size)
        while size > 6:
            tw = (text_w(d, head, bfont) + text_w(d, text, font)
                  + text_w(d, tail, font))
            if tw <= col_w:
                break
            size -= 1
            font = _font("DejaVuSans.ttf", size)
            bfont = _font("DejaVuSans-Bold.ttf", size)
        while (text_w(d, head, bfont) + text_w(d, text, font)
               + text_w(d, tail, font) > col_w and len(text) > 8):
            text = text[:-2].rstrip() + "…"
        d.text((lx, ly), head, font=bfont, fill=REGION_COLOURS[region])
        tx = lx + text_w(d, head, bfont)
        d.text((tx, ly), text, font=font, fill=INK)
        d.text((tx + text_w(d, text, font), ly), tail, font=font, fill=GREY)


def draw_datecheck(d, y0, h):
    d.rectangle([MARGIN, y0, MARGIN + CW, y0 + h], fill=PAPER,
                outline=NAVY, width=1)
    d.rectangle([MARGIN, y0, MARGIN + 92, y0 + h], fill=RED)
    d.text((MARGIN + 8, y0 + 12), "DATE", font=F["dc_h"], fill=(255, 255, 255))
    d.text((MARGIN + 8, y0 + 26), "CHECK", font=F["dc_h"],
           fill=(255, 255, 255))
    tx = MARGIN + 100
    tw = MARGIN + CW - 8 - tx
    lines = wrap(d, "Left out — first reported on another day: "
                 + DATE_CHECK_OUT, F["dc"], tw)
    lines += wrap(d, "Not yet: " + DATE_CHECK_NEXT, F["dc"], tw)
    for j, ln in enumerate(lines[:5]):
        d.text((tx, y0 + 4 + j * 10), ln, font=F["dc"], fill=INK)


def draw_footer(d, y0):
    left = ("CONFIRMED 2+ outlets · OFFICIAL on the record · REPORTED one "
            "outlet · CLAIM one side's word")
    d.text((MARGIN, y0), left, font=F["foot"], fill=GREY)
    right = "Times UTC; c. = approximate · pictures and map drawn in code, not photos"
    d.text((W - MARGIN - text_w(d, right, F["foot"]), y0), right,
           font=F["foot"], fill=GREY)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    draw_topbar(d)
    draw_masthead(d)
    draw_utc(d, 112)
    draw_numbers(d, 158)
    # three lead cards
    lw = (CW - 2 * 9) // 3
    for i, s in enumerate(LEADS):
        draw_lead(d, s, MARGIN + i * (lw + 9), 206, lw, 206)
    # section header
    d.text((MARGIN, 418), "THE DAY IN TEN MORE — Sunday's other big "
           "stories, across eleven regions", font=F["sect"], fill=NAVY)
    d.text((W - MARGIN - text_w(d, "10 stories · 11 regions", F["foot"]), 420),
           "10 stories · 11 regions", font=F["foot"], fill=GREY)
    # ten mid cards, 5 x 2
    mw = (CW - 4 * 7) // 5
    for i, s in enumerate(MIDS):
        col, row = i % 5, i // 5
        draw_mid(d, s, MARGIN + col * (mw + 7), 436 + row * 154, mw, 146)
    # bottom band: map + also list
    draw_map(d, MARGIN, 742, 496, 196)
    draw_also(d, MARGIN + 496 + 8, 742, CW - 496 - 8, 196)
    draw_datecheck(d, 942, 54)
    draw_footer(d, 1002)
    img.save(OUT)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    build()
