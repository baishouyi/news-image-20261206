#!/usr/bin/env python3
"""Render the Dec 6 2026 world-news front page (1024x1024 PNG) with Pillow.

Fresh script, written for this entry. Text only; no image-generation model.
Fonts: DejaVu (system; only Serif Book/Bold are installed here, so the
italic dek/caption fall back to regular Serif, as in the Dec 5 entry).
Layout: masthead, dateline, lead, two-column row, 2x2 grid, markets
strip, IN BRIEF row, folio. Every section asserts it stays inside its
allotted band, so overflow fails loudly instead of silently clipping.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (17, 17, 17)
RED = (163, 18, 18)
GREY = (85, 85, 85)
LIGHT_RULE = (150, 145, 130)

F = "/usr/share/fonts/truetype/dejavu/"

def font(name, size):
    return ImageFont.truetype(F + name, size)

SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

MX = 40            # left/right margin
CW = W - 2 * MX    # 944 content width

def text_w(s, f):
    return d.textbbox((0, 0), s, font=f)[2]

def wrap(s, f, width):
    """Greedy word wrap to pixel width."""
    lines, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if text_w(trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines

def draw_lines(lines, f, x, y, lh, fill=INK):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y

def rule(y, w=2, fill=INK):
    d.line([(MX, y), (W - MX, y)], fill=fill, width=w)

def centered(s, f, y, fill=INK):
    d.text(((W - text_w(s, f)) // 2, y), s, font=f, fill=fill)

# ---------- masthead ----------
y = 26
centered("THE WORLD IN ONE IMAGE", SERIF_B(52), y)
y = 96
rule(y, 3)
d.line([(MX, y + 5), (W - MX, y + 5)], fill=INK, width=1)

# ---------- dateline ----------
y = 112
centered("SUNDAY, 6 DECEMBER 2026  \u00b7  THE DAY'S NEWS, ON ONE PAGE",
         SANS_B(16), y)
y = 140
rule(y, 1, LIGHT_RULE)

# ---------- lead ----------
y = 156
d.text((MX, y), "FORT HOOD  \u00b7  TEXAS \u2014 FIRST MILITARY EXECUTION IN 65 YEARS",
       font=SANS_B(15), fill=RED)
y = 178
headline = "FORT HOOD EXECUTION"
head_f = SERIF_B(62)
if text_w(headline, head_f) > CW:
    head_f = SERIF_B(54)
assert text_w(headline, head_f) <= CW, "lead headline too wide"
d.text((MX, y), headline, font=head_f, fill=INK)
y = 250
dek = ("Nidal Hasan, who killed 13 people at the base in 2009, dies by "
       "firing squad \u2014 the first U.S. military execution since 1961, "
       "and the first Army firing squad since 1945.")
y = draw_lines(wrap(dek, SERIF(19), CW), SERIF(19), MX, y, 25)
y += 6
body = ("Former Army Maj. Nidal Hasan, 56, was executed by a 14-soldier "
        "firing squad at Fort Hood, Texas, on Saturday, 17 years after he "
        "gunned down 13 people at the base. He was pronounced dead at "
        "1:17 p.m. local time. President Trump, who approved the execution "
        "in October, called it \u201can act of justice.\u201d The Supreme "
        "Court had rejected Hasan\u2019s last appeal hours earlier.")
y = draw_lines(wrap(body, SERIF(16), CW), SERIF(16), MX, y, 22)
assert y <= 420, f"lead body overruns: ends {y}"
y = 424
rule(y, 1, LIGHT_RULE)

# ---------- two-column row ----------
def two_col(y, left, right):
    col_w = (CW - 20) // 2
    ends = []
    for x, (head, txt) in ((MX, left), (MX + col_w + 20, right)):
        yy = y
        yy = draw_lines(wrap(head, SERIF_B(23), col_w), SERIF_B(23), x, yy, 28)
        yy = draw_lines(wrap(txt, SERIF(15), col_w), SERIF(15), x, yy + 4, 20)
        ends.append(yy)
    return max(ends)

y = two_col(440, (
    "TUNNEL FIRE KILLS 26",
    "A truck catches fire in the Jikeng Tunnel on the Shenyang\u2013Haikou "
    "Expressway in Fujian, China, trapping a bus behind the burning "
    "trailer. 22 die at the scene, 4 more in hospital \u2014 the deadliest "
    "road tunnel fire in years."),
    ("MINE ATTACK IN PAKISTAN",
     "Baloch separatist militants (BLF) storm Barrick\u2019s Reko Diq "
     "copper-gold mine in Balochistan and take hostages. 8 hostages "
     "killed \u2014 1 Australian, 2 South Africans, 5 Pakistanis; all 7 "
     "gunmen killed, 1 soldier died."))
assert y <= 560, f"two-column row overruns: ends {y}"
rule(566, 1, LIGHT_RULE)

# ---------- 2x2 grid ----------
def grid_cell(x, y, w, head, txt):
    yy = draw_lines(wrap(head, SANS_B(16), w), SANS_B(16), x, y, 21)
    yy = draw_lines(wrap(txt, SERIF(14), w), SERIF(14), x, yy + 3, 19)
    return yy

col_w = (CW - 20) // 2
cells = [
    ("UKRAINE HITS CHEMICAL PLANT",
     "Ukrainian missiles and drones strike the Redkino Experimental Plant "
     "in Tver overnight on Dec 6; the facility makes cruise missile fuel."),
    ("HOUTHI MISSILE HITS SAUDI PORT",
     "A Houthi ballistic missile strikes a pier at Farasan port; limited "
     "damage, no injuries. The Saudi-led coalition responds."),
    ("BITCOIN BELOW $42,000",
     "Bitcoin falls below $42,000 for the first time since January 2024, "
     "touching $41,985; market value drops below $1 trillion; AI and "
     "quantum fears blamed."),
    ("GAMBIA AWAITS RESULTS",
     "Gambians voted Saturday; incumbent Adama Barrow favoured for a "
     "third term; final results expected Sunday night; voters cast "
     "marbles into drums."),
]
gy = 582
for row in range(2):
    for col in range(2):
        head, txt = cells[row * 2 + col]
        end = grid_cell(MX + col * (col_w + 20), gy + row * 96, col_w, head, txt)
        assert end <= gy + row * 96 + 92, f"grid cell overruns: {head} ends {end}"
y = 582 + 2 * 96
rule(y + 2, 1, LIGHT_RULE)

# ---------- markets strip ----------
y = 792
d.text((MX, y), "MARKETS \u2014 FRIDAY'S CLOSES", font=SANS_B(15), fill=RED)
y = 818
markets = [
    ("S&P 500", "7,297", "\u25bc 1.47%", 1.47, RED),
    ("NASDAQ", "24,187", "\u25bc 2.37%", 2.37, RED),
    ("DOW", "50,761", "\u25bc 0.77%", 0.77, RED),
    ("BRENT OIL", "$91.63", "\u25bc 1.4%", 1.4, RED),
    ("US 10-YEAR", "5.02%", "\u25bc 1.1%", 1.1, RED),
]
mcol = CW // 5
for i, (name, val, chg, mag, col) in enumerate(markets):
    x = MX + i * mcol
    d.text((x, y), name, font=SANS_B(12), fill=GREY)
    d.text((x, y + 17), val, font=SERIF_B(21), fill=INK)
    d.text((x, y + 44), chg, font=SANS_B(13), fill=col)
    # bar: width proportional to |move|, max 2.5% -> 110px
    bw = int(mag / 2.5 * 110)
    if bw:
        d.rectangle([x, y + 66, x + bw, y + 72], fill=col)
    else:
        d.line([(x, y + 69), (x + 20, y + 69)], fill=GREY, width=2)
y = 892
cap = ("No trading on the weekend. Bitcoin slides below $42,000 for the "
       "first time since January 2024 as AI and quantum fears hit crypto.")
y = draw_lines(wrap(cap, SERIF(13), CW), SERIF(13), MX, y, 18)
assert y <= 914, f"markets caption overruns: ends {y}"
rule(918, 1, LIGHT_RULE)

# ---------- IN BRIEF ----------
y = 928
d.text((MX, y), "IN BRIEF", font=SANS_B(14), fill=RED)
y = 948
bcol = (CW - 40) // 3
briefs = [
    ("FRANCE CUTS RUSSIAN VISAS",
     "France will halve tourist visas for Russians in 2027, Foreign "
     "Minister Barrot says."),
    ("LULA HAS LESION REMOVED",
     "Brazil\u2019s Lula, 81, has a cancerous skin lesion removed from his "
     "arm; back at work Monday."),
    ("WALTZ TO THE PODIUM",
     "Trump names UN ambassador Mike Waltz as White House press secretary "
     "from Jan 1."),
]
ends = []
for i, (head, txt) in enumerate(briefs):
    x = MX + i * (bcol + 20)
    yy = draw_lines(wrap(head, SANS_B(13), bcol), SANS_B(13), x, y, 17)
    yy = draw_lines(wrap(txt, SERIF(13), bcol), SERIF(13), x, yy + 2, 17)
    ends.append(yy)
assert max(ends) <= 1002, f"IN BRIEF overruns: ends {max(ends)}"  # folio rule at 1004

# ---------- folio ----------
rule(1004, 1, LIGHT_RULE)
d.text((MX, 1010),
       "Stories as of ~02:00 UTC, 6 Dec 2026  \u00b7  Sources: U.S. Army, "
       "Xinhua/CCTV, Al Jazeera, Reuters, AP, Kyiv Independent, Bloomberg, "
       "Saudi Press Agency",
       font=SANS(10), fill=GREY)

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
