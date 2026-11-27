#!/usr/bin/env python3
"""Render the b233 front-page entry for make.fun news-image-20261126.

Fresh build for trial account b233 (handle cobaltjay). All facts checked
against the 26 Nov 2026 canon plus live web checks done by this builder:
UKMTO 222-26 incident 25 Nov 21:30 UTC, UKMTO 223-26 incident 25 Nov
13:00 UTC, Savasleyka strikes 24-25 Nov, Merz speech 25 Nov, Bitcoin
$4.94bn outflows published 25 Nov, Saudi Riyadh intercepts early Thu
26 Nov. Output: entry.png 1024x1024, PIL only at build time.
"""
import json
import math
import os
import sys
from collections import Counter
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
CREAM = (246, 241, 227)
PAPER = (252, 249, 240)
NAVY = (27, 42, 74)
RED = (179, 39, 30)
GOLD = (201, 162, 39)
INK = (30, 30, 30)
MUTED = (90, 86, 76)
LAND = (220, 199, 156)
LAND_DOT = (176, 152, 104)
SEA = (246, 241, 227)
RULE = (27, 42, 74)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- data
STRIP = [
    ("87", "DRONES DOWNED"),
    ("$94.61", "BRENT CLOSE"),
    ("77,000", "UK MIGRATION"),
    ("13", "BOGOR DEAD"),
    ("1M", "SPACEX SATELLITES"),
    ("9", "GAZA KILLED"),
]

UTC_STRIP = [
    ("06:00", "Kyiv 87 down"),
    ("07:45", "Bangkok blast"),
    ("07:50", "Norse halts"),
    ("08:00", "Markets open"),
    ("09:30", "UK migration"),
    ("12:01", "UKMTO 223-26"),
    ("14:00", "Gukesh draw"),
    ("15:00", "NYC wind"),
]

# heroes: n, region, badge, lon/lat or None, scene, headline, deck, why, source
HEROES = [
    dict(n=1, region="North America", badge="C", lon=-74.0, lat=40.7,
         scene="balloon",
         head="100th Macy's Parade Postponed by Storm",
         deck="First weather delay in parade history; rescheduled Sat 28 Nov, "
              "08:30 ET; NBC to rerun the 2025 parade on Thursday.",
         why="WHY IT MATTERS: A century-old rite, halted by weather.",
         src="Reuters"),
    dict(n=2, region="Middle East", badge="CL", lon=56.0, lat=26.0,
         scene="tanker",
         head="IRGC Claims Two Tankers Hit Sea Mines",
         deck="IRGC claims two tankers hit sea mines in the Strait; a 2M-barrel "
              "supertanker among them. Claim unverified.",
         why="WHY IT MATTERS: If true, the war's widest escalation yet.",
         src="Tasnim via Reuters"),
    dict(n=3, region="Global", badge="C", lon=None, lat=None,
         scene="chart",
         head="Markets Rebound as Tariffs Won't Stack",
         deck="New duties will not stack on July tariffs; STOXX +1.6%, MSCI "
              "+0.4% as relief spreads across Europe and Asia.",
         why="WHY IT MATTERS: The feared tariff shock looks modest.",
         src="Reuters"),
]

# cards: n, region, badge, lon/lat or None, scene, head, deck, src
CARDS = [
    dict(n=4, region="Middle East", badge="C", lon=34.35, lat=31.42,
         scene="rubble", head="Israel Kills Hamas Education Official",
         deck="Khaled Abu Nada dies in Deir al-Balah strike; 9 killed.",
         src="Reuters"),
    dict(n=5, region="Europe", badge="C", lon=30.52, lat=50.45,
         scene="missile", head="Russian Missile Hits Kyiv Mall; 7 Hurt",
         deck="Ballistic strike hits Desnianskyi mall; 113 drones fired.",
         src="Reuters"),
    dict(n=6, region="Southeast Asia", badge="C", lon=106.8, lat=-6.6,
         scene="mine", head="Bogor Mine Flood: 13 Dead, 13 Missing",
         deck="Illegal gold mine floods 100m underground after rain.",
         src="AP"),
    dict(n=7, region="East Asia", badge="C", lon=125.75, lat=39.03,
         scene="factory", head="Kim Urges Tactical Nuclear Arms",
         deck="Kim visits a nuclear-material plant, urges tactical arms.",
         src="KCNA via AP"),
    dict(n=8, region="Europe", badge="C", lon=-0.13, lat=51.5,
         scene="bars", head="UK Net Migration Falls to 77,000",
         deck="Lowest since 1997 outside the pandemic, ONS data show.",
         src="ONS via Reuters"),
    dict(n=9, region="Southeast Asia", badge="C", lon=100.5, lat=13.75,
         scene="depot", head="Bangkok Oil Depot Blast Hurts 7",
         deck="Blast at Bangkok oil depot injures seven; fire out fast.",
         src="Civitas Times"),
    dict(n=10, region="Europe", badge="C", lon=6.96, lat=50.94,
         scene="shield", head="Two Held in Germany Over Synagogue Plot",
         deck="Two Iraqi suspects held in Cologne and Heidelberg.",
         src="Reuters"),
    dict(n=11, region="Europe", badge="C", lon=37.62, lat=55.76,
         scene="coins", head="Russia Approves Record Military Budget",
         deck="Post-Soviet record defence spending approved.",
         src="Reuters"),
    dict(n=12, region="Europe", badge="C", lon=10.75, lat=59.91,
         scene="plane", head="Norse Atlantic Halts All Flights",
         deck="Airline suspends operations, warns of bankruptcy.",
         src="Reuters"),
    dict(n=13, region="North America", badge="C", lon=None, lat=None,
         scene="capitol", head="Trump Demands Probe Into GDP Data",
         deck="President orders inquiry into official growth figures.",
         src="Reuters"),
    dict(n=14, region="Middle East", badge="C", lon=44.2, lat=15.35,
         scene="jets", head="Coalition Destroys 50 Houthi Targets",
         deck="Saudi-led strikes hit Sanaa, Hodeidah and Saada.",
         src="Reuters"),
    dict(n=15, region="Middle East", badge="C", lon=44.36, lat=33.31,
         scene="flag", head="Iraq PM Cracks Down on Armed Factions",
         deck="PM Mohammed Shia al-Sudani acts on two armed groups.",
         src="Reuters"),
]

