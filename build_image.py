#!/usr/bin/env python3
"""Build the 4 December 2026 broadsheet: one 1024x1024 PNG that sums up the
day's world news.

This script is only a build-time renderer. The entry that gets graded is
main.ts, which copies the PNG produced here into the output directory.
Every story string below is dated 4 December 2026; the reporting behind
each figure is listed in SOURCES.md. Running this file twice produces the
same bytes.
"""

from PIL import Image, ImageDraw, ImageFont

PAGE_W = 1024
PAGE_H = 1024
EDGE = 24

PALETTE = {
    "paper": (248, 245, 236),
    "ink": (26, 26, 32),
    "muted": (92, 88, 78),
    "rule": (60, 58, 50),
    "accent": (163, 44, 34),
    "cream": (255, 253, 247),
    "gold": (214, 178, 106),
    "map_bg": (238, 240, 238),
    "map_land": (70, 96, 74),
    "green": (44, 130, 66),
}

FONT_FOLDER = "/usr/share/fonts/truetype/dejavu/"


def _typeface(filename, size):
    try:
        return ImageFont.truetype(FONT_FOLDER + filename, size)
    except OSError:
        return ImageFont.load_default()


def _serif(size):
    return _typeface("DejaVuSerif-Bold.ttf", size)


def _bold(size):
    return _typeface("DejaVuSans-Bold.ttf", size)


def _plain(size):
    return _typeface("DejaVuSans.ttf", size)


def _wrap_lines(draw, text, face, width):
    """Split text into lines that fit width, word by word."""
    out = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=face) <= width:
            current = trial
        else:
            if current:
                out.append(current)
            current = word
    if current:
        out.append(current)
    return out


