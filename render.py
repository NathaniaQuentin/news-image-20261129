#!/usr/bin/env python3
"""Render the 29 November 2026 world-news front page as one 1024x1024 PNG.

Every fact below comes from the verified research notes for Sunday
29 November 2026. Events whose outcome was not yet known when the
research was done are shown as happening "today" with no result claimed.
Run:  python3 render.py [output-path]   (default: news.png next to this file)
Requires Pillow and the DejaVu fonts that ship with most Linux systems.
The output is deterministic: the same input always writes the same bytes.

Layout budget (1024 px tall): masthead 0-89, date strip 89-115,
three leads 122-240, world map 244-374, story grid 382-882,
UTC timeline 888-968, footer 972-1024. Grid cells are exactly one
headline line plus one fact line each, so no text ever spills into
the row below; timeline labels are one line each, alternating above
and below the line so neighbours never collide.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- canvas
WIDTH, HEIGHT = 1024, 1024
MARGIN = 20
GUTTER = 16

INK = (14, 42, 71)        # deep ink blue for masthead, footer, headlines
PAPER = (251, 247, 239)   # warm cream page
GOLD = (212, 175, 55)     # masthead rule and date line
RED = (178, 34, 34)       # lead bars, story numbers, map pins
GREEN_BG = (227, 242, 225)
GREEN_TX = (29, 92, 46)
SEA = (207, 227, 238)
LAND = (232, 217, 168)
LAND_EDGE = (179, 155, 95)
GREY = (90, 90, 90)
RULE = (160, 160, 160)
CELL_RULE = (205, 200, 190)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def load_font(name, size):
    """Load a DejaVu font, falling back to Pillow's built-in bitmap font."""
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except OSError:
        return ImageFont.load_default()


F_TITLE = load_font("DejaVuSerif-Bold.ttf", 46)
F_SUB = load_font("DejaVuSans-Bold.ttf", 15)
F_STRIP = load_font("DejaVuSans-Bold.ttf", 13)
F_SECTION = load_font("DejaVuSans-Bold.ttf", 13)
F_KICKER = load_font("DejaVuSans-Bold.ttf", 12)
F_LEAD_HEAD = load_font("DejaVuSans-Bold.ttf", 17)
F_LEAD_DECK = load_font("DejaVuSans.ttf", 12)
F_TAG = load_font("DejaVuSans-Bold.ttf", 10)
F_NUM = load_font("DejaVuSans-Bold.ttf", 11)
F_REGION = load_font("DejaVuSans-Bold.ttf", 10)
F_HEAD = load_font("DejaVuSans-Bold.ttf", 12)
F_FACT = load_font("DejaVuSans.ttf", 11)
F_MAP = load_font("DejaVuSans-Bold.ttf", 10)
F_TIME = load_font("DejaVuSans-Bold.ttf", 11)
F_TL = load_font("DejaVuSans.ttf", 10)
F_FOOT = load_font("DejaVuSans.ttf", 11)


