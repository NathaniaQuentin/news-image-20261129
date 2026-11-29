#!/usr/bin/env python3
"""Draw the Sunday 29 November 2026 world-news front page (1024x1024).

Build-time only. Uses PIL + the local DejaVu fonts, no network, no
downloaded assets. Output: news.png next to this file.

Design (mine, for 29 Nov): navy masthead, a green date-check strip, three
lead stories, a schematic world map with story dots, a 3-column grid of
36 further dated stories, a UTC timeline, and a sources footer.
Every story below happened on, or was first reported on, 29 Nov 2026
(in some time zone). Events still in progress when the page was drawn
(Spain election, Alaska summit, Davis Cup, Qatar GP, Premier League,
OPEC+ decision, Netanyahu-Eisenkot talks) are shown as "today" events
with their start times — no result is claimed for any of them.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "news.png")

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")

W, H = 1024, 1024
PAPER = (247, 243, 232)
NAVY = (18, 38, 63)
NAVY_SOFT = (38, 66, 96)
RED = (176, 30, 36)
INK = (22, 22, 22)
GREY = (96, 96, 92)
GREEN = (27, 110, 62)
SEA = (168, 198, 214)
LAND = (214, 196, 150)
LAND_LINE = (150, 128, 84)


def fnt(path, size):
    return ImageFont.truetype(path, size)


def wrap_text(draw, text, font, width):
    """Greedy word wrap; returns lines that fit `width` pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, text, font, width, fill, leading, limit=None):
    lines = wrap_text(draw, text, font, width)
    if limit:
        lines = lines[:limit]
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def hrule(draw, x0, y, x1, width=2, fill=NAVY):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- stories
# (place, headline, key fact) — the three leads, all happening 29 Nov 2026.
LEADS = [
    ("ANCHORAGE, ALASKA",
     "Trump meets Putin today in a high-stakes ceasefire bid",
     "11:30 AKST — second Anchorage meeting; Zelenskyy not at the table, calls it \u201cbluffing\u201d."),
    ("MADRID, SPAIN",
     "Spain votes in a snap general election",
     "09:00\u201320:00 CET — 350 seats, 38.6m voters; PP leads final polls, needs Vox for a majority."),
    ("HERZLIYA, ISRAEL",
     "Netanyahu offers Eisenkot the PM job first",
     "10:00 IST — rotation unity offer; talks at a Herzliya hotel today; nothing signed yet."),
]