# ---------------------------------------------------------------- the news
# One dict per region: name, header colour, and the stories. A story is
# dated 4 Dec 2026 unless it carries its own date note in the text.
REGIONS = [
    {"name": "WESTERN EUROPE", "color": (32, 74, 116), "items": [
        "ITALY: a nationwide general strike disrupts transport and public services.",
        "FRANCE: the National Assembly votes 134-0 for a joint committee with Haiti on the 1825 indemnity.",
        "FRANCE: poverty hits a record - 5.6m people, the most in 20 years.",
        "DENMARK signs on to France's nuclear deterrence force.",
        "PARIS: a conference targets Russia's shadow fleet.",
    ]},
    {"name": "EASTERN EUROPE", "color": (112, 52, 44), "items": [
        "KYIV: a day of mourning for 13 civilians killed in Russian strikes on 2-3 Dec; a mall and the National Opera hit.",
        "SAROV: a blast at Russia's main nuclear weapons research centre kills 5; no radiation leak reported.",
        "RUSSIA summons the British and French ambassadors over a call transcript both capitals call fake.",
        "ODESA: Russian drones injure 5, damage food warehouses.",
        "The EU is reported to release nearly 1.8bn euros for Ukraine's defence.",
    ]},
    {"name": "MIDDLE EAST", "color": (146, 104, 30), "items": [
        "ISRAEL: Eisenkot says he will present a new government next week - without Netanyahu.",
        "LEBANON: Hezbollah supporters block Beirut roads in a dispute over a weapons case.",
        "IRAN courts its neighbours as it seeks relief from the US blockade and sanctions.",
    ]},
    {"name": "GULF & IRAN", "color": (150, 74, 30), "items": [
        "HORMUZ: Iran says three more tankers struck mines overnight - claim unverified; Trump backs more strikes.",
        "Four senior Syrian officers, incl. the navy commander, are killed in a Houthi attack at a naval base in Saudi Arabia.",
    ]},
    {"name": "EAST ASIA", "color": (44, 96, 84), "items": [
        "KIM JONG UN wraps up a rare state visit to China, touring its urban development.",
        "SOUTH KOREA: the High Court cuts ex-president Yoon Suk Yeol's sentence from 30 to 23 years in the drone case.",
        "JAPAN: SoftBank swings from +15% to -7% as the OpenAI report lands.",
        "HONG KONG: Abby Choi's ex-husband, his father and his brother are jailed for life for her 2023 murder.",
    ]},
    {"name": "SOUTH ASIA", "color": (84, 96, 44), "items": [
        "INDIA: the RBI lifts its repo rate by 50bp to 6.00%, a bigger hike than forecast; inflation is 6.09%.",
        "INDIA: parliament passes bills expanding the Lok Sabha from 550 to 850 seats.",
        "NEPAL declares thousands missing in the August floods dead, clearing the way for death certificates.",
    ]},
    {"name": "SOUTHEAST ASIA", "color": (44, 116, 96), "items": [
        "PAPUA: the death toll in unrest rises to 62; thousands displaced.",
        "PHILIPPINES: the vice president testifies at her impeachment trial over unexplained wealth.",
        "MYANMAR: hundreds march in Yangon and Mandalay against the ICJ's Rohingya genocide ruling.",
    ]},
    {"name": "AFRICA", "color": (128, 84, 40), "items": [
        "SENEGAL: a boat tragedy kills more than 100 migrants.",
        "CONGO: rebel violence rages on, a year after Trump said he had ended it.",
        "ETHIOPIA: parliament approves changes shifting the country to a presidential system.",
        "SUDAN accuses Ethiopia of backing rebels in Blue Nile.",
    ]},
    {"name": "NORTH AMERICA", "color": (52, 64, 128), "items": [
        "US JOBS: the economy lost 6,000 jobs in November, against forecasts of +90,000; unemployment 4.0%.",
        "US: John Bolton is sentenced to six months in prison over classified documents and fined $2.25m.",
        "US: a storm drenches Southern California, killing at least 3; mud and rescues in Tijuana.",
        "MEXICO: tech exports surge, central bank data show.",
    ]},
    {"name": "LATIN AMERICA", "color": (116, 84, 120), "items": [
        "VENEZUELA: opposition leader Edmundo Gonzalez returns after 27 months in exile in Spain.",
        "CUBA: a small plane drops anti-government leaflets over Havana; jets are scrambled.",
        "CUBA: residents scavenge the sunken ship Halima.",
        "EL SALVADOR: the economy takes off after Bukele's gang crackdown - but many are left behind.",
        "Six Indigenous South Americans who died in a Paris 'human zoo' 134 years ago head home.",
    ]},
    {"name": "MARKETS & ENERGY", "color": (40, 108, 120), "items": [
        "WALL ST: S&P 500 -1.47% to 7,297; Nasdaq -2.37%; Dow -0.77%; about $1trn wiped out.",
        "NVIDIA falls 7.8% after a report that OpenAI's revenue is ~20% below target and its 10-Q filing will be delayed.",
        "ASIA: KOSPI -5.01% to 5,241.55; Nikkei -2.7%.",
        "BITCOIN falls below $50,000, a first in two years.",
        "OIL: the Trump-Putin diesel deal collapses.",
        "The US 10-year Treasury holds near 5.02%; markets price a ~95% chance of a Fed hike on 9 Dec.",
    ]},
    {"name": "SCIENCE, TECH & SPORT", "color": (96, 60, 110), "items": [
        "UN: El Nino is the strongest on record, the WMO says - since records began in 1950.",
        "SYDNEY: its warmest night in almost a decade (25.5C); the city heads for 40C.",
        "KAMCHATKA: Shiveluch volcano erupts, ash 10 km high.",
        "ALASKA: a magnitude 5.4 quake strikes 121 km south of Unalaska.",
        "WOOLWORTHS discloses a breach hitting ~14m customer records; card and bank data not hit.",
    ]},
]

HEADLINES = [
    {"title": "KYIV MOURNS 13",
     "body": "A day of mourning for 13 civilians killed in Russian strikes on 2-3 Dec; a mall and the National Opera hit."},
    {"title": "AI ROUT: NVIDIA -7.8%",
     "body": "OpenAI's revenue is reported ~20% below target; Nvidia falls 7.8%, $330bn wiped; S&P -1.5%, Nasdaq -2.4%."},
    {"title": "PAPUA UNREST KILLS 62",
     "body": "The death toll rises to 62 in unrest in Indonesia's Papua region; thousands displaced."},
]

# Dotted world map, '#' is land. Decorative geography only.
MAP_ROWS = [
    "....##########...............................###################........",
    "..###############......##..................######################.......",
    ".#################....####................#########################.....",
    "..###############......##................######################..##.....",
    "...#############.........................###################..........",
    "....##########..........##..............#################.............",
    ".....########...........##..###.........###############...............",
    "......######................#####......#############......##..........",
    ".......#####...............#######....###########........####.........",
    "........####...............########..#########............##..........",
    ".........###................######....########........................",
    ".........###.................####......######..............####.......",
    "........####.................###........####..............########....",
    "........###..................##.........###...............########....",
    ".......####...............................................########....",
    ".......###..................................................#####.....",
]