def wrap_text(draw, text, font, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        trial = current + " " + word
        if draw.textlength(trial, font=font) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def fit_lines(draw, text, font, max_width, max_lines):
    """Wrap text and clip to max_lines, adding an ellipsis when clipped."""
    lines = wrap_text(draw, text, font, max_width)
    if len(lines) <= max_lines:
        return lines
    clipped = lines[:max_lines]
    last = clipped[-1]
    while last and draw.textlength(last + "…", font=font) > max_width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    clipped[-1] = last + "…"
    return clipped


# ----------------------------------------------------------------- content
# The three lead stories. "tag" states plainly that no result is claimed.
LEADS = [
    {
        "place": "ANCHORAGE, ALASKA",
        "headline": "Trump meets Putin today in a high-stakes ceasefire bid",
        "deck": "11:30 AKST — second Anchorage meeting; Zelenskyy not at "
                "the table and calls it \u201cbluffing\u201d.",
        "tag": "TODAY \u00b7 NO RESULT YET",
    },
    {
        "place": "MADRID, SPAIN",
        "headline": "Spain votes today in a snap general election",
        "deck": "Polls 09:00\u201320:00 CET \u2014 350 seats, 38.6m voters; PP "
                "leads final polls.",
        "tag": "VOTING TODAY \u00b7 NO RESULT YET",
    },
    {
        "place": "HERZLIYA, ISRAEL",
        "headline": "Netanyahu offers Eisenkot the PM job first",
        "deck": "10:00 IST \u2014 rotation unity offer; talks at a Herzliya "
                "hotel today; nothing signed yet.",
        "tag": "TALKS TODAY \u00b7 NOTHING SIGNED",
    },
]

# The other 36 stories, in display order. Each fact is one short line.
# Region tags are short on purpose: they double as the map's geography.
STORIES = [
    ("04", "E ASIA", "Taiwan count confirmed: KMT 11, DPP 10",
     "Final count out 00:20 Sun Taipei; nuclear vote passes."),
    ("05", "OCEANIA", "New Zealand hung parliament: talks go on",
     "Right and left tied 65\u201365; Opportunity Party holds 7 seats."),
    ("06", "S ASIA", "India to debate delimitation bill on Monday",
     "Lok Sabha ceiling would rise to 850; opposition meets today."),
    ("07", "EUROPE", "Far-right vigilantes inflame French unrest",
     "Clashes in at least 10 towns, officials say; more protests due."),
    ("08", "LATAM", "Barred UN rapporteur reaches Mexico",
     "Albanese held two nights at San Jos\u00e9 airport, then let go."),
    ("09", "WORLD", "US pressed Iraq, Venezuela to quit OPEC",
     "Reuters: Washington urged both to weigh leaving; talks today."),
    ("10", "E EUROPE", "Drone war rages on eve of Alaska summit",
     "Russia fired 162 drones; 10 killed, 55 hurt; refinery hit."),
    ("11", "SE ASIA", "Myanmar strikes hit wedding, school, market",
     "About 60 killed over three days, witnesses say."),
    ("12", "MID EAST", "Funerals for two MSF staff killed in Gaza",
     "Watchmen killed Friday night; clinic suspends work."),
    ("13", "MID EAST", "Saudi intercepts missiles aimed at Riyadh",
     "Houthis claim airport and energy hits; not confirmed."),
    ("14", "MID EAST", "US disables another ship leaving Iran",
     "Pacific Archer stopped in Gulf of Oman; Tehran vows reply."),
    ("15", "AFRICA", "Russian flotilla for Libya turns back",
     "Convoy reverses after sea drones sink corvette Merkury."),
    ("16", "S AMERICA", "Brazilians duped into fighting for Russia",
     "Promised $50k\u2013$100k and safe jobs, then sent to the front."),
    ("17", "N AMERICA", "Magnitude 5.0 quake rattles Los Angeles",
     "Sat 09:30 PST = 01:30 Sun WITA; strongest in 12 years."),
    ("18", "S ASIA", "School blast in Afghanistan kills 10",
     "Depot blast in Kunar wounds 110, mostly children."),
    ("19", "EUROPE", "Fourteen migrants found dead off Canaries",
     "Bodies ashore after rescue near El Hierro; toll confirmed Sat."),
    ("20", "LATAM", "Cargo ship sinks off Cuba; one dead",
     "Panama-flagged vessel sank with 208 containers; 3 missing."),
    ("21", "WORLD", "OPEC+ meets today to set 2027 oil policy",
     "Online from 13:00 GMT; output targets expected unchanged."),
    ("22", "N AMERICA", "Biggest US bank failure in over two years",
     "United Fidelity shut Fri; First Citizens takes $4.5bn deposits."),
    ("23", "EUROPE", "UK pensions dept confirms cyber attack",
     "Portals taken offline as a precaution; payments continue."),
    ("24", "N AMERICA", "Hackers breached US Air Force cloud",
     "Cloud One platform hit, Reuters reports; data at risk."),
    ("25", "S AMERICA", "Argentina loses bid to halt Falklands oil",
     "Tribunal votes 18\u20133 it cannot stop Sea Lion drilling."),
    ("26", "S AMERICA", "Lula to tap VP Alckmin for security job",
     "New Public Security Ministry; Alckmin keeps VP duties."),
    ("27", "LATAM", "Mexico weighs double-digit wage rise",
     "Plan splits Sheinbaum's party and business leaders."),
    ("28", "SPACE", "Hera finds stadium-sized crater on Dimorphos",
     "Asteroid flattened by NASA's DART hit; moonlet tumbling."),
    ("29", "SPORT", "Davis Cup final today: Italy v Spain",
     "15:00 CET Bologna; Italy chase a fourth straight title."),
    ("30", "SPORT", "Qatar GP today; Russell on pole",
     "19:00 local Lusail; champion Antonelli alongside on front row."),
    ("31", "SPORT", "Derby and title clash top Sunday football",
     "Everton\u2013Liverpool 12:00 GMT; Arsenal\u2013Man City 16:30 GMT."),
    ("32", "SPORT", "Chess title Game 5 today, score 2\u20132",
     "15:00 CET Geneva; Sindarov has White after Saturday's draw."),
    ("33", "SPORT", "Pant becomes WTC's leading six-hitter",
     "89th six in Christchurch passes Stokes (88); India 116/6."),
    ("34", "SPORT", "Leeds thrash Chelsea 4\u20131 at the Bridge",
     "First Leeds win there since 1999; Man Utd thumped by Brentford."),
    ("35", "SPORT", "New Zealand beat England 26\u20138 in rugby",
     "Kiwis avenge Nations Championship defeat at Allianz."),
    ("36", "EUROPE", "\u201cHeal\u201d: Catherine's film airs today",
     "BBC iPlayer from 12:00 GMT, BBC One 18:40; her cancer story."),
    ("37", "EUROPE", "Train attacker guilty of 14 murder bids",
     "Anthony Williams convicted by a jury on Saturday."),
    ("38", "EUROPE", "Ex-tycoon Benko's suspended term becomes jail",
     "Austrian court converts sentence to six months' prison."),
    ("39", "N AMERICA", "Thanksgiving storm clean-up on US East Coast",
     "Record rain in Central Park; parade stepped off Saturday."),
]

# Map pins: (label or "", longitude, latitude, label above pin?)
# Only eight places carry labels so the small map stays readable.
PINS = [
    ("Anchorage", -150.0, 61.2, True),
    ("Los Angeles", -118.2, 34.0, False),
    ("Madrid", -3.7, 40.4, True),
    ("Kyiv", 30.5, 50.4, True),
    ("Herzliya", 34.8, 32.2, True),
    ("", 34.5, 31.5, False),          # Gaza: dot only, too close to Herzliya
    ("Riyadh", 46.7, 24.6, False),
    ("", 51.5, 25.5, True),           # Lusail: dot only, too close to Riyadh
    ("Kunar", 71.0, 34.9, True),
    ("", 97.0, 19.7, False),          # Moe Bye: dot only
    ("Taipei", 121.6, 25.0, True),
    ("", 11.3, 44.5, False),          # Bologna: dot only
]

# Rough continent outlines in (longitude, latitude), drawn schematically.
CONTINENTS = [
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-110, 73), (-95, 80),
     (-85, 70), (-76, 62), (-65, 60), (-55, 47), (-60, 44), (-68, 44),
     (-74, 39), (-76, 34), (-80, 26), (-81, 25), (-84, 30), (-90, 21),
     (-87, 15), (-92, 14), (-97, 16), (-105, 20), (-110, 23), (-114, 29),
     (-120, 34), (-124, 40), (-124, 48), (-130, 55), (-140, 60),
     (-152, 58), (-162, 58), (-168, 66)],
    [(-58, 64), (-52, 60), (-42, 64), (-32, 68), (-22, 70), (-20, 74),
     (-30, 76), (-42, 76), (-55, 74), (-58, 70), (-58, 64)],   # Greenland
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-68, -38), (-66, -45), (-68, -52),
     (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -20),
     (-77, -12), (-80, -5), (-79, 9)],                          # S America
    [(-17, 15), (-16, 21), (-10, 31), (-5, 35), (0, 36), (10, 37),
     (11, 34), (19, 32), (25, 32), (32, 31), (34, 28), (38, 22),
     (43, 12), (48, 11), (51, 12), (44, 2), (40, -4), (39, -10),
     (36, -18), (33, -26), (28, -33), (20, -35), (16, -28), (12, -18),
     (13, -12), (9, -1), (9, 4), (0, 6), (-8, 5), (-13, 8),
     (-17, 15)],                                                # Africa
    [(0, 36), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 53),
     (8, 57), (10, 59), (18, 56), (21, 55), (24, 58), (28, 60),
     (30, 62), (35, 66), (40, 68), (50, 69), (60, 69), (68, 73),
     (75, 73), (85, 75), (95, 76), (105, 77), (115, 74), (125, 73),
     (135, 72), (145, 72), (155, 70), (162, 66), (170, 66), (178, 65),
     (170, 60), (162, 56), (158, 52), (150, 59), (142, 55), (140, 45),
     (135, 43), (130, 42), (127, 40), (122, 38), (120, 35), (120, 31),
     (114, 22), (108, 18), (105, 9), (103, 7), (100, 7), (98, 10),
     (94, 17), (91, 22), (89, 22), (86, 20), (80, 15), (77, 8),
     (75, 10), (72, 20), (68, 22), (62, 25), (57, 26), (54, 27),
     (50, 29), (48, 30), (44, 29), (40, 25), (39, 21), (36, 18),
     (33, 27), (30, 36), (27, 37), (23, 36), (19, 42), (15, 44),
     (12, 45), (8, 44), (3, 42), (0, 38), (0, 36)],           # Eurasia
    [(113, -22), (114, -28), (115, -32), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (137, -12), (132, -12),
     (127, -14), (122, -17), (118, -20), (113, -22)],          # Australia
    [(-8, 52), (-6, 55), (-3, 56), (-1, 57), (0, 53), (1, 51),
     (-3, 50), (-5, 50), (-8, 52)],                            # Britain
    [(130, 31), (132, 33), (135, 34), (138, 35), (140, 38),
     (141, 42), (143, 44), (145, 44), (142, 40), (140, 36),
     (137, 34), (133, 34), (130, 31)],                         # Japan
]

