#!/usr/bin/env python3
"""Render entry.png for news-image-20261204: one broadsheet page summing up
the world news of Friday 4 December 2026.

Build-time tool only: the submitted program (main.ts) copies the PNG this
script renders. All story text is dated 4 December 2026 and sourced from
the reporting listed in SOURCES.md. Deterministic: same code, same bytes.
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024
MARGIN = 24

PAPER = (248, 245, 236)
INK = (26, 26, 32)
MUTED = (92, 88, 78)
RULE = (60, 58, 50)
ACCENT = (163, 44, 34)
BLUE = (32, 74, 116)
GOLD = (176, 128, 32)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    try:
        return ImageFont.truetype(FONT_DIR + name, size)
    except OSError:
        return ImageFont.load_default()


def serif(size):
    return font("DejaVuSerif-Bold.ttf", size)


def bold(size):
    return font("DejaVuSans-Bold.ttf", size)


def plain(size):
    return font("DejaVuSans.ttf", size)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- stories
# (region, header colour, [stories]) — every story dated 4 Dec 2026 unless
# it carries its own explicit date note. Numbers checked against SOURCES.md.
REGIONS = [
    ("WESTERN EUROPE", (32, 74, 116), [
        "ITALY: a nationwide general strike disrupts transport and public services.",
        "FRANCE: the National Assembly votes 134-0 for a joint committee with Haiti on the 1825 indemnity.",
        "FRANCE: poverty hits a record - 5.6m people, the most in 20 years.",
        "DENMARK signs on to France's nuclear deterrence force.",
        "PARIS: a conference targets Russia's shadow fleet.",
    ]),
    ("EASTERN EUROPE", (112, 52, 44), [
        "KYIV: a day of mourning for 13 civilians killed in Russian strikes on 2-3 Dec; a mall and the National Opera hit.",
        "SAROV: a blast at Russia's main nuclear weapons research centre kills 5; no radiation leak reported.",
        "RUSSIA summons the British and French ambassadors over a call transcript both capitals call fake.",
        "ODESA: Russian drones injure 5, damage food warehouses.",
        "The EU is reported to release nearly 1.8bn euros for Ukraine's defence.",
    ]),
    ("MIDDLE EAST", (146, 104, 30), [
        "ISRAEL: Eisenkot says he will present a new government next week - without Netanyahu.",
        "LEBANON: Hezbollah supporters block Beirut roads in a dispute over a weapons case.",
        "IRAN courts its neighbours as it seeks relief from the US blockade and sanctions.",
    ]),
    ("GULF & IRAN", (150, 74, 30), [
        "HORMUZ: Iran says three more tankers struck mines overnight - claim unverified; Trump backs more strikes.",
        "Four senior Syrian officers, incl. the navy commander, are killed in a Houthi attack at a naval base in Saudi Arabia.",
    ]),
    ("EAST ASIA", (44, 96, 84), [
        "KIM JONG UN wraps up a rare state visit to China, touring its urban development.",
        "SOUTH KOREA: the High Court cuts ex-president Yoon Suk Yeol's sentence from 30 to 23 years in the drone case.",
        "JAPAN: SoftBank swings from +15% to -7% as the OpenAI report lands.",
        "HONG KONG: Abby Choi's ex-husband, his father and his brother are jailed for life for her 2023 murder.",
    ]),
    ("SOUTH ASIA", (84, 96, 44), [
        "INDIA: the RBI lifts its repo rate by 50bp to 6.00%, a bigger hike than forecast; inflation is 6.09%.",
        "INDIA: parliament passes bills expanding the Lok Sabha from 550 to 850 seats.",
        "NEPAL declares thousands missing in the August floods dead, clearing the way for death certificates.",
    ]),
    ("SOUTHEAST ASIA", (44, 116, 96), [
        "PAPUA: the death toll in unrest rises to 62; thousands displaced.",
        "PHILIPPINES: the vice president testifies at her impeachment trial over unexplained wealth.",
        "MYANMAR: hundreds march in Yangon and Mandalay against the ICJ's Rohingya genocide ruling.",
    ]),
    ("AFRICA", (128, 84, 40), [
        "SENEGAL: a boat tragedy kills more than 100 migrants.",
        "CONGO: rebel violence rages on, a year after Trump said he had ended it.",
        "ETHIOPIA: parliament approves changes shifting the country to a presidential system.",
        "SUDAN accuses Ethiopia of backing rebels in Blue Nile.",
    ]),
    ("NORTH AMERICA", (52, 64, 128), [
        "US JOBS: the economy lost 6,000 jobs in November, against forecasts of +90,000; unemployment 4.0%.",
        "US: John Bolton is sentenced to six months in prison over classified documents and fined $2.25m.",
        "US: a storm drenches Southern California, killing at least 3; mud and rescues in Tijuana.",
        "MEXICO: tech exports surge, central bank data show.",
    ]),
    ("LATIN AMERICA", (116, 84, 120), [
        "VENEZUELA: opposition leader Edmundo Gonzalez returns after 27 months in exile in Spain.",
        "CUBA: a small plane drops anti-government leaflets over Havana; jets are scrambled.",
        "CUBA: residents scavenge the sunken ship Halima.",
        "EL SALVADOR: the economy takes off after Bukele's gang crackdown - but many are left behind.",
        "Six Indigenous South Americans who died in a Paris 'human zoo' 134 years ago head home.",
    ]),
    ("MARKETS & ENERGY", (40, 108, 120), [
        "WALL ST: S&P 500 -1.47% to 7,297; Nasdaq -2.37%; Dow -0.77%; about $1trn wiped out.",
        "NVIDIA falls 7.8% after a report that OpenAI's revenue is ~20% below target and its 10-Q filing will be delayed.",
        "ASIA: KOSPI -5.01% to 5,241.55; Nikkei -2.7%.",
        "BITCOIN falls below $50,000, a first in two years.",
        "OIL: the Trump-Putin diesel deal collapses.",
        "The US 10-year Treasury holds near 5.02%; markets price a ~95% chance of a Fed hike on 9 Dec.",
    ]),
    ("SCIENCE, TECH & SPORT", (96, 60, 110), [
        "UN: El Nino is the strongest on record, the WMO says - since records began in 1950.",
        "SYDNEY: its warmest night in almost a decade (25.5C); the city heads for 40C.",
        "KAMCHATKA: Shiveluch volcano erupts, ash 10 km high.",
        "ALASKA: a magnitude 5.4 quake strikes 121 km south of Unalaska.",
        "WOOLWORTHS discloses a breach hitting ~14m customer records; card and bank data not hit.",
    ]),
]

HEADLINES = [
    ("KYIV MOURNS 13",
     "A day of mourning for 13 civilians killed in Russian strikes on 2-3 Dec; a mall and the National Opera hit."),
    ("AI ROUT: NVIDIA -7.8%",
     "OpenAI's revenue is reported ~20% below target; Nvidia falls 7.8%, $330bn wiped; S&P -1.5%, Nasdaq -2.4%."),
    ("PAPUA UNREST KILLS 62",
     "The death toll rises to 62 in unrest in Indonesia's Papua region; thousands displaced."),
]

# Coarse dotted world map: '#' is land. Decorative geography only.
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


def masthead(draw):
    draw.rectangle([0, 0, CANVAS_W, 118], fill=(24, 24, 30))
    title = "THE WORLD IN ONE DAY"
    f = serif(52)
    w = draw.textlength(title, font=f)
    draw.text(((CANVAS_W - w) / 2, 14), title, font=f, fill=(248, 245, 236))
    sub = "FRIDAY 4 DECEMBER 2026  ·  THE DAY'S WORLD NEWS ON ONE PAGE  ·  49 STORIES  ·  12 REGIONS"
    f2 = bold(15)
    w2 = draw.textlength(sub, font=f2)
    draw.text(((CANVAS_W - w2) / 2, 80), sub, font=f2, fill=(214, 178, 106))


def headline_row(draw):
    y0, y1 = 126, 208
    box_w = (CANVAS_W - 2 * MARGIN - 16) // 3
    for i, (head, body) in enumerate(HEADLINES):
        x0 = MARGIN + i * (box_w + 8)
        x1 = x0 + box_w
        draw.rectangle([x0, y0, x1, y1], fill=(255, 253, 247), outline=RULE, width=2)
        draw.rectangle([x0, y0, x1, y0 + 30], fill=ACCENT)
        fh = bold(17)
        hw = draw.textlength(head, font=fh)
        draw.text((x0 + (box_w - hw) / 2, y0 + 5), head, font=fh, fill=WHITE)
        fb = plain(12)
        lines = wrap(draw, body, fb, box_w - 16)
        ly = y0 + 38
        for line in lines[:3]:
            draw.text((x0 + 8, ly), line, font=fb, fill=INK)
            ly += 15


def markets_graphic(draw):
    x0, y0 = MARGIN, 218
    x1 = MARGIN + 560
    draw.text((x0, y0), "FRIDAY'S MARKETS — STOCKS SLIDE AS AI FEARS SPREAD", font=bold(13), fill=INK)
    bars = [("KOSPI", -5.01, ACCENT), ("Nikkei", -2.70, ACCENT),
            ("Nasdaq", -2.37, ACCENT), ("S&P 500", -1.47, ACCENT),
            ("Dow", -0.77, ACCENT), ("Sensex", 0.52, (44, 130, 66))]
    bar_x0 = x0 + 92
    max_w = x1 - bar_x0 - 52
    scale = max_w / 5.01
    fl = bold(11)
    fv = bold(11)
    by = y0 + 22
    for name, val, colour in bars:
        nw = draw.textlength(name, font=fl)
        draw.text((bar_x0 - 6 - nw, by), name, font=fl, fill=INK)
        w = max(2, int(abs(val) * scale))
        draw.rectangle([bar_x0, by, bar_x0 + w, by + 9], fill=colour)
        vlab = "%+.2f%%" % val
        draw.text((bar_x0 + w + 5, by), vlab, font=fv, fill=colour)
        by += 11


def utc_strip(draw):
    x0 = MARGIN + 584
    x1 = CANVAS_W - MARGIN
    y0 = 218
    draw.text((x0, y0), "THE DAY AROUND THE CLOCK (UTC)", font=bold(13), fill=INK)
    sy = y0 + 34
    draw.line([x0 + 4, sy, x1 - 4, sy], fill=RULE, width=2)
    ft = plain(10)
    for hour in range(0, 25, 4):
        tx = x0 + 4 + (x1 - x0 - 8) * hour / 24
        draw.line([tx, sy - 4, tx, sy + 4], fill=RULE, width=2)
        lab = "%02d" % hour
        draw.text((tx - draw.textlength(lab, font=ft) / 2, sy + 7), lab, font=ft, fill=MUTED)
    # (hour, label, row) — rows stagger so neighbouring labels never collide
    events = [(6.5, "KOSPI closes -5.01%", 0), (8.63, "Woolworths breach", 1),
              (13.5, "US jobs: -6,000", 0), (19.55, "Bolton sentenced", 1)]
    fe = plain(10)
    for hour, lab, row in events:
        tx = x0 + 4 + (x1 - x0 - 8) * hour / 24
        draw.ellipse([tx - 3, sy - 3, tx + 3, sy + 3], fill=ACCENT)
        ly = sy + 20 + row * 14
        lw = draw.textlength(lab, font=fe)
        draw.text((min(max(tx - lw / 2, x0), x1 - lw), ly), lab, font=fe, fill=INK)


def world_map(draw):
    x0, y0 = MARGIN, 308
    x1, y1 = CANVAS_W - MARGIN, 408
    draw.rectangle([x0, y0, x1, y1], fill=(238, 240, 238), outline=RULE, width=1)
    cols = max(len(r) for r in MAP_ROWS)
    rows = len(MAP_ROWS)
    pitch_x = (x1 - x0 - 16) / cols
    pitch_y = (y1 - y0 - 16) / rows
    for r, row in enumerate(MAP_ROWS):
        for c, ch in enumerate(row):
            if ch == "#":
                cx = x0 + 8 + c * pitch_x
                cy = y0 + 8 + r * pitch_y
                draw.ellipse([cx, cy, cx + 4.4, cy + 4.4], fill=(70, 96, 74))
    caption = "WHERE IT HAPPENED — 12 REGIONS, ONE DAY"
    draw.rectangle([x0 + 6, y1 - 24, x0 + 12 + draw.textlength(caption, font=bold(12)), y1 - 2],
                   fill=(238, 240, 238))
    draw.text((x0 + 10, y1 - 22), caption,
              font=bold(12), fill=INK)


def region_grid(draw):
    cols = 3
    rows = 4
    gx, gy = 8, 8
    grid_y0 = 418
    grid_y1 = 946
    box_w = (CANVAS_W - 2 * MARGIN - (cols - 1) * gx) // cols
    box_h = (grid_y1 - grid_y0 - (rows - 1) * gy) // rows
    fh = bold(12)
    fs = plain(10)
    for idx, (name, colour, stories) in enumerate(REGIONS):
        cx = idx % cols
        cy = idx // cols
        x0 = MARGIN + cx * (box_w + gx)
        y0 = grid_y0 + cy * (box_h + gy)
        x1 = x0 + box_w
        y1 = y0 + box_h
        draw.rectangle([x0, y0, x1, y1], fill=(255, 253, 247), outline=RULE, width=1)
        draw.rectangle([x0, y0, x1, y0 + 19], fill=colour)
        draw.text((x0 + 7, y0 + 3), name, font=fh, fill=WHITE)
        ly = y0 + 21
        for story in stories:
            lines = wrap(draw, story, fs, box_w - 14)
            for line in lines[:3]:
                if ly > y1 - 6:
                    break
                draw.text((x0 + 7, ly), line, font=fs, fill=INK)
                ly += 11
            ly += 1


def footer(draw):
    y0 = 954
    draw.line([MARGIN, y0, CANVAS_W - MARGIN, y0], fill=RULE, width=2)
    f1 = bold(13)
    line1 = "DATE CHECK: FRIDAY 4 DECEMBER 2026 — every story above happened or was first reported on 4 Dec 2026,"
    line2 = "except where a story carries its own date (Kyiv strikes 2-3 Dec; Papua toll to 4 Dec; OpenAI revenue is a Nov run-rate)."
    draw.text((MARGIN, y0 + 8), line1, font=f1, fill=INK)
    draw.text((MARGIN, y0 + 26), line2, font=f1, fill=INK)
    draw.text((MARGIN, y0 + 46),
              "Sources: Reuters, AP, Yonhap, BleepingComputer, Woolworths Group, WSJ, Semafor, WMO — see SOURCES.md in the repository.",
              font=plain(11), fill=MUTED)


def render(path):
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw)
    headline_row(draw)
    markets_graphic(draw)
    utc_strip(draw)
    world_map(draw)
    region_grid(draw)
    footer(draw)
    img.save(path, format="PNG", optimize=True)
    return path


if __name__ == "__main__":
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    render(os.path.join(here, "entry.png"))
    print("wrote entry.png")