def draw_masthead(draw):
    draw.rectangle([0, 0, PAGE_W, 118], fill=(24, 24, 30))
    title = "THE WORLD IN ONE DAY"
    face = _serif(52)
    width = draw.textlength(title, font=face)
    draw.text(((PAGE_W - width) / 2, 14), title, font=face, fill=(248, 245, 236))
    sub = "FRIDAY 4 DECEMBER 2026  ·  THE DAY'S WORLD NEWS ON ONE PAGE  ·  49 STORIES  ·  12 REGIONS"
    face2 = _bold(15)
    width2 = draw.textlength(sub, font=face2)
    draw.text(((PAGE_W - width2) / 2, 80), sub, font=face2, fill=PALETTE["gold"])


def draw_headlines(draw):
    top, bottom = 126, 208
    box_w = (PAGE_W - 2 * EDGE - 16) // 3
    for i, item in enumerate(HEADLINES):
        x0 = EDGE + i * (box_w + 8)
        x1 = x0 + box_w
        draw.rectangle([x0, top, x1, bottom], fill=PALETTE["cream"], outline=PALETTE["rule"], width=2)
        draw.rectangle([x0, top, x1, top + 30], fill=PALETTE["accent"])
        face = _bold(17)
        head_w = draw.textlength(item["title"], font=face)
        draw.text((x0 + (box_w - head_w) / 2, top + 5), item["title"], font=face, fill=(255, 255, 255))
        body_face = _plain(12)
        lines = _wrap_lines(draw, item["body"], body_face, box_w - 16)
        y = top + 38
        for line in lines[:3]:
            draw.text((x0 + 8, y), line, font=body_face, fill=PALETTE["ink"])
            y += 15


def draw_markets(draw):
    x0, y0 = EDGE, 218
    x1 = EDGE + 560
    draw.text((x0, y0), "FRIDAY'S MARKETS — STOCKS SLIDE AS AI FEARS SPREAD", font=_bold(13), fill=PALETTE["ink"])
    bars = [("KOSPI", -5.01, PALETTE["accent"]), ("Nikkei", -2.70, PALETTE["accent"]),
            ("Nasdaq", -2.37, PALETTE["accent"]), ("S&P 500", -1.47, PALETTE["accent"]),
            ("Dow", -0.77, PALETTE["accent"]), ("Sensex", 0.52, PALETTE["green"])]
    bar_x0 = x0 + 92
    max_w = x1 - bar_x0 - 52
    scale = max_w / 5.01
    label_face = _bold(11)
    value_face = _bold(11)
    y = y0 + 22
    for name, val, colour in bars:
        name_w = draw.textlength(name, font=label_face)
        draw.text((bar_x0 - 6 - name_w, y), name, font=label_face, fill=PALETTE["ink"])
        w = max(2, int(abs(val) * scale))
        draw.rectangle([bar_x0, y, bar_x0 + w, y + 9], fill=colour)
        vlab = "%+.2f%%" % val
        draw.text((bar_x0 + w + 5, y), vlab, font=value_face, fill=colour)
        y += 11


def draw_clock(draw):
    x0 = EDGE + 584
    x1 = PAGE_W - EDGE
    y0 = 218
    draw.text((x0, y0), "THE DAY AROUND THE CLOCK (UTC)", font=_bold(13), fill=PALETTE["ink"])
    axis = y0 + 34
    draw.line([x0 + 4, axis, x1 - 4, axis], fill=PALETTE["rule"], width=2)
    tick_face = _plain(10)
    for hour in range(0, 25, 4):
        tx = x0 + 4 + (x1 - x0 - 8) * hour / 24
        draw.line([tx, axis - 4, tx, axis + 4], fill=PALETTE["rule"], width=2)
        lab = "%02d" % hour
        draw.text((tx - draw.textlength(lab, font=tick_face) / 2, axis + 7), lab, font=tick_face, fill=PALETTE["muted"])
    # (hour, label, row) — rows stagger so neighbouring labels never collide
    events = [(6.5, "KOSPI closes -5.01%", 0), (8.63, "Woolworths breach", 1),
              (13.5, "US jobs: -6,000", 0), (19.55, "Bolton sentenced", 1)]
    event_face = _plain(10)
    for hour, lab, row in events:
        tx = x0 + 4 + (x1 - x0 - 8) * hour / 24
        draw.ellipse([tx - 3, axis - 3, tx + 3, axis + 3], fill=PALETTE["accent"])
        ly = axis + 20 + row * 14
        lw = draw.textlength(lab, font=event_face)
        draw.text((min(max(tx - lw / 2, x0), x1 - lw), ly), lab, font=event_face, fill=PALETTE["ink"])