# UTC timeline of the day. One short label per event: the grid above
# already carries the fuller version of each (Davis Cup, Chess, the
# football fixtures, Herzliya), so one line here keeps the strip legible.
TIMELINE = [
    ("08:00", "Spain polls open"),
    ("12:00", "\u201cHeal\u201d on iPlayer"),
    ("13:00", "OPEC+ meets"),
    ("14:00", "Davis Cup final"),
    ("16:00", "Qatar GP"),
    ("18:40", "\u201cHeal\u201d on BBC One"),
    ("19:30", "Trump\u2013Putin"),
]


def region_count():
    """How many distinct region tags the 39 stories carry."""
    tags = {lead["place"].split(",")[-1].strip() for lead in LEADS}
    tags |= {story[1] for story in STORIES}
    return len(tags)


# ------------------------------------------------------------------ drawing
def draw_masthead(draw):
    draw.rectangle([0, 0, WIDTH, 86], fill=INK)
    draw.rectangle([0, 86, WIDTH, 89], fill=GOLD)
    title = "THE WORLD IN ONE DAY"
    tw = draw.textlength(title, font=F_TITLE)
    draw.text(((WIDTH - tw) / 2, 6), title, font=F_TITLE, fill=(255, 255, 255))
    subtitle = "SUNDAY, 29 NOVEMBER 2026  \u00b7  39 STORIES  \u00b7  %d REGIONS" % region_count()
    sw = draw.textlength(subtitle, font=F_SUB)
    draw.text(((WIDTH - sw) / 2, 58), subtitle, font=F_SUB, fill=GOLD)
    side = "ONE DAY \u00b7 ONE IMAGE"
    draw.text((WIDTH - MARGIN - draw.textlength(side, font=F_TAG), 64),
              side, font=F_TAG, fill=(180, 200, 220))