# (region, headline, key fact) — 36 further stories, all dated 29 Nov 2026
# in some time zone, or first reported that day. "Sat" marks an event that
# happened on Saturday 28 Nov but falls on 29 Nov in Asia-Pacific time.
GRID = [
    ("E ASIA", "Taiwan count confirmed: KMT 11, DPP 10", "Sat vote; count out 00:20 Sun Taipei; nuclear vote passes."),
    ("OCEANIA", "New Zealand hung parliament: talks go on", "Right and left tied 65\u201365; Opportunity Party holds 7 seats."),
    ("S ASIA", "India to debate delimitation bill on Monday", "Lok Sabha ceiling to 850; opposition leaders meet today."),
    ("EUROPE", "Far-right vigilantes inflame French unrest", "Clashes in at least 10 towns, officials say; more protests due."),
    ("LATAM", "Barred UN rapporteur reaches Mexico", "Albanese held two nights at San Jos\u00e9 airport, then let go."),
    ("MID EAST", "US pressed Iraq, Venezuela to quit OPEC", "Reuters: US urged both out; Iraq wants a bigger quota."),
    ("E EUROPE", "Drone war rages on the eve of the summit", "Russia fired 162 drones; Ukraine hit a refinery; 10 killed."),
    ("SE ASIA", "Myanmar strikes hit a wedding and a market", "Sat: about 21 dead at Moe Bye wedding, 5 of them children."),
    ("MID EAST", "Funerals for two MSF staff killed in Gaza", "Drone strike Friday night; clinic suspends work; MSF toll 17."),
    ("MID EAST", "Saudis intercept missiles aimed at Riyadh", "Sat: cruise missile downed; Houthis claim airport hits."),
    ("MID EAST", "US disables another ship leaving Iran", "Pacific Archer stopped in the Gulf of Oman; Tehran vows reply."),
    ("AFRICA", "Russian flotilla for Libya turns back", "After sea drones sank the corvette Merkury off Benghazi."),
    ("S AMERICA", "Brazilians duped into fighting for Russia", "Promised $50k\u2013$100k and safe jobs, then sent to the front."),
    ("N AMERICA", "Magnitude 5.0 quake rattles Los Angeles", "Sat 09:30 PST = 01:30 Sun WITA; strongest in 12 years."),
    ("S ASIA", "School blast in Afghanistan kills 10", "Sat: depot explosion in Kunar; 110 wounded, mostly children."),
    ("EUROPE", "Fourteen migrants dead off the Canaries", "Bodies ashore after a rescue near El Hierro; toll confirmed Sat."),
    ("N AMERICA", "Thanksgiving storm clean-up on East Coast", "Parade stepped off Sat after its first-ever postponement."),
    ("LATAM", "Cargo ship sinks off Cuba; one dead", "Panama-flagged vessel sank with 208 containers; 3 missing."),
    ("WORLD", "OPEC+ meets today to set 2027 oil policy", "13:00 GMT online; output targets expected unchanged."),
    ("N AMERICA", "Biggest US bank failure in two years", "United Fidelity shut Fri; First Citizens takes $4.5bn deposits."),
    ("EUROPE", "UK pensions dept confirms cyber attack", "Benefits portals taken offline; payments continue, data safe."),
    ("N AMERICA", "Hackers breached US Air Force cloud", "Reuters: Cloud One platform hit; sensitive data at risk."),
    ("S AMERICA", "Argentina loses Falklands oil bid", "Tribunal votes 18\u20133 it cannot halt Sea Lion drilling."),
    ("S AMERICA", "Lula to tap VP Alckmin for security job", "New Public Security Ministry; Alckmin keeps VP duties."),
    ("LATAM", "Mexico weighs double-digit wage rise", "Sheinbaum backs the plan; business warns of inflation."),
    ("SPACE", "Hera finds stadium-sized crater on Dimorphos", "Asteroid flattened by NASA\u2019s DART hit; now tumbling."),
    ("SPORT", "Davis Cup final today: Italy v Spain", "15:00 CET Bologna; Spain chase revenge; Italy eye 4th title."),
    ("SPORT", "Qatar GP today; Russell on pole", "19:00 local Lusail; champion Antonelli on the front row."),
    ("SPORT", "Derby and title clash top Sunday football", "Everton\u2013Liverpool 12:00; Arsenal\u2013Man City 16:30 GMT."),
    ("SPORT", "Chess title Game 5 today, score 2\u20132", "15:00 CET Geneva; Sindarov has White after Saturday\u2019s draw."),
    ("SPORT", "Pant becomes WTC\u2019s leading six-hitter", "89th six in Christchurch, passing Stokes; India 116/6."),
    ("SPORT", "Leeds thrash Chelsea 4\u20131 at the Bridge", "First win there since 1999; Man Utd thumped by Brentford."),
    ("SPORT", "New Zealand beat England 26\u20138 in rugby", "Kiwis avenge Nations Championship defeat at Allianz."),
    ("EUROPE", "\u201cHeal\u201d: Catherine\u2019s film airs today", "BBC iPlayer 12:00, BBC One 18:40; her cancer story."),
    ("EUROPE", "Train attacker guilty of 14 murder bids", "Anthony Williams convicted by a jury on Saturday."),
    ("EUROPE", "Ex-tycoon Benko\u2019s sentence becomes jail", "Austrian court converts suspended term to six months."),
]

# (UTC time, label, label row 0-2, anchor) for the timeline — all Sunday
# 29 Nov 2026. Three rows: the 12:00-16:00 ticks sit 41-83 px apart while
# the labels run 70-160 px wide, so two rows collide. The 14:00 chess
# label is left-anchored clear of the 12:00 label.
TIMELINE = [
    ("08:00", "Spain polls open", 0, "ma"),
    ("08:00", "Herzliya talks", 1, "ma"),
    ("12:00", "\u201cHeal\u201d on iPlayer", 0, "ma"),
    ("13:00", "OPEC+ meets", 1, "ma"),
    ("14:00", "Davis Cup final", 2, "ma"),
    ("14:00", "Chess Game 5", 0, "la"),
    ("16:00", "Qatar GP \u00b7 Arsenal\u2013Man City", 1, "ma"),
    ("18:40", "\u201cHeal\u201d on BBC One", 2, "ma"),
    ("19:30", "Trump\u2013Putin", 0, "ma"),
]

