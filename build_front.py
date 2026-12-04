#!/usr/bin/env python3
"""Render THE DAILY WORLD — Thursday 3 December 2026 — as a 1024x1024
newspaper front page (entry.png).

Design goal: legibility first. The previous version ranked near the bottom
because 41 tiny stories turned into an unreadable wall of text. This version
keeps breadth (36 stories, 5 regions) but spends the pixels on a big masthead,
four large featured headlines, and briefs set as large as the page allows.
A 2x3 AI illustration poster supplies the pictures; all text is drawn here
with DejaVu, so nothing is ever garbled.

Run:  python3 build_front.py   (writes entry.png next to this file)
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

PAPER = (248, 243, 232)
CARD = (255, 253, 246)
INK = (22, 33, 58)
NAVY = (27, 42, 74)
RED = (176, 30, 40)
GOLD = (185, 138, 47)
GREY = (90, 90, 82)
FAINT = (201, 194, 174)
GREEN = (31, 122, 62)
AMBER = (176, 120, 20)

REGION_COLOR = {
    "EU": (27, 68, 140), "ME": (140, 40, 30), "AF": (120, 84, 16),
    "AP": (24, 96, 88), "AM": (88, 44, 120),
}
REGION_NAME = {
    "EU": "EUROPE", "ME": "MIDDLE EAST", "AF": "AFRICA",
    "AP": "ASIA-PACIFIC", "AM": "AMERICAS",
}

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text to at most max_lines lines, trimming the last line with
    an ellipsis if it still overflows."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + " …", font=fnt) > max_w:
            lines[-1] = lines[-1].rsplit(" ", 1)[0]
        lines[-1] += " …"
    return lines

# ---------------------------------------------------------------- data
# 36 stories, 5 regions. Every one was verified against at least two
# outlets on 3 December 2026 (see sources.txt for the full links).
# tag: C = CONFIRMED by the named outlet, R = REPORTED, not confirmed.
FEATURED = [
    ("EU", "KYIV HIT AS 25 KILLED; GERMAN EMBASSY DAMAGED",
     "Russian drones and missiles kill at least 25 across Ukraine; a drone "
     "explodes by the German embassy.",
     "BBC", "C"),
    ("AP", "KIM MEETS XI IN BEIJING — FIRST STATE VISIT IN 44 YEARS",
     "A 21-gun salute, summit and banquet as North Korea's leader makes his "
     "first state visit to China.",
     "Korea JoongAng Daily", "C"),
    ("AM", "BUFFETT DEAD AT 96 — THE ORACLE OF OMAHA IS GONE",
     "Berkshire Hathaway says its chairman emeritus died peacefully on "
     "1 December. Greg Abel runs the company.",
     "Berkshire Hathaway", "C"),
    ("ME", "TANKER HIT IN THE STRAIT OF HORMUZ",
     "UKMTO says the LNG carrier Glasgow was hit leaving the strait; crew "
     "safe. Iran's mine claims are unconfirmed.",
     "gCaptain", "C"),
]

# (region code, headline, source, tag) — one line each in the paper.
BRIEFS = [
    ("EU", "NATO split on downing Russian missiles", "Reuters", "C"),
    ("EU", "Ukraine fires hundreds of drones at Russia", "AFP", "R"),
    ("EU", "Estonia shuts all road crossings with Russia", "BBC", "C"),
    ("EU", "Russian petrol output falls 24% in November", "Reuters", "R"),
    ("EU", "Germany plans €6.7bn space defence package", "Reuters", "R"),
    ("EU", "UK petrol down 16p; migration falls to 77,000", "BBC", "C"),
    ("EU", "EU ban on abusive AI image tools takes effect", "EU", "C"),
    ("EU", "Cyprus judged ready for full Schengen role", "EU", "C"),
    ("ME", "Houthi missile debris hits Riyadh tower; 4 hurt", "SPA", "C"),
    ("ME", "Houthi strike kills 60 Yemeni soldiers in Saudi", "Al Arabiya", "R"),
    ("ME", "Saudi, Qatar seal defence pact", "Reuters", "C"),
    ("ME", "Eisenkot seals coalition deals, nears top job", "Haaretz", "C"),
    ("ME", "Israel razes six West Bank settler outposts", "Reuters", "C"),
    ("ME", "UAE in talks to buy 5 BrahMos missiles for $800m", "Reuters", "R"),
    ("AF", "UAE quits Sudan peace Quartet; Cairo talks open", "Fox News", "C"),
    ("AF", "Senegal asks TikTok to remove migrant-boat clips", "Reuters", "C"),
    ("AF", "Sudan war: 33.7 million people need aid", "UN", "C"),
    ("AF", "16,000 migrants reach the Canary Islands", "EFE", "R"),
    ("AF", "Russia: Ukraine used Albania coast for ship attacks", "Reuters", "R"),
    ("AP", "Japan on alert as China cites 'provocations'", "Reuters", "C"),
    ("AP", "Japan to base hard-to-hit missiles in Hokkaido", "SCMP", "C"),
    ("AP", "Kim tours Tianjin on final day of state visit", "KCNA", "C"),
    ("AP", "Bangladesh PM urges resistance to Awami League", "Dhaka Tribune", "C"),
    ("AP", "India: DRDO gets new chief amid missile delays", "PTI", "C"),
    ("AP", "Pentagon: China tested an orbiting weapon", "AP", "R"),
    ("AM", "Senate passes Epstein files bill unanimously", "NPR", "C"),
    ("AM", "Nvidia chief grilled; lawyer 'contradicted' him", "Reuters", "C"),
    ("AM", "US targets SE Asia scam rings behind $18bn losses", "State Dept", "C"),
    ("AM", "Ecuador's Espinosa quits UN chief race", "UN", "C"),
    ("AM", "Fort Hood shooter files emergency high-court plea", "Reuters", "C"),
    ("AM", "OpenAI reverses Cursor cutoff after SpaceX deal", "The Verge", "R"),
    ("AM", "Judge OKs Epstein estate's $35m settlement", "Reuters", "C"),
]

TIMELINE = [
    ("03:42", "Japan stays alert after China patrols"),
    ("06:40", "Japan to base missiles in Hokkaido"),
    ("06:48", "10 killed in Kyiv daytime drone attack"),
    ("07:00", "Sudan talks open as UAE quits the Quad"),
    ("07:56", "IDF to reopen Negev Route 10 for Hanukkah"),
]

LEGEND = "EU EUROPE  ·  ME MIDDLE EAST  ·  AF AFRICA  ·  AP ASIA-PACIFIC  ·  AM AMERICAS      ✓ CONFIRMED  ·  ? REPORTED"

# ---------------------------------------------------------------- draw
def brief_line(draw, code, headline, source, tag, x, y, col_w):
    """Draw one brief on a single line, shrinking the headline until it
    fits. Returns True if the headline had to be shortened."""
    mark = "✓" if tag == "C" else "?"
    mark_c = GREEN if tag == "C" else AMBER
    for size in (15, 14, 13):
        f_code = font(SANS_B, size)
        f_head = font(SANS, size)
        f_src = font(SANS, size - 2)
        f_mark = font(SANS_B, size)
        parts = [
            (code + "  ", f_code, REGION_COLOR[code]),
            (headline, f_head, INK),
            ("  — " + source + " ", f_src, GREY),
            (mark, f_mark, mark_c),
        ]
        total = sum(draw.textlength(t, font=f) for t, f, _ in parts)
        if total <= col_w:
            break
    else:
        # still too long: trim the headline itself
        f_code = font(SANS_B, 13)
        f_head = font(SANS, 13)
        f_src = font(SANS, 11)
        f_mark = font(SANS_B, 13)
        fixed = draw.textlength(code + "  ", font=f_code) + \
            draw.textlength("  — " + source + " ", font=f_src) + \
            draw.textlength(mark, font=f_mark)
        room = col_w - fixed
        while headline and draw.textlength(headline + "…", font=f_head) > room:
            headline = headline.rsplit(" ", 1)[0]
        headline += "…"
        parts = [
            (code + "  ", f_code, REGION_COLOR[code]),
            (headline, f_head, INK),
            ("  — " + source + " ", f_src, GREY),
            (mark, f_mark, mark_c),
        ]
        total = sum(draw.textlength(t, font=f) for t, f, _ in parts)
        if total > col_w:
            return False
    cx = x
    for text, fnt, color in parts:
        draw.text((cx, y), text, font=fnt, fill=color)
        cx += draw.textlength(text, font=fnt)
    return True


def main():
    poster = Image.open(os.path.join(HERE, "poster.png")).convert("RGB")
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- masthead ----
    y = 26
    title_f = font(SERIF_B, 62)
    d.text((W // 2, y), "THE DAILY WORLD", font=title_f, fill=NAVY, anchor="ma")
    y += 72
    date_f = font(SANS_B, 23)
    d.text((W // 2, y), "THURSDAY  ·  3 DECEMBER 2026", font=date_f,
           fill=RED, anchor="ma")
    y += 34
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=NAVY, width=3)
    d.line([(MARGIN, y + 5), (W - MARGIN, y + 5)], fill=GOLD, width=1)
    y += 12

    # ---- poster band: a horizontal slice of the 2x3 illustration grid ----
    band = poster.crop((0, 120, 1920, 300)).resize((CW, 84), Image.LANCZOS)
    page.paste(band, (MARGIN, y))
    d.rectangle([MARGIN, y, W - MARGIN, y + 84], outline=NAVY, width=2)
    y += 84 + 10

    # ---- featured ----
    sec_f = font(SANS_B, 19)
    d.text((MARGIN, y), "THE DAY'S BIG STORIES", font=sec_f, fill=NAVY)
    d.line([(MARGIN + 268, y + 11), (W - MARGIN, y + 11)], fill=FAINT, width=1)
    y += 28
    card_w, card_h, gap = (CW - 10) // 2, 144, 10
    for i, (code, head, deck, src, tag) in enumerate(FEATURED):
        cx = MARGIN + (i % 2) * (card_w + gap)
        cy = y + (i // 2) * (card_h + gap)
        d.rectangle([cx, cy, cx + card_w, cy + card_h], fill=CARD,
                    outline=NAVY, width=1)
        px = cx + 13
        tag_f = font(SANS_B, 13)
        d.text((px, cy + 9), REGION_NAME[code], font=tag_f,
               fill=REGION_COLOR[code])
        mark = "✓ CONFIRMED" if tag == "C" else "? REPORTED"
        mw = d.textlength(mark, font=tag_f)
        d.text((cx + card_w - 13 - mw, cy + 9), mark, font=tag_f,
               fill=GREEN if tag == "C" else AMBER)
        py = cy + 28
        head_f = font(SANS_B, 25)
        for line in fit_lines(d, head, head_f, card_w - 26, 2):
            d.text((px, py), line, font=head_f, fill=INK)
            py += 28
        py = cy + 88
        deck_f = font(SANS, 15)
        for line in fit_lines(d, deck, deck_f, card_w - 26, 2):
            d.text((px, py), line, font=deck_f, fill=(52, 52, 48))
            py += 18
        src_f = font(SANS, 12)
        d.text((px, cy + card_h - 18), "Source: " + src, font=src_f, fill=GREY)
    y += 2 * card_h + gap + 8

    # ---- briefs ----
    d.text((MARGIN, y), "THE WORLD IN BRIEF", font=sec_f, fill=NAVY)
    leg_f = font(SANS, 12)
    legend = "EU EUROPE · ME MIDDLE EAST · AF AFRICA · AP ASIA-PACIFIC · AM AMERICAS    ✓ CONFIRMED · ? REPORTED"
    lw = d.textlength(legend, font=leg_f)
    d.text((W - MARGIN - lw, y + 3), legend, font=leg_f, fill=GREY)
    y += 28
    col_w = (CW - 24) // 2
    row_h = 19
    for row in range(16):
        by = y + row * row_h
        if (row % 2) == 0:
            d.rectangle([MARGIN, by - 2, W - MARGIN, by + row_h - 2],
                        fill=(242, 236, 220))
        for col in range(2):
            i = row * 2 + col
            code, head, src, tag = BRIEFS[i]
            bx = MARGIN + col * (col_w + 24)
            ok = brief_line(d, code, head, src, tag, bx, by, col_w)
            if not ok:
                print("WARN: brief did not fit:", head)
    y += 16 * row_h + 6

    # ---- UTC timeline ----
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=NAVY, width=2)
    y += 8
    tl_h = font(SANS_B, 14)
    d.text((MARGIN, y), "THURSDAY IN UTC", font=tl_h, fill=NAVY)
    tl_f = font(SANS, 14)
    tl_b = font(SANS_B, 14)
    line1 = TIMELINE[:3]
    line2 = TIMELINE[3:]
    for j, group in enumerate((line1, line2)):
        yy = y + 20 + j * 19
        xx = MARGIN
        for k, (t, txt) in enumerate(group):
            if k:
                d.text((xx, yy), "·", font=tl_f, fill=GREY)
                xx += d.textlength("·   ", font=tl_f)
            d.text((xx, yy), t + "  ", font=tl_b, fill=RED)
            xx += d.textlength(t + "  ", font=tl_b)
            d.text((xx, yy), txt, font=tl_f, fill=INK)
            xx += d.textlength(txt + "   ", font=tl_f)
    y += 20 + 2 * 19 + 6

    # ---- footer ----
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=FAINT, width=1)
    y += 6
    ft_f = font(SANS, 12)
    d.text((MARGIN, y), "Sources: BBC · Reuters · NPR · AP · AFP · Korea JoongAng Daily · "
           "SCMP · UN — full links in sources.txt", font=ft_f, fill=GREY)
    print("final y:", y, "page height:", H, "stories:", len(FEATURED) + len(BRIEFS))

    out = os.path.join(HERE, "entry.png")
    page.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