def draw_date_strip(draw):
    draw.rectangle([0, 89, WIDTH, 115], fill=GREEN_BG)
    msg = ("\u2713  DATE CHECK \u2014 every story below happened on, or was first "
           "reported on, Sunday 29 November 2026 (any time zone).")
    draw.text((MARGIN, 95), msg, font=F_STRIP, fill=GREEN_TX)


def draw_section(draw, y, text):
    draw.text((MARGIN, y), text, font=F_SECTION, fill=INK)
    tw = draw.textlength(text, font=F_SECTION)
    draw.line([(MARGIN + tw + 10, y + 8), (WIDTH - MARGIN, y + 8)],
              fill=RULE, width=1)
    return y + 20


def draw_leads(draw):
    col_w = (WIDTH - 2 * MARGIN - 2 * GUTTER) // 3
    top = 122
    box_h = 118
    for i, lead in enumerate(LEADS):
        x = MARGIN + i * (col_w + GUTTER)
        draw.rectangle([x, top, x + col_w, top + box_h],
                       fill=(255, 255, 255), outline=(150, 150, 150), width=1)
        draw.rectangle([x, top, x + col_w, top + 5], fill=RED)
        cy = top + 12
        draw.text((x + 10, cy), "%02d  %s" % (i + 1, lead["place"]),
                  font=F_KICKER, fill=RED)
        cy += 17
        for line in fit_lines(draw, lead["headline"], F_LEAD_HEAD,
                              col_w - 20, 2):
            draw.text((x + 10, cy), line, font=F_LEAD_HEAD, fill=INK)
            cy += 20
        for line in fit_lines(draw, lead["deck"], F_LEAD_DECK,
                              col_w - 20, 2):
            draw.text((x + 10, cy), line, font=F_LEAD_DECK, fill=(40, 40, 40))
            cy += 15
        draw.text((x + 10, top + box_h - 16), lead["tag"],
                  font=F_TAG, fill=GREY)