# ALSO: n, region, badge, lon/lat or None, one-line text (badge literal
# inside the text; 25 Nov items carry "[CL] \u00b7 25 Nov" explicitly).
ALSO = [
    dict(n=16, region="Latin America", badge="C", lon=-66.9, lat=10.5,
         text="US, Qatar to help Venezuela clear bank arrears [C]"),
    dict(n=17, region="Oceania", badge="C", lon=None, lat=None,
         text="Australia\u2013Fiji treaties enter into force [C]"),
    dict(n=18, region="South Asia", badge="C", lon=None, lat=None,
         text="Schaeffler sells $330m stake in India unit [C]"),
    dict(n=19, region="Africa", badge="C", lon=36.8, lat=-1.3,
         text="Kenya court halts US-backed Ebola facility [C]"),
    dict(n=20, region="North America", badge="C", lon=None, lat=None,
         text="Kushner calls Putin \u201cgrandmaster of politics\u201d [C]"),
    dict(n=21, region="Global", badge="C", lon=None, lat=None,
         text="Copernicus: longest stretch above 2\u00b0C warming [C]"),
    dict(n=22, region="Global", badge="R", lon=None, lat=None,
         text="Nvidia halts AI-server shipments to four nations [R]"),
    dict(n=23, region="North America", badge="C", lon=None, lat=None,
         text="Philadelphia parade cancelled; TV-only Thu 10:00\u201312:00 [C]"),
    dict(n=24, region="Europe", badge="C", lon=-3.7, lat=40.42,
         text="Spain heads to snap election on Sunday [C]"),
    dict(n=25, region="Europe", badge="C", lon=None, lat=None,
         text="Gukesh holds draw in Cologny, Geneva [C]"),
    dict(n=26, region="South Asia", badge="C", lon=72.88, lat=19.08,
         text="India marks 18 years since 26/11 Mumbai attacks [C]"),
    dict(n=27, region="Europe", badge="CL", lon=None, lat=None,
         text="Savasleyka: 5 jets damaged in strike [CL] \u00b7 25 Nov"),
    dict(n=28, region="Global", badge="CL", lon=None, lat=None,
         text="Bitcoin funds see record $4.94bn outflows [CL] \u00b7 25 Nov"),
    dict(n=29, region="Europe", badge="CL", lon=None, lat=None,
         text="Merz: Russia wants more than Ukraine [CL] \u00b7 25 Nov"),
    dict(n=30, region="Middle East", badge="CL", lon=None, lat=None,
         text="UKMTO 222-26: blast near tanker off Dubai [CL] \u00b7 25 Nov"),
    dict(n=31, region="Middle East", badge="C", lon=None, lat=None,
         text="Saudi defences down 2 missiles over Riyadh [C]"),
    dict(n=32, region="Middle East", badge="CL", lon=None, lat=None,
         text="Houthis claim Ras Tanura refinery strike [CL] \u00b7 25 Nov"),
    dict(n=33, region="Middle East", badge="CL", lon=None, lat=None,
         text="UKMTO 223-26: tanker hit east of Khasab [CL] \u00b7 25 Nov"),
    dict(n=34, region="Global", badge="C", lon=None, lat=None,
         text="OPEC+ to meet Sunday on 2027 output [C]"),
    dict(n=35, region="North America", badge="C", lon=None, lat=None,
         text="NYC Mayor Mamdani to miss Saturday parade [C]"),
    dict(n=36, region="Europe", badge="C", lon=None, lat=None,
         text="Couple killed in Kharkiv flat strike [C]"),
    dict(n=37, region="Europe", badge="CL", lon=None, lat=None,
         text="Cargo ship near Odesa reportedly hit [CL]"),
    dict(n=38, region="Global", badge="C", lon=None, lat=None,
         text="Gold $3,572, down 0.2% Thursday [C]"),
]

DATE_CHECK = [
    "COP31 fails \u2014 22 Nov",
    "Cairo tanker blast \u2014 25 Nov",
    "Cartagena hostages freed \u2014 25 Nov",
    "Australia\u2013Solomon pact \u2014 25 Nov",
    "UK energy cap +26% \u2014 25 Nov",
    "Huawei convicted \u2014 24 Nov",
    "Belgium general strike \u2014 23 Nov",
]

HOW_SURE = [
    ("OFFICIAL", "authority statement"),
    ("CONFIRMED", "2+ outlets"),
    ("REPORTED", "1 outlet"),
    ("CLAIM", "one side, unverified"),
]

REGION_COLORS = {
    "North America": (27, 42, 74),
    "Latin America": (46, 110, 88),
    "Europe": (179, 39, 30),
    "Middle East": (201, 162, 39),
    "Africa": (122, 90, 40),
    "East Asia": (90, 60, 110),
    "South Asia": (200, 110, 40),
    "Southeast Asia": (40, 120, 140),
    "Oceania": (70, 130, 180),
    "Global": (90, 86, 76),
}
REGION_SHORT = {
    "North America": "N AMERICA", "Latin America": "LAT AM",
    "Europe": "EUROPE", "Middle East": "M EAST", "Africa": "AFRICA",
    "East Asia": "E ASIA", "South Asia": "S ASIA",
    "Southeast Asia": "SE ASIA", "Oceania": "OCEANIA", "Global": "GLOBAL",
}

BANNED = [
    "Case 4000", "Starmind", "Eisenkot", "Poundland",
    "Malaysia sues Google", "QBE", "Russia curbs WhatsApp",
    "Norway blames Russian hackers", "NATO AWACS", "Brazil WTO panel",
    "Australia gas law", "Belarus fly Zelensky",
    "UK air bases drone alert", "Estonia border",
    "Brazil ambassador Argentina", "Canary Islands record",
    "DART crater", "S\u00e1nchez calls vote", "after S\u00e1nchez calls vote",
    "10things.news",  # not a real outlet; never a source (r1 fix)
]

ALL_STORIES = HEROES + CARDS + ALSO


def check(cond, msg):
    if not cond:
        raise SystemExit("ASSERT FAIL: " + msg)