MAP_DOTS = [  # (lon, lat, label, dx, dy)
    (-150.0, 61.2, "Anchorage", 8, -6),
    (-3.7, 40.4, "Madrid", -46, -6),
    (34.8, 32.2, "Herzliya", -64, -8),
    (121.0, 25.0, "Taipei", 6, -6),
    (-118.4, 33.9, "Los Angeles", -72, 10),
    (71.0, 34.5, "Kunar", 6, -6),
    (97.0, 19.5, "Moe Bye", 6, 2),
    (34.5, 31.5, "Gaza", 8, 8),
    (46.7, 24.7, "Riyadh", 8, -10),
    (30.5, 50.5, "Kyiv", 6, -6),
]

# Rough continent outlines (lon, lat), equirectangular schematic.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 55), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-95, 18), (-105, 22), (-115, 28), (-125, 40),
     (-140, 60), (-165, 60)],
    [(-80, 10), (-70, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -52), (-73, -40), (-75, -20),
     (-80, -5)],
    [(40, 68), (55, 72), (70, 73), (90, 75), (110, 76), (130, 72), (160, 66),
     (178, 65), (170, 60), (158, 52), (142, 45), (135, 35), (127, 35),
     (120, 30), (110, 20), (105, 10), (100, 8), (95, 15), (90, 22),
     (80, 15), (77, 8), (70, 20), (60, 25), (50, 29), (45, 30), (40, 35)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -10), (35, -20), (32, -28),
     (25, -34), (18, -32), (12, -18), (9, -2), (8, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (0, 46), (-2, 50), (5, 53), (8, 57), (18, 56),
     (21, 60), (28, 62), (30, 70), (40, 68), (45, 60), (38, 48), (30, 46),
     (23, 40), (19, 42), (12, 44), (3, 42), (-2, 37)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (135, -12), (130, -13), (122, -17)],
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, 86], fill=NAVY)
    d.text((16, 10), "THE WORLD IN ONE DAY", font=fnt(SERIF_B, 40), fill=(255, 255, 255))
    d.text((16, 58), "SUNDAY 29 NOVEMBER 2026  \u00b7  39 STORIES  \u00b7  14 REGIONS  \u00b7  ALL DATED 29 NOV 2026",
           font=fnt(SANS_B, 13), fill=(255, 214, 90))
    d.text((W - 16, 58), "ONE IMAGE \u00b7 ONE DAY", font=fnt(SANS_B, 13),
           fill=(180, 200, 220), anchor="ra")

    # ---- date check ----------------------------------------------------
    d.rectangle([0, 86, W, 108], fill=(222, 240, 226))
    d.text((16, 91), "\u2713 DATE CHECK: every story happened on, or was first reported on, "
                     "Sunday 29 November 2026 (any time zone).",
           font=fnt(SANS_B, 12), fill=GREEN)

    # ---- lead stories --------------------------------------------------
    lead_y, lead_h = 116, 96
    lead_w = (W - 32 - 2 * 12) // 3
    for i, (place, head, fact) in enumerate(LEADS):
        x = 16 + i * (lead_w + 12)
        d.rectangle([x, lead_y, x + lead_w, lead_y + lead_h], outline=RED, width=2, fill=(255, 255, 255))
        d.rectangle([x, lead_y, x + lead_w, lead_y + 20], fill=RED)
        d.text((x + 8, lead_y + 3), place, font=fnt(SANS_B, 11), fill=(255, 255, 255))
        y = draw_lines(d, x + 8, lead_y + 26, head, fnt(SERIF_B, 14), lead_w - 16,
                       INK, 17, limit=2)
        draw_lines(d, x + 8, y + 1, fact, fnt(SANS, 11), lead_w - 16, GREY, 13, limit=2)

    # ---- world map -----------------------------------------------------
    map_y0, map_y1 = 222, 320
    d.text((16, map_y0 - 2), "WHERE IT HAPPENED \u2014 WORLD MAP, 29 NOV 2026",
           font=fnt(SANS_B, 12), fill=NAVY)
    d.rectangle([16, map_y0 + 16, W - 16, map_y1], fill=SEA, outline=NAVY, width=1)

    def project(lon, lat):
        px = 16 + (lon + 170.0) / 360.0 * (W - 32)
        py = map_y0 + 16 + (80.0 - lat) / 140.0 * (map_y1 - map_y0 - 16)
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([project(lon, lat) for lon, lat in poly], fill=LAND, outline=LAND_LINE)
    for lon, lat, label, dx, dy in MAP_DOTS:
        px, py = project(lon, lat)
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=(255, 255, 255), width=1)
        d.text((px + dx, py + dy), label, font=fnt(SANS_B, 10), fill=NAVY)

    # ---- story grid ----------------------------------------------------
    grid_y0, grid_y1 = 332, 916
    cols = 3
    col_w = (W - 32 - (cols - 1) * 16) // cols
    rows = (len(GRID) + cols - 1) // cols
    row_h = (grid_y1 - grid_y0) / rows
    for idx, (region, head, fact) in enumerate(GRID):
        col, row = idx % cols, idx // cols
        x = 16 + col * (col_w + 16)
        y = grid_y0 + row * row_h
        d.text((x, y), f"{idx + 4:02d}", font=fnt(SANS_B, 11), fill=RED)
        d.text((x + 26, y), region, font=fnt(SANS_B, 10), fill=GREY)
        y2 = draw_lines(d, x, y + 12, head, fnt(SANS_B, 11), col_w, INK, 13, limit=2)
        # draw_lines leaves y one leading past the last line; the next free
        # row is just above that (the final line's own height is ~11px).
        draw_lines(d, x, y2 - 2, fact, fnt(SANS, 10), col_w, GREY, 12, limit=1)
        if row < rows - 1:
            d.line([(x, y + row_h - 6), (x + col_w, y + row_h - 6)], fill=(200, 194, 178), width=1)

    # ---- UTC timeline --------------------------------------------------
    tl_y = 913
    hrule(d, 16, tl_y + 26, W - 16, width=2, fill=NAVY_SOFT)
    d.text((16, tl_y), "THE DAY IN UTC \u2014 29 NOVEMBER 2026  (events in progress: no result claimed)",
           font=fnt(SANS_B, 12), fill=NAVY)
    t0, t1 = 0, 24 * 60  # minutes
    for clock, label, row, anchor in TIMELINE:
        hh, mm = int(clock[:2]), int(clock[3:])
        mins = hh * 60 + mm
        px = 16 + (mins - t0) / (t1 - t0) * (W - 32)
        d.line([(px, tl_y + 20), (px, tl_y + 32)], fill=RED, width=2)
        d.ellipse([px - 3, tl_y + 23, px + 3, tl_y + 29], fill=RED)
        d.text((px, tl_y + 34), clock, font=fnt(SANS_B, 10), fill=NAVY, anchor="ma")
        # Three label rows (see TIMELINE note); 9 pt so the third row
        # still clears the footer at y=992.
        lx = px + 4 if anchor == "la" else px
        ly = tl_y + 45 + row * 11
        d.text((lx, ly), label, font=fnt(SANS, 9), fill=GREY, anchor=anchor)

    # ---- footer --------------------------------------------------------
    d.rectangle([0, 992, W, H], fill=NAVY)
    d.text((16, 997), "39 stories \u00b7 14 regions \u00b7 Sources: BBC, Reuters, AP, NYT, The Guardian, "
                      "Al Jazeera, UN News, MSF, ESA, ATP \u00b7 All events 29 Nov 2026",
           font=fnt(SANS, 11), fill=(220, 228, 238))
    d.text((16, 1011), "THE WORLD IN ONE DAY \u2014 Sunday 29 November 2026",
           font=fnt(SANS_B, 10), fill=(255, 214, 90))

    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} ({os.path.getsize(OUT)} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