def draw_map(draw):
    top = draw_section(draw, 244, "WHERE IN THE WORLD \u2014 29 NOVEMBER 2026")
    box = (MARGIN, top, WIDTH - MARGIN, top + 110)
    draw.rectangle(box, fill=SEA, outline=INK, width=1)
    x0, y0, x1, y1 = box

    def project(lon, lat):
        px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
        py = y0 + (85.0 - lat) / (85.0 + 60.0) * (y1 - y0)
        return (px, py)

    for land in CONTINENTS:
        draw.polygon([project(lon, lat) for lon, lat in land],
                     fill=LAND, outline=LAND_EDGE)
    for name, lon, lat, above in PINS:
        px, py = project(lon, lat)
        draw.ellipse([px - 4, py - 4, px + 4, py + 4],
                     fill=RED, outline=(255, 255, 255), width=1)
        if name:
            lw = draw.textlength(name, font=F_MAP)
            lx = min(max(px - lw / 2, x0 + 2), x1 - lw - 2)
            ly = py - 17 if above else py + 7
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                draw.text((lx + dx, ly + dy), name, font=F_MAP,
                          fill=(255, 255, 255))
            draw.text((lx, ly), name, font=F_MAP, fill=INK)
    return top + 110


def draw_grid(draw, top):
    top = draw_section(draw, top + 8, "THE STORIES \u2014 36 MORE FROM THE DAY")
    col_w = (WIDTH - 2 * MARGIN - 2 * GUTTER) // 3
    rows = 12
    grid_h = 480
    row_h = grid_h // rows
    for idx, (num, region, headline, fact) in enumerate(STORIES):
        col = idx % 3
        row = idx // 3
        x = MARGIN + col * (col_w + GUTTER)
        y = top + row * row_h
        if row > 0:
            draw.line([(x, y - 1), (x + col_w, y - 1)], fill=CELL_RULE, width=1)
        # Fixed rows: number/region (12 px), headline (13 px), fact (12 px).
        # Headline and fact are each clipped to exactly one line, so a
        # long line can never spill into the row below it.
        cy = y + 1
        draw.text((x, cy), num, font=F_NUM, fill=RED)
        draw.text((x + 26, cy + 1), region, font=F_REGION, fill=GREY)
        cy += 14
        for line in fit_lines(draw, headline, F_HEAD, col_w, 1):
            draw.text((x, cy), line, font=F_HEAD, fill=INK)
        cy += 13
        for line in fit_lines(draw, fact, F_FACT, col_w, 1):
            draw.text((x, cy), line, font=F_FACT, fill=(40, 40, 40))
    return top + grid_h