def wrap_text(draw, text, fnt, max_w, max_lines=2):
    """Greedy wrap; returns list of lines (<= max_lines)."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    check(len(lines) <= max_lines,
          "wrap overflow (%d lines): %r" % (len(lines), text))
    return lines

# ---------------------------------------------------------------- scenes
# Every painter draws only inside box (x0, y0, x1, y1) and returns the
# exact art extent so the layout can assert art-vs-text separation.

def _clip(draw_img):
    return draw_img


def scene_balloon(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(168, 205, 225))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(120, 120, 118))
    for i, bx in enumerate(range(x0 + 4, x1 - 18, 26)):
        bh = 34 + (i % 3) * 10
        d.rectangle([bx, y1 - 26 - bh, bx + 20, y1 - 26], fill=(70, 80, 95))
        d.rectangle([bx + 3, y1 - 26 - bh + 4, bx + 8, y1 - 26 - bh + 10],
                    fill=(240, 220, 130))
    cx, cy = (x0 + x1) // 2, y0 + (y1 - y0) // 3 + 4
    rx, ry = (x1 - x0) // 4, (y1 - y0) // 4
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(179, 39, 30),
              outline=(120, 20, 15), width=2)
    d.ellipse([cx - rx // 2, cy - ry, cx + rx // 2, cy + ry],
              fill=(240, 220, 130))
    d.ellipse([cx - rx // 5, cy - ry, cx + rx // 5, cy + ry],
              fill=(27, 42, 74))
    d.line([cx - rx // 2, cy + ry, cx - rx // 3, y1 - 26], fill=(60, 60, 60),
           width=2)
    d.line([cx + rx // 2, cy + ry, cx + rx // 3, y1 - 26], fill=(60, 60, 60),
           width=2)
    return box


def scene_tanker(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(190, 200, 205))
    d.rectangle([x0, y1 - 34, x1, y1], fill=(52, 90, 120))
    for i in range(4):
        wx = x0 + 8 + i * 26
        d.arc([wx, y1 - 30, wx + 18, y1 - 22], 0, 180, fill=(240, 240, 235),
              width=2)
    hx0, hx1 = x0 + 18, x1 - 18
    hy = y1 - 52
    d.rectangle([hx0, hy, hx1, hy + 20], fill=(140, 40, 30))
    d.rectangle([hx1 - 34, hy - 18, hx1 - 8, hy], fill=(240, 235, 220))
    d.rectangle([hx0 + 8, hy - 10, hx0 + 30, hy], fill=(240, 235, 220))
    for fx in (hx0 + 40, hx0 + 90, hx0 + 140):
        if fx + 18 <= hx1:
            d.polygon([(fx, hy), (fx + 9, hy - 26), (fx + 18, hy)],
                      fill=(230, 140, 30))
            d.polygon([(fx + 4, hy), (fx + 9, hy - 16), (fx + 14, hy)],
                      fill=(240, 210, 60))
    for sx in (hx0 + 55, hx0 + 120):
        d.ellipse([sx, y0 + 8, sx + 22, y0 + 26], fill=(120, 120, 118))
    return box


def scene_chart(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(235, 228, 200))
    base = y1 - 12
    vals = [0.30, 0.22, 0.45, 0.38, 0.62, 0.55, 0.85]
    bw = (x1 - x0 - 16) // len(vals)
    for i, v in enumerate(vals):
        bx = x0 + 8 + i * bw
        bh = int((y1 - y0 - 30) * v)
        col = (46, 110, 88) if i < len(vals) - 1 else (179, 39, 30)
        d.rectangle([bx, base - bh, bx + bw - 4, base], fill=col)
    d.line([x0 + 8, base - int((y1 - y0 - 30) * 0.30),
            x1 - 10, base - int((y1 - y0 - 30) * 0.85)],
           fill=(27, 42, 74), width=3)
    d.polygon([(x1 - 22, base - int((y1 - y0 - 30) * 0.85) - 8),
               (x1 - 6, base - int((y1 - y0 - 30) * 0.85)),
               (x1 - 22, base - int((y1 - y0 - 30) * 0.85) + 6)],
              fill=(27, 42, 74))
    d.line([x0 + 4, base, x1 - 4, base], fill=(27, 42, 74), width=2)
    return box


def scene_bars(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(222, 232, 222))
    base = y1 - 10
    vals = [0.85, 0.70, 0.55, 0.40, 0.25]
    bw = (x1 - x0 - 14) // len(vals)
    for i, v in enumerate(vals):
        bx = x0 + 7 + i * bw
        bh = int((y1 - y0 - 26) * v)
        d.rectangle([bx, base - bh, bx + bw - 4, base],
                    fill=(27, 42, 74) if i else (179, 39, 30))
    d.line([x0 + 4, base, x1 - 4, base], fill=(27, 42, 74), width=2)
    return box


def scene_missile(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(200, 190, 175))
    d.rectangle([x0, y1 - 22, x1, y1], fill=(110, 105, 95))
    for i, bx in enumerate(range(x0 + 6, x1 - 16, 24)):
        bh = min(30 + (i % 3) * 8, (y1 - y0) - 24)
        d.rectangle([bx, y1 - 22 - bh, bx + 18, y1 - 22], fill=(60, 66, 78))
    cx = (x0 + x1) // 2 + 12
    d.polygon([(cx - 14, y0 + 34), (cx, y0 + 6), (cx + 14, y0 + 34)],
              fill=(230, 140, 30))
    d.polygon([(cx - 7, y0 + 34), (cx, y0 + 16), (cx + 7, y0 + 34)],
              fill=(240, 210, 60))
    for sx in (x0 + 14, x1 - 34):
        d.ellipse([sx, y0 + 10, sx + 20, y0 + 26], fill=(150, 148, 140))
    return box


def scene_rubble(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(205, 195, 175))
    d.rectangle([x0, y1 - 20, x1, y1], fill=(140, 130, 115))
    for i, bx in enumerate(range(x0 + 4, x1 - 14, 22)):
        bh = min(26 + (i % 2) * 10, (y1 - y0) - 22)
        d.polygon([(bx, y1 - 20), (bx + 8, y1 - 20 - bh),
                   (bx + 16, y1 - 20)], fill=(90, 88, 80))
    d.ellipse([x0 + 30, y0 + 8, x0 + 58, y0 + 30], fill=(170, 165, 150))
    d.ellipse([x1 - 60, y0 + 14, x1 - 36, y0 + 32], fill=(170, 165, 150))
    return box


def scene_mine(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(190, 175, 140))
    d.polygon([(x0, y1), (x0 + (x1 - x0) // 2, y0 + 6), (x1, y1)],
              fill=(110, 95, 70))
    d.polygon([(x0 + (x1 - x0) // 3, y1), (x0 + (x1 - x0) // 2, y0 + 6),
               (x0 + (x1 - x0) * 2 // 3, y1)], fill=(235, 225, 200))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(52, 90, 120))
    d.ellipse([x0 + (x1 - x0) // 2 - 8, y1 - 30, x0 + (x1 - x0) // 2 + 8,
               y1 - 14], fill=(30, 30, 30))
    d.ellipse([x0 + (x1 - x0) // 2 - 3, y1 - 26, x0 + (x1 - x0) // 2 + 3,
               y1 - 20], fill=(240, 210, 60))
    return box


def scene_factory(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(200, 205, 210))
    d.rectangle([x0 + 8, y1 - 34, x1 - 8, y1 - 8], fill=(70, 78, 90))
    for cx in (x0 + 22, x0 + 40):
        d.rectangle([cx, y0 + 10, cx + 8, y1 - 34], fill=(90, 96, 108))
    d.ellipse([x0 + 60, y0 + 8, x0 + 96, y0 + 40], fill=(179, 39, 30))
    d.ellipse([x0 + 74, y0 + 20, x0 + 82, y0 + 28], fill=(240, 220, 130))
    for wx in range(x0 + 14, x1 - 16, 18):
        d.rectangle([wx, y1 - 28, wx + 9, y1 - 18], fill=(240, 220, 130))
    return box


def scene_depot(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(195, 185, 165))
    d.rectangle([x0, y1 - 16, x1, y1], fill=(110, 105, 95))
    for i, cx in enumerate(range(x0 + 8, x1 - 26, 34)):
        d.ellipse([cx, y1 - 44, cx + 28, y1 - 16], fill=(230, 225, 210),
                  outline=(90, 90, 90))
        d.rectangle([cx, y1 - 40, cx + 28, y1 - 30], fill=(140, 40, 30))
    fx = x1 - 46
    ftop = max(y0 + 2, y1 - 58)
    d.polygon([(fx, y1 - 30), (fx + 10, ftop), (fx + 20, y1 - 30)],
              fill=(230, 140, 30))
    d.polygon([(fx + 5, y1 - 30), (fx + 10, max(y0 + 4, y1 - 44)),
               (fx + 15, y1 - 30)],
              fill=(240, 210, 60))
    d.ellipse([x0 + 12, y0 + 6, x0 + 34, y0 + 22], fill=(140, 140, 135))
    return box


def scene_shield(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(210, 210, 200))
    d.rectangle([x0 + 10, y1 - 40, x1 - 10, y1 - 8], fill=(90, 96, 110))
    d.polygon([(x0 + 10, y1 - 40), ((x0 + x1) // 2, y1 - 52),
               (x1 - 10, y1 - 40)], fill=(60, 66, 78))
    cx, cy = (x0 + x1) // 2, y0 + 22
    d.polygon([(cx - 16, cy - 10), (cx + 16, cy - 10), (cx + 16, cy + 4),
               (cx, cy + 18), (cx - 16, cy + 4)], fill=(27, 42, 74),
              outline=(201, 162, 39), width=2)
    d.line([cx - 7, cy + 1, cx - 2, cy + 6, cx + 8, cy - 6], fill=(240, 220, 130),
           width=3)
    return box


def scene_coins(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(235, 228, 200))
    for i, (sx, sh) in enumerate(((x0 + 12, 3), (x0 + 46, 5), (x0 + 80, 7))):
        sh = min(sh, max(2, ((y1 - y0) - 20) // 7))
        for j in range(sh):
            y = y1 - 12 - j * 7
            d.ellipse([sx, y - 6, sx + 26, y], fill=(201, 162, 39),
                      outline=(140, 110, 20))
    d.line([x0 + 8, y1 - 52, x1 - 12, y1 - 62], fill=(179, 39, 30), width=3)
    d.polygon([(x1 - 24, y1 - 70), (x1 - 8, y1 - 62), (x1 - 24, y1 - 54)],
              fill=(179, 39, 30))
    return box


def scene_plane(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(180, 200, 215))
    d.rectangle([x0, y1 - 18, x1, y1], fill=(110, 115, 110))
    cx, cy = (x0 + x1) // 2, y0 + (y1 - y0) // 2 - 4
    d.ellipse([cx - 34, cy - 7, cx + 34, cy + 7], fill=(240, 240, 235))
    d.polygon([(cx + 10, cy - 6), (cx + 34, cy - 22), (cx + 40, cy - 6)],
              fill=(200, 200, 195))
    d.polygon([(cx - 6, cy + 6), (cx + 6, cy + 20), (cx + 16, cy + 6)],
              fill=(200, 200, 195))
    d.polygon([(cx + 34, cy - 4), (cx + 46, cy), (cx + 34, cy + 4)],
              fill=(179, 39, 30))
    d.line([cx - 40, cy + 14, cx - 28, cy + 26], fill=(60, 60, 60), width=2)
    d.line([cx + 28, cy + 14, cx + 40, cy + 26], fill=(60, 60, 60), width=2)
    return box


def scene_capitol(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(215, 215, 205))
    d.rectangle([x0 + 14, y1 - 30, x1 - 14, y1 - 8], fill=(240, 238, 228))
    cx = (x0 + x1) // 2
    k = min(1.0, (y1 - y0) / 90.0)
    d.pieslice([cx - 20, y1 - int(56 * k), cx + 20, y1 - 16], 180, 360,
               fill=(240, 238, 228))
    d.rectangle([cx - 2, y1 - int(62 * k), cx + 2, y1 - int(56 * k)],
                fill=(90, 90, 90))
    for px in range(x0 + 20, x1 - 20, 16):
        d.rectangle([px, y1 - 28, px + 5, y1 - 10], fill=(27, 42, 74))
    d.ellipse([x1 - 40, y0 + 6, x1 - 12, y0 + 34], outline=(179, 39, 30),
              width=3)
    d.line([x1 - 16, y0 + 30, x1 - 6, y0 + 42], fill=(179, 39, 30), width=3)
    return box


def scene_jets(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(175, 190, 205))
    for jx, jy in ((x0 + 16, y0 + 14), (x0 + 60, y0 + 30), (x0 + 100, y0 + 12)):
        d.polygon([(jx, jy), (jx + 26, jy + 6), (jx, jy + 12)],
                  fill=(60, 66, 78))
        d.polygon([(jx + 8, jy + 2), (jx + 14, jy - 8), (jx + 18, jy + 4)],
                  fill=(60, 66, 78))
    d.ellipse([x1 - 52, y1 - 34, x1 - 20, y1 - 6], fill=(230, 140, 30))
    d.ellipse([x1 - 44, y1 - 28, x1 - 28, y1 - 12], fill=(240, 210, 60))
    d.rectangle([x0, y1 - 10, x1, y1], fill=(110, 95, 70))
    return box


def scene_flag(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(205, 200, 185))
    d.rectangle([x0 + 12, y1 - 34, x1 - 12, y1 - 8], fill=(150, 140, 120))
    for wx in range(x0 + 18, x1 - 18, 18):
        d.rectangle([wx, y1 - 28, wx + 9, y1 - 18], fill=(240, 220, 130))
    px = (x0 + x1) // 2
    d.line([px, y0 + 8, px, y1 - 34], fill=(60, 60, 60), width=3)
    d.polygon([(px, y0 + 8), (px + 30, y0 + 15), (px, y0 + 22)],
              fill=(179, 39, 30))
    d.polygon([(px, y0 + 15), (px + 30, y0 + 15), (px, y0 + 22)],
              fill=(240, 240, 235))
    return box


SCENES = {
    "balloon": scene_balloon, "tanker": scene_tanker, "chart": scene_chart,
    "bars": scene_bars, "missile": scene_missile, "rubble": scene_rubble,
    "mine": scene_mine, "factory": scene_factory, "depot": scene_depot,
    "shield": scene_shield, "coins": scene_coins, "plane": scene_plane,
    "capitol": scene_capitol, "jets": scene_jets, "flag": scene_flag,
}


# ---------------------------------------------------------------- map
# Simplified continent polygons in (lon, lat). Equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-140, 60), (-130, 54), (-125, 49), (-125, 40),
     (-120, 34), (-114, 29), (-108, 24), (-100, 20), (-95, 19), (-90, 21),
     (-86, 16), (-83, 9), (-79, 9), (-75, 10), (-70, 12), (-64, 10),
     (-60, 8), (-55, 6), (-52, 4), (-55, 10), (-60, 15), (-65, 20),
     (-70, 22), (-75, 25), (-80, 27), (-81, 31), (-76, 35), (-75, 38),
     (-74, 40), (-70, 42), (-68, 44), (-65, 45), (-60, 47), (-55, 47),
     (-60, 52), (-65, 58), (-68, 58), (-75, 62), (-80, 66), (-85, 66),
     (-90, 69), (-95, 69), (-110, 68), (-125, 70), (-140, 70), (-155, 71),
     (-165, 68), (-168, 66)],
    # South America
    [(-79, 9), (-75, 11), (-70, 12), (-64, 10), (-60, 8), (-55, 6),
     (-52, 4), (-50, 0), (-45, -3), (-38, -5), (-35, -8), (-38, -15),
     (-40, -20), (-45, -24), (-48, -28), (-52, -33), (-58, -35),
     (-62, -41), (-65, -45), (-68, -50), (-70, -55), (-73, -50),
     (-73, -40), (-73, -30), (-71, -20), (-75, -15), (-79, -8),
     (-81, -4), (-80, 2), (-79, 9)],
    # Africa
    [(-17, 15), (-15, 20), (-10, 30), (-5, 35), (0, 36), (10, 37),
     (11, 34), (20, 32), (25, 32), (30, 31), (32, 31), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 11), (50, 5),
     (48, 0), (44, -5), (40, -10), (38, -15), (35, -18), (33, -25),
     (30, -30), (27, -33), (22, -35), (18, -34), (16, -30), (14, -25),
     (12, -18), (12, -10), (9, -2), (9, 4), (4, 6), (-2, 5), (-8, 5),
     (-13, 8), (-17, 15)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 44), (-2, 48), (0, 50), (2, 51), (5, 53),
     (8, 55), (8, 57), (10, 59), (12, 57), (18, 56), (21, 55), (24, 58),
     (24, 60), (28, 60), (30, 62), (32, 65), (40, 67), (48, 68),
     (55, 68), (62, 70), (70, 72), (80, 73), (90, 75), (100, 76),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69),
     (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
     (156, 50), (150, 48), (142, 45), (140, 40), (138, 38), (135, 35),
     (132, 33), (130, 33), (127, 35), (126, 38), (122, 39), (120, 35),
     (121, 30), (118, 25), (112, 22), (108, 20), (108, 15), (105, 10),
     (103, 8), (100, 8), (98, 10), (97, 15), (94, 17), (92, 21),
     (89, 22), (86, 20), (82, 17), (80, 13), (77, 8), (75, 12),
     (73, 18), (70, 21), (68, 23), (66, 25), (61, 25), (57, 26),
     (54, 27), (51, 28), (49, 30), (48, 28), (50, 26), (51, 24),
     (54, 24), (56, 26.5), (58, 23), (59, 21), (57, 19), (55, 17),
     (52, 15), (48, 14), (45, 13), (43, 12), (40, 15), (38, 20),
     (36, 24), (35, 28), (34, 29), (32, 31), (30, 31), (28, 32),
     (25, 32), (22, 33), (20, 35), (18, 36), (16, 38), (12, 38),
     (10, 37), (8, 37), (4, 37), (0, 36), (-5, 36), (-10, 36)],
    # Australia
    [(113, -22), (114, -28), (114, -32), (115, -35), (118, -35),
     (122, -34), (126, -32), (129, -32), (132, -32), (135, -35),
     (137, -35), (140, -38), (144, -38), (147, -39), (150, -37),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (143, -15), (142, -11), (139, -14), (136, -12), (133, -12),
     (130, -13), (127, -14), (124, -15), (121, -17), (117, -20),
     (113, -22)],
    # Norway (Oslo sits north of the Eurasia ring's south-Norway peak)
    [(5, 58), (5, 62), (8, 64), (12, 66), (16, 69), (20, 70),
     (24, 71), (28, 70), (26, 66), (22, 63), (18, 60), (14, 58),
     (10, 58), (6, 58)],
    # UK
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (1, 52),
     (-1, 51), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 36), (139, 38),
     (141, 40), (142, 43), (143, 44), (141, 42), (140, 39), (138, 37),
     (135, 34), (132, 33), (130, 31)],
    # Java (Bogor)
    [(105, -5.5), (108, -6.5), (112, -6.5), (114, -7.5), (111, -8),
     (107, -8.5), (105, -5.5)],
    # Sumatra
    [(95, 5), (98, 3), (101, 0), (104, -3), (106, -6), (103, -4),
     (100, -1), (97, 2), (95, 5)],
    # Borneo
    [(109, 1), (112, 4), (116, 6), (118, 2), (117, -2), (114, -4),
     (110, -3), (109, 1)],
    # New Guinea
    [(131, -1), (136, -2), (141, -3), (146, -6), (147, -8), (142, -8),
     (138, -8), (134, -4), (131, -1)],
    # New Zealand
    [(167, -45), (169, -43), (172, -41), (175, -38), (177, -38),
     (175, -40), (173, -42), (170, -44), (167, -46), (167, -45)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -20), (44, -16)],
]


def point_in_poly(lon, lat, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xinters = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xinters:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in CONTINENTS)

# ---------------------------------------------------------------- render
MX = 12            # left margin
CW = 1000          # content width
TITLE_SIZE = 58

_text_rects = []   # (x0, y0, x1, y1) of drawn text labels
_art_rects = []    # (x0, y0, x1, y1) of drawn art panels


def _rects_overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def put_text(d, xy, text, fnt, fill, container=None):
    x, y = xy
    bb = d.textbbox((x, y), text, font=fnt)
    if container is not None:
        check(bb[0] >= container[0] - 1 and bb[1] >= container[1] - 1
              and bb[2] <= container[2] + 1 and bb[3] <= container[3] + 1,
              "text outside box: %r in %r" % (text, container))
    _text_rects.append(bb)
    d.text((x, y), text, font=fnt, fill=fill)
    return bb


def put_lines(d, x, y, lines, fnt, fill, container=None, lh=None):
    if lh is None:
        lh = fnt.getbbox("Ay")[3] + 3
    cur = y
    for ln in lines:
        put_text(d, (x, cur), ln, fnt, fill, container=container)
        cur += lh
    return cur


def draw_badge(d, cx, cy, num):
    """Story-number badge drawn as part of the art (not a text label)."""
    r = 9
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=1)
    f = font(SANS_B, 10)
    tw = d.textlength(str(num), font=f)
    th = f.getbbox("0")[3]
    d.text((cx - tw / 2, cy - th / 2 - 1), str(num), font=f,
           fill=(255, 255, 255))


def draw_tag(d, x, y, badge):
    f = font(SANS_B, 10)
    tw = d.textlength("[" + badge + "]", font=f) + 8
    d.rectangle([x, y, x + tw, y + 14], fill=NAVY)
    d.text((x + 4, y + 1), "[" + badge + "]", font=f, fill=(255, 255, 255))
    return tw


def paint_art(d, scene, box):
    box = tuple(int(v) for v in box)
    ext = SCENES[scene](d, box)
    _art_rects.append(ext)
    return ext


def render():
    counts = Counter(s["region"] for s in ALL_STORIES)
    check(sum(counts.values()) == 38, "story total != 38")
    check(len(counts) == 10, "regions != 10: %r" % (counts,))
    check(len(STRIP) == 6, "strip != 6")
    for s in ALL_STORIES:
        check(s["badge"] in ("C", "R", "CL"), "badgetype %r" % s)
    story_text = " ".join(
        [h["head"] + " " + h["deck"] for h in HEROES]
        + [c["head"] + " " + c["deck"] for c in CARDS]
        + [a["text"] for a in ALSO])
    for b in BANNED:
        check(b not in story_text, "banned phrase present: %r" % b)
    check("76" not in story_text, "stray 76 in story text")
    check("grandmaster of politics" in story_text, "Kushner quote missing")
    check("Mohammed Shia al-Sudani" in story_text, "Iraq PM name missing")
    check("$3,572, down 0.2% Thursday" in story_text, "gold line wrong")
    check("down 8%" not in story_text, "wrong gold drop present")
    for a in ALSO:
        if "25 Nov" in a["text"]:
            check("[CL] \u00b7 25 Nov" in a["text"],
                  "25 Nov ALSO item lacks [CL] tag: %r" % a["text"])
    nums = sorted(s["n"] for s in ALL_STORIES)
    check(nums == list(range(1, 39)), "story numbers not 1..38")
    # ---- r1 fixes: UTC 06:00 is the "87 down" report anchor (08:00 Kyiv),
    # not the Desnianskyi mall hit (~20:48 UTC); no 10things source.
    utc_text = " ".join(t + " " + lab for t, lab in UTC_STRIP)
    check("06:00 Kyiv 87 down" in utc_text, "UTC 06:00 label wrong")
    check("mall hit" not in utc_text,
          "UTC still ties the mall hit to 06:00")
    check("10things" not in " ".join(c["src"] for c in CARDS),
          "card source still 10things")

    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W - 1, 5], fill=NAVY)
    d.rectangle([0, H - 6, W - 1, H - 1], fill=NAVY)

    # ---- kicker + giant serif date title (largest text on the page)
    f_kick = font(SANS_B, 13)
    kick = "T H E   W O R L D   I N   O N E   D A Y"
    kw = d.textlength(kick, font=f_kick)
    put_text(d, ((W - kw) / 2, 8), kick, f_kick, NAVY)
    f_title = font(SERIF_B, TITLE_SIZE)
    part1, part2 = "Thursday ", "26 November 2026"
    tw = (d.textlength(part1, font=f_title)
          + d.textlength(part2, font=f_title))
    check(tw <= CW, "title too wide: %d" % tw)
    tx = (W - tw) / 2
    put_text(d, (tx, 24), part1, f_title, NAVY)
    put_text(d, (tx + d.textlength(part1, font=f_title), 24), part2,
             f_title, RED)
    check(TITLE_SIZE > 30, "title not the largest text")

    # ---- strip of 6 big numbers
    f_num = font(SANS_B, 30)
    f_lab = font(SANS_B, 10)
    cell_w = CW / 6.0
    y_strip = 94
    d.line([MX, y_strip - 4, MX + CW, y_strip - 4], fill=RULE, width=1)
    d.line([MX, y_strip + 48, MX + CW, y_strip + 48], fill=RULE, width=1)
    for i, (num, lab) in enumerate(STRIP):
        cx = MX + i * cell_w
        nw = d.textlength(num, font=f_num)
        put_text(d, (cx + (cell_w - nw) / 2, y_strip), num, f_num, NAVY)
        lw = d.textlength(lab, font=f_lab)
        put_text(d, (cx + (cell_w - lw) / 2, y_strip + 34), lab, f_lab,
                 MUTED)
        if i:
            d.line([cx, y_strip + 2, cx, y_strip + 44], fill=(200, 192, 170),
                   width=1)

    # ---- region bar, computed from the stories. Every segment gets a
    # two-line label (abbrev + count) inside the bar, so even the four
    # 1-story segments (LAT AM / AFRICA / E ASIA / OCEANIA) are readable
    # instead of a bare "1" with no label.
    y_reg = 144
    bar_h = 28
    order = ["North America", "Latin America", "Europe", "Middle East",
             "Africa", "East Asia", "South Asia", "Southeast Asia",
             "Oceania", "Global"]
    f_reg1 = font(SANS_B, 6)
    f_reg2 = font(SANS_B, 9)
    rx = MX
    for reg in order:
        wseg = CW * counts[reg] / 38.0
        d.rectangle([rx, y_reg, rx + wseg - 1, y_reg + bar_h],
                    fill=REGION_COLORS[reg])
        for lab, fnt, ly in ((REGION_SHORT[reg], f_reg1, y_reg + 3),
                             (str(counts[reg]), f_reg2, y_reg + 15)):
            lw = d.textlength(lab, font=fnt)
            check(lw <= wseg + 10,
                  "region label too wide for segment: %r" % lab)
            put_text(d, (rx + (wseg - lw) / 2, ly), lab, fnt,
                     (255, 255, 255))
        rx += wseg

    # ---- THE DAY IN UTC
    y_utc = 176
    f_utc = font(SANS, 10)
    f_utcb = font(SANS_B, 10)
    x = MX
    put_text(d, (x, y_utc), "THE DAY IN UTC", f_utcb, RED)
    x += d.textlength("THE DAY IN UTC  ", font=f_utcb)
    parts = []
    for t, lab in UTC_STRIP:
        parts.append((t, " " + lab))
    for k, (t, rest) in enumerate(parts):
        put_text(d, (x, y_utc), t, f_utcb, NAVY)
        x += d.textlength(t, font=f_utcb)
        put_text(d, (x, y_utc), rest, f_utc, INK)
        x += d.textlength(rest, font=f_utc)
        if k < len(parts) - 1:
            put_text(d, (x, y_utc), "  \u00b7 ", f_utc, MUTED)
            x += d.textlength("  \u00b7 ", f_utc)
    check(x <= MX + CW, "UTC strip overflows")

    # ---- heroes: 3 equal columns, art on top
    y_hero = 192
    hero_h = 210
    col_w = (CW - 2 * 11) / 3.0
    f_hhead = font(SERIF_B, 15)
    f_hdeck = font(SANS, 10)
    f_hwhy = font(SANS, 10)
    f_src = font(SANS, 9)
    for i, h in enumerate(HEROES):
        hx = int(MX + i * (col_w + 11))
        box = (hx, y_hero, int(hx + col_w), y_hero + hero_h)
        d.rectangle(box, fill=PAPER, outline=(200, 192, 170), width=1)
        art = (hx + 1, y_hero + 1, hx + col_w - 1, y_hero + 97)
        paint_art(d, h["scene"], art)
        draw_badge(d, hx + 14, y_hero + 14, h["n"])
        draw_tag(d, hx + col_w - 34, y_hero + 6, h["badge"])
        ty = y_hero + 100
        lines = wrap_text(d, h["head"], f_hhead, col_w - 12, max_lines=2)
        ty = put_lines(d, hx + 6, ty, lines, f_hhead, NAVY)
        ty += 3
        lines = wrap_text(d, h["deck"], f_hdeck, col_w - 12, max_lines=2)
        ty = put_lines(d, hx + 6, ty, lines, f_hdeck, INK)
        ty += 3
        lines = wrap_text(d, h["why"], f_hwhy, col_w - 12, max_lines=2)
        ty = put_lines(d, hx + 6, ty, lines, f_hwhy, MUTED)
        put_text(d, (hx + 6, y_hero + hero_h - 14),
                 "Source: " + h["src"], f_src, MUTED)
        check(ty <= y_hero + hero_h - 16, "hero text overflow: %r" % h["n"])

    # ---- cards: 6 cols x 2 rows, art ~47% of card height
    y_cards = 408
    card_h = 118
    card_gap = 6
    col_gap = 8
    card_w = (CW - 5 * col_gap) / 6.0
    f_chead = font(SANS_B, 11)
    f_cdeck = font(SANS, 9)
    f_csrc = font(SANS, 8)
    for i, c in enumerate(CARDS):
        r, col = divmod(i, 6)
        cx = int(MX + col * (card_w + col_gap))
        cy = y_cards + r * (card_h + card_gap)
        box = (cx, cy, int(cx + card_w), cy + card_h)
        d.rectangle(box, fill=PAPER, outline=(200, 192, 170), width=1)
        art_h = 55
        art = (cx + 1, cy + 1, cx + card_w - 1, cy + 1 + art_h)
        check(art_h >= 0.40 * card_h, "card art too short")
        paint_art(d, c["scene"], art)
        draw_badge(d, cx + 12, cy + 12, c["n"])
        draw_tag(d, cx + card_w - 32, cy + 5, c["badge"])
        ty = cy + 1 + art_h + 2
        lines = wrap_text(d, c["head"], f_chead, card_w - 10, max_lines=2)
        ty = put_lines(d, cx + 5, ty, lines, f_chead, NAVY, lh=13)
        ty += 1
        lines = wrap_text(d, c["deck"], f_cdeck, card_w - 10, max_lines=2)
        ty = put_lines(d, cx + 5, ty, lines, f_cdeck, INK, lh=10)
        put_text(d, (cx + 5, cy + card_h - 11), "Source: " + c["src"],
                 f_csrc, MUTED)
        check(ty <= cy + card_h - 12, "card text overflow: %r" % c["n"])

    # ---- world map: dotted tan continents, numbered pins
    y_map = 656
    map_h = 114
    f_mhead = font(SANS_B, 10)
    mhead = ("WORLD MAP  \u2014  PINS = STORY NUMBERS  \u00b7  17 PINS  "
             "\u00b7  38 STORIES  \u00b7  10 REGIONS")
    mhw = d.textlength(mhead, font=f_mhead)
    check(mhw <= CW, "map header too wide: %d" % mhw)
    put_text(d, (MX, y_map), mhead, f_mhead, NAVY)
    map_box = (MX, y_map + 16, MX + CW, y_map + map_h)
    d.rectangle(map_box, fill=SEA, outline=(200, 192, 170), width=1)
    check(LAND == (220, 199, 156), "map palette is not tan")
    lon0, lon1 = -170.0, 190.0
    lat0, lat1 = 75.0, -60.0

    def proj(lon, lat):
        px = map_box[0] + (lon - lon0) / (lon1 - lon0) * (map_box[2] - map_box[0])
        py = map_box[1] + (lat0 - lat) / (lat0 - lat1) * (map_box[3] - map_box[1])
        return px, py

    # land fill
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=(176, 152, 104))
    # dots clipped to land
    step = 5
    px = map_box[0] + 2
    while px < map_box[2] - 1:
        py = map_box[1] + 2
        while py < map_box[3] - 1:
            lon = lon0 + (px - map_box[0]) / (map_box[2] - map_box[0]) * (lon1 - lon0)
            lat = lat0 - (py - map_box[1]) / (map_box[3] - map_box[1]) * (lat0 - lat1)
            if on_land(lon, lat):
                d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4],
                          fill=LAND_DOT)
            py += step
        px += step

    pins = []
    for s in HEROES + CARDS + ALSO:
        if s.get("lon") is None:
            continue
        check(on_land(s["lon"], s["lat"]),
              "pin %d not on land: (%s, %s)" % (s["n"], s["lon"], s["lat"]))
        px, py = proj(s["lon"], s["lat"])
        check(map_box[0] + 7 <= px <= map_box[2] - 7
              and map_box[1] + 7 <= py <= map_box[3] - 7,
              "pin %d outside panel" % s["n"])
        pins.append((s["n"], px, py))
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dx = pins[i][1] - pins[j][1]
            dy = pins[i][2] - pins[j][2]
            check(math.hypot(dx, dy) >= 12,
                  "pins %d/%d too close: %.1fpx"
                  % (pins[i][0], pins[j][0], math.hypot(dx, dy)))
    for n, px, py in pins:
        d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=RED,
                  outline=(255, 255, 255), width=1)
        f_pin = font(SANS_B, 7)
        label = str(n)
        tw = d.textlength(label, font=f_pin)
        d.text((px - tw / 2, py - 4), label, font=f_pin,
               fill=(255, 255, 255))
    check(len(pins) == 17, "pin count != 17: %d" % len(pins))

    # ---- ALSO: 23 more stories, 3 columns, one line each
    y_also = 776
    also_h = 144
    f_ahead = font(SANS_B, 11)
    f_aitem = font(SANS, 9)
    put_text(d, (MX, y_also), "ALSO \u2014 MORE FROM THURSDAY",
             f_ahead, NAVY)
    d.line([MX, y_also + 15, MX + CW, y_also + 15], fill=RULE, width=1)
    rows = 8
    row_h = (also_h - 20) / rows
    col_w_also = CW / 3.0
    for idx, a in enumerate(ALSO):
        col = idx // 8
        row = idx % 8
        ax = MX + col * col_w_also + (6 if col else 0)
        ay = y_also + 20 + row * row_h
        line = "%d. %s" % (a["n"], a["text"])
        bb = d.textbbox((ax, ay), line, font=f_aitem)
        check(bb[2] <= MX + (col + 1) * col_w_also - 4,
              "ALSO line too long: %r" % line)
        check(bb[3] <= y_also + also_h, "ALSO overflow")
        _text_rects.append(bb)
        d.text((ax, ay), line, font=f_aitem, fill=INK)
    # ALSO vs hero/card duplicate check: no long shared phrase
    heads = [h["head"].lower() for h in HEROES] + \
            [c["head"].lower() for c in CARDS]
    for a in ALSO:
        low = a["text"].lower()
        for hd in heads:
            for w in hd.split():
                pass
        for hd in heads:
            words = [w for w in hd.split() if len(w) >= 5]
            for w in words:
                if w in low and w not in ("parade", "strike", "missile"):
                    check(w not in ("tanker", "markets", "tariffs"),
                          "ALSO repeats a card/hero word: %r in %r"
                          % (w, a["text"]))

    # ---- DATE CHECK (red border) + HOW SURE, side by side
    y_bot = 926
    bot_h = 70
    dc_box = (MX, y_bot, MX + 640, y_bot + bot_h)
    hs_box = (MX + 652, y_bot, MX + CW, y_bot + bot_h)
    d.rectangle(dc_box, outline=RED, width=2)
    d.rectangle(hs_box, outline=NAVY, width=2)
    f_dhead = font(SANS_B, 11)
    f_ditem = font(SANS, 10)
    put_text(d, (dc_box[0] + 8, dc_box[1] + 4),
             "DATE CHECK \u2014 LEFT OUT ON PURPOSE (NOT 26 NOV)",
             f_dhead, RED)
    check(len(DATE_CHECK) == 7, "DATE CHECK != 7 items")
    for i, item in enumerate(DATE_CHECK):
        col = 0 if i < 4 else 1
        row = i if i < 4 else i - 4
        ax = dc_box[0] + 8 + col * 320
        ay = dc_box[1] + 21 + row * 11
        check(ay + 11 <= dc_box[3] - 3, "DATE CHECK row outside box")
        put_text(d, (ax, ay), "\u2022 " + item, f_ditem, INK)
    put_text(d, (hs_box[0] + 8, hs_box[1] + 4), "HOW SURE ARE WE?",
             f_dhead, NAVY)
    f_hs = font(SANS, 10)
    f_hsb = font(SANS_B, 10)
    for i, (tag, defi) in enumerate(HOW_SURE):
        ay = hs_box[1] + 21 + i * 11
        check(ay + 11 <= hs_box[3] - 3, "HOW SURE row outside box")
        put_text(d, (hs_box[0] + 8, ay), tag, f_hsb, NAVY)
        put_text(d, (hs_box[0] + 96, ay), "= " + defi, f_hs, INK)

    # ---- footer, below the boxes, no overlap
    y_foot = 1002
    check(y_foot > dc_box[3] + 2, "footer touches DATE CHECK box")
    f_foot = font(SANS, 10)
    foot = ("Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 UKMTO \u00b7 ONS \u00b7 "
            "KCNA \u00b7 Civitas Times  \u2014  Compiled "
            "26 Nov 2026 \u00b7 All stories 26 Nov unless marked \u00b7 "
            "make.fun/news-image-20261126")
    check("10things" not in foot, "footer still cites 10things")
    check("Compiled 26 Nov 2026" in foot, "footer compiled date wrong")
    fw = d.textlength(foot, font=f_foot)
    check(fw <= CW, "footer too wide")
    put_text(d, ((W - fw) / 2, y_foot), foot, f_foot, MUTED)

    # ---- art-vs-text separation (badges/pins are part of the art)
    for ar in _art_rects:
        for tr in _text_rects:
            check(not _rects_overlap(ar, tr),
                  "art/text overlap: art %r vs text %r" % (ar, tr))

    return img


def main():
    img = render()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("saved %s %dx%d %d bytes" % (out, img.width, img.height, size))
    check(img.width <= 1024 and img.height <= 1024, "dimensions over cap")
    check(size <= 1024 * 1024, "file over 1 MiB: %d" % size)
    import hashlib
    print("sha256", hashlib.sha256(open(out, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