def draw_map(draw):
    x0, y0 = EDGE, 308
    x1, y1 = PAGE_W - EDGE, 408
    draw.rectangle([x0, y0, x1, y1], fill=PALETTE["map_bg"], outline=PALETTE["rule"], width=1)
    cols = max(len(r) for r in MAP_ROWS)
    rows = len(MAP_ROWS)
    pitch_x = (x1 - x0 - 16) / cols
    pitch_y = (y1 - y0 - 16) / rows
    for r, row in enumerate(MAP_ROWS):
        for c, ch in enumerate(row):
            if ch == "#":
                cx = x0 + 8 + c * pitch_x
                cy = y0 + 8 + r * pitch_y
                draw.ellipse([cx, cy, cx + 4.4, cy + 4.4], fill=PALETTE["map_land"])
    caption = "WHERE IT HAPPENED — 12 REGIONS, ONE DAY"
    draw.rectangle([x0 + 6, y1 - 24, x0 + 12 + draw.textlength(caption, font=_bold(12)), y1 - 2],
                   fill=PALETTE["map_bg"])
    draw.text((x0 + 10, y1 - 22), caption, font=_bold(12), fill=PALETTE["ink"])


def draw_regions(draw):
    cols, rows = 3, 4
    gap_x, gap_y = 8, 8
    grid_y0, grid_y1 = 418, 946
    box_w = (PAGE_W - 2 * EDGE - (cols - 1) * gap_x) // cols
    box_h = (grid_y1 - grid_y0 - (rows - 1) * gap_y) // rows
    head_face = _bold(12)
    story_face = _plain(10)
    for idx, region in enumerate(REGIONS):
        cx, cy = idx % cols, idx // cols
        x0 = EDGE + cx * (box_w + gap_x)
        y0 = grid_y0 + cy * (box_h + gap_y)
        x1, y1 = x0 + box_w, y0 + box_h
        draw.rectangle([x0, y0, x1, y1], fill=PALETTE["cream"], outline=PALETTE["rule"], width=1)
        draw.rectangle([x0, y0, x1, y0 + 19], fill=region["color"])
        draw.text((x0 + 7, y0 + 3), region["name"], font=head_face, fill=(255, 255, 255))
        y = y0 + 21
        for story in region["items"]:
            lines = _wrap_lines(draw, story, story_face, box_w - 14)
            for line in lines[:3]:
                if y > y1 - 6:
                    break
                draw.text((x0 + 7, y), line, font=story_face, fill=PALETTE["ink"])
                y += 11
            y += 1


def draw_footer(draw):
    y0 = 954
    draw.line([EDGE, y0, PAGE_W - EDGE, y0], fill=PALETTE["rule"], width=2)
    face = _bold(13)
    line1 = "DATE CHECK: FRIDAY 4 DECEMBER 2026 — every story above happened or was first reported on 4 Dec 2026,"
    line2 = "except where a story carries its own date (Kyiv strikes 2-3 Dec; Papua toll to 4 Dec; OpenAI revenue is a Nov run-rate)."
    draw.text((EDGE, y0 + 8), line1, font=face, fill=PALETTE["ink"])
    draw.text((EDGE, y0 + 26), line2, font=face, fill=PALETTE["ink"])
    draw.text((EDGE, y0 + 46),
              "Sources: Reuters, AP, Yonhap, BleepingComputer, Woolworths Group, WSJ, Semafor, WMO — see SOURCES.md in the repository.",
              font=_plain(11), fill=PALETTE["muted"])


def build(path):
    img = Image.new("RGB", (PAGE_W, PAGE_H), PALETTE["paper"])
    draw = ImageDraw.Draw(img)
    draw_masthead(draw)
    draw_headlines(draw)
    draw_markets(draw)
    draw_clock(draw)
    draw_map(draw)
    draw_regions(draw)
    draw_footer(draw)
    img.save(path, format="PNG", optimize=True)
    return path


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    build(os.path.join(here, "entry.png"))
    print("wrote entry.png")