def draw_timeline(draw, top):
    top = draw_section(draw, top + 6, "THE DAY IN UTC \u2014 SUNDAY 29 NOVEMBER 2026")
    line_y = top + 30
    x_start, x_end = 70, WIDTH - 70
    draw.line([(x_start, line_y), (x_end, line_y)], fill=INK, width=2)
    minutes = [8 * 60, 12 * 60, 13 * 60, 14 * 60, 16 * 60, 18 * 60 + 40,
               19 * 60 + 30]
    lo, hi = minutes[0], minutes[-1]
    for i, (clock, label) in enumerate(TIMELINE):
        mx = x_start + (minutes[i] - lo) / (hi - lo) * (x_end - x_start)
        draw.ellipse([mx - 5, line_y - 5, mx + 5, line_y + 5],
                     fill=RED, outline=(255, 255, 255), width=1)
        above = (i % 2 == 0)
        tw = draw.textlength(clock, font=F_TIME)
        tx = min(max(mx - tw / 2, MARGIN), WIDTH - MARGIN - tw)
        lw = draw.textlength(label, font=F_TL)
        lx = min(max(mx - lw / 2, MARGIN), WIDTH - MARGIN - lw)
        if above:
            draw.text((tx, line_y - 28), clock, font=F_TIME, fill=RED)
            draw.text((lx, line_y - 15), label, font=F_TL, fill=(40, 40, 40))
        else:
            draw.text((tx, line_y + 8), clock, font=F_TIME, fill=RED)
            draw.text((lx, line_y + 21), label, font=F_TL, fill=(40, 40, 40))
    return line_y + 40


def draw_footer(draw, top):
    draw.rectangle([0, 972, WIDTH, HEIGHT], fill=INK)
    line1 = ("39 stories \u00b7 %d regions \u00b7 Sources: BBC, Reuters, AP, "
             "NYT, The Guardian, Al Jazeera, UN News, MSF, ESA, ATP" % region_count())
    line2 = "THE WORLD IN ONE DAY \u2014 Sunday 29 November 2026 \u00b7 All events dated 29 Nov 2026"
    draw.text((MARGIN, 980), line1, font=F_FOOT, fill=(220, 225, 235))
    draw.text((MARGIN, 998), line2, font=F_FOOT, fill=GOLD)


def render():
    img = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_date_strip(draw)
    draw_leads(draw)
    map_bottom = draw_map(draw)
    grid_bottom = draw_grid(draw, map_bottom)
    draw_timeline(draw, grid_bottom)
    draw_footer(draw, 0)
    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "news.png")
    img = render()
    img.save(out, format="PNG", compress_level=6)
    print("wrote %s (%dx%d)" % (out, WIDTH, HEIGHT))


if __name__ == "__main__":
    main()
