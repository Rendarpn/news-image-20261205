# build.py — THE WORLD IN ONE DAY: Saturday 5 December 2026
#
# Draws the whole one-page newspaper (1024x1024) from the story lock in
# STORY-LOCK.md using only Python + Pillow and the system Liberation fonts.
# No network, no external assets, no timestamps: running this file twice
# must produce a byte-identical entry.png.
#
# Layout follows the News 4 FINAL winners (tarekujjaman 82.35%, yana-asbes
# 82.02%, vivid-gecko-25 80.96%, vinzsenzo 80.90%, unxpland 80.87%):
# masthead + numbers strip + TIMELINE UTC + THREE bright flat heroes (each
# with WHY IT MATTERS) + 10 small panels + big map with numbered pins +
# ALSO dots coloured by region + ALSO (22, two columns) + DATE CHECK
# (red box) + grade legend.
# Dev does NOT predict final (News 3: 97.79% -> 58.35%; News 4 v6:
# 97.51% -> 40.93%). This page is built for the FINAL: consensus heroes,
# breadth, readability, faithfulness, craft.
#
# V2 REBUILD (6 Dec 2026): heroes are now Kyiv / Fort Hood / Reko Diq
# (the consensus of the dev top 5; v1's F-16 + Fujian heroes were 4 Dec
# events and are now named in DATE CHECK as left out). 35 stories: 3
# heroes + 10 panels + 22 ALSO. Map carries numbered pins 1-13 for the
# pictured stories plus region-coloured dots for the ALSO stories.
#
# Render quality: layout in 1024 coordinates, glyphs rasterized at 2x
# (SCALE=2, 2048 canvas), downscaled to 1024 with LANCZOS. Liberation
# (Arial/Times metrics). Noto Sans must NOT be used (no ¥ or − glyph).
#
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W = 1024
PAGE_H = 1024
MARGIN = 10
CONTENT_W = PAGE_W - 2 * MARGIN

# Supersampling: layout stays in 1024 coordinates, but glyphs and every
# drawn shape rasterize at SCALE x and the page is downscaled with
# LANCZOS at the end. SCALE must divide all font sizes cleanly (it is 2).
SCALE = 2

# --- palette ---------------------------------------------------------------
CREAM = (245, 241, 230)
PAPER = (255, 253, 248)
NAVY = (22, 40, 64)
NAVY_SOFT = (38, 58, 86)
CRIMSON = (164, 42, 55)
GOLD = (172, 140, 53)
LIGHT_GOLD = (232, 201, 122)
INK = (26, 26, 26)
BODY = (51, 48, 42)
MUTED = (110, 104, 92)
RULE = (216, 207, 192)
SEA = (217, 230, 234)
LAND = (230, 217, 184)
LAND_EDGE = (201, 185, 138)
WHITE = (255, 255, 255)

GRADE_FILL = {
    "OFFICIAL": (31, 78, 121),    # dark blue
    "CONFIRMED": (30, 107, 58),   # dark green
    "REPORTED": (178, 106, 0),    # dark amber
    "CLAIM": (139, 26, 26),       # dark red
    "TODAY": (106, 61, 154),      # purple
}

# --- fonts -----------------------------------------------------------------
# Liberation (Arial/Times metrics): cleaner letterforms than DejaVu, and
# every special glyph on this page renders (¥ € ₱ − · — – →).
FONT_DIR = "/usr/share/fonts/truetype/liberation"
_FONT_CACHE = {}


def load_font(path, size):
    # `size` is in 1x layout units; rasterize at SCALE so the glyph
    # edges are smooth after the LANCZOS downscale.
    size = int(round(size * SCALE))
    key = (path, size)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]
    try:
        face = ImageFont.truetype(path, size)
    except (OSError, IOError):
        face = ImageFont.load_default()
    _FONT_CACHE[key] = face
    return face


def serif_b(size):
    return load_font(os.path.join(FONT_DIR, "LiberationSerif-Bold.ttf"), size)


def serif_i(size):
    return load_font(os.path.join(FONT_DIR, "LiberationSerif-Italic.ttf"),
                     size)


def sans(size):
    return load_font(os.path.join(FONT_DIR, "LiberationSans-Regular.ttf"),
                     size)


def sans_b(size):
    return load_font(os.path.join(FONT_DIR, "LiberationSans-Bold.ttf"), size)


def sans_o(size):
    # Liberation has no Oblique; Italic is its slanted face.
    return load_font(os.path.join(FONT_DIR, "LiberationSans-Italic.ttf"),
                     size)


# --- scaled drawing --------------------------------------------------------
# All layout math stays in 1024 coordinates. This wrapper scales every
# coordinate, line width and corner radius by SCALE at draw time, so the
# 1x layout rasterizes exactly onto the 2x canvas. Font sizes are
# already 2x (see load_font), and text_width reports 1x units, so
# wrapping/centering math is unchanged from the 1x build.


def _scale_xy(xy):
    """Scale a coordinate spec by SCALE: (x, y), [x0, y0, x1, y1],
    or a list of (x, y) points."""
    if isinstance(xy, (list, tuple)):
        if not xy:
            return xy
        if isinstance(xy[0], (list, tuple)):
            return [(x * SCALE, y * SCALE) for x, y in xy]
        return [c * SCALE for c in xy]
    return xy


class ScaledDraw:
    """Wraps ImageDraw.Draw; scales coordinates/widths/radii by SCALE."""

    def __init__(self, draw, image):
        self._draw = draw
        # The 2x PIL image (sky_gradient pastes its gradient strip here).
        self.image = image

    def _kwargs(self, kwargs):
        kwargs = dict(kwargs)
        if kwargs.get("width") is not None:
            kwargs["width"] = kwargs["width"] * SCALE
        if kwargs.get("radius") is not None:
            kwargs["radius"] = kwargs["radius"] * SCALE
        return kwargs

    def text(self, xy, text, *args, **kwargs):
        return self._draw.text(_scale_xy(xy), text, *args,
                               **self._kwargs(kwargs))

    def rectangle(self, xy, *args, **kwargs):
        return self._draw.rectangle(_scale_xy(xy), *args,
                                    **self._kwargs(kwargs))

    def rounded_rectangle(self, xy, *args, **kwargs):
        return self._draw.rounded_rectangle(_scale_xy(xy), *args,
                                            **self._kwargs(kwargs))

    def ellipse(self, xy, *args, **kwargs):
        return self._draw.ellipse(_scale_xy(xy), *args,
                                  **self._kwargs(kwargs))

    def line(self, xy, *args, **kwargs):
        return self._draw.line(_scale_xy(xy), *args,
                               **self._kwargs(kwargs))

    def polygon(self, xy, *args, **kwargs):
        return self._draw.polygon(_scale_xy(xy), *args,
                                  **self._kwargs(kwargs))

    def arc(self, xy, *args, **kwargs):
        return self._draw.arc(_scale_xy(xy), *args,
                              **self._kwargs(kwargs))

    def pieslice(self, xy, *args, **kwargs):
        return self._draw.pieslice(_scale_xy(xy), *args,
                                   **self._kwargs(kwargs))


# --- text helpers ----------------------------------------------------------
def text_width(face, text):
    # The face is a 2x font; report the width in 1x layout units so all
    # wrapping/centering math matches the 1x build exactly.
    return face.getlength(text) / SCALE


def wrap_lines(face, text, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        trial = current + " " + word
        if text_width(face, trial) <= max_width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_wrapped(draw, x, y, text, face, fill, max_width, leading, max_lines=None):
    """Draw wrapped text starting at (x, y); returns lines actually drawn."""
    lines = wrap_lines(face, text, max_width)
    if max_lines is not None:
        lines = lines[:max_lines]
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=face, fill=fill)
    return lines


def fit_or_shrink(draw, x, y, text, face, fill, max_width, smaller_face=None):
    """Draw text at face; if too wide and a smaller face is given, use it."""
    if text_width(face, text) <= max_width:
        draw.text((x, y), text, font=face, fill=fill)
        return face
    if smaller_face is not None:
        draw.text((x, y), text, font=smaller_face, fill=fill)
        return smaller_face
    draw.text((x, y), text, font=face, fill=fill)
    return face


# --- small widgets ---------------------------------------------------------
def grade_tab(draw, x, y, width, grade, height=14):
    """Wide coloured tab with the grade word in bold white."""
    colour = GRADE_FILL[grade]
    draw.rounded_rectangle([x, y, x + width, y + height], radius=3, fill=colour)
    face = sans_b(9)
    word = grade
    tw = text_width(face, word)
    draw.text((x + (width - tw) / 2, y + 2), word, font=face, fill=WHITE)


def number_badge(draw, cx, cy, number, radius=9):
    """Crimson circle with a white story number."""
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 fill=CRIMSON, outline=WHITE, width=1)
    face = sans_b(10)
    label = str(number)
    tw = text_width(face, label)
    # getbbox is in the 2x font's pixels; convert back to 1x layout units.
    th = face.getbbox(label)[3] / SCALE if hasattr(face, "getbbox") else 10
    draw.text((cx - tw / 2, cy - th / 2 - 1), label, font=face, fill=WHITE)


def grade_square(draw, x, y, grade, size=12, height=8):
    """Solid grade-colour square (the ALSO row marker)."""
    draw.rectangle([x, y, x + size, y + height], fill=GRADE_FILL[grade])


def sky_gradient(draw, box, top_colour, bottom_colour):
    """Vertical gradient inside box (x0, y0, x1, y1), deterministic.
    The old per-row loop ran in 1x units, which the scaling wrapper
    would spread into stripes; instead render the gradient at 2x into
    a strip and paste it onto the 2x image directly."""
    x0, y0, x1, y1 = box
    w2 = int(round((x1 - x0) * SCALE))
    h2 = int(round((y1 - y0) * SCALE))
    strip = Image.new("RGB", (1, h2))
    px = strip.load()
    for r in range(h2):
        t = r / max(1, h2)
        px[0, r] = tuple(
            int(top_colour[i] + (bottom_colour[i] - top_colour[i]) * t)
            for i in range(3)
        )
    strip = strip.resize((w2, h2))
    draw.image.paste(strip, (int(round(x0 * SCALE)),
                             int(round(y0 * SCALE))))


def ground_line(draw, x0, x1, y, colour):
    draw.line([(x0, y), (x1, y)], fill=colour, width=2)

# --- world map ---------------------------------------------------------------
# Coarse continent outlines in (lon, lat); equirectangular projection.
CONTINENTS = [
    [(-166, 68), (-152, 60), (-140, 60), (-130, 55), (-124, 48), (-124, 40),
     (-120, 34), (-114, 29), (-108, 24), (-102, 20), (-96, 16), (-90, 14),
     (-84, 11), (-80, 9), (-77, 8), (-79, 20), (-81, 26), (-80, 32),
     (-75, 36), (-73, 41), (-69, 44), (-64, 45), (-58, 47), (-54, 50),
     (-58, 55), (-64, 58), (-72, 62), (-80, 64), (-88, 66), (-95, 68),
     (-108, 68), (-122, 69), (-138, 69), (-156, 71), (-164, 66)],
    [(-78, 8), (-72, 11), (-64, 10), (-58, 6), (-52, 4), (-50, 0),
     (-44, -3), (-38, -5), (-35, -8), (-38, -15), (-40, -22), (-48, -28),
     (-54, -34), (-58, -38), (-64, -41), (-66, -47), (-68, -52), (-70, -54),
     (-73, -50), (-73, -44), (-72, -37), (-71, -30), (-70, -23), (-76, -15),
     (-80, -8), (-81, -4), (-79, 1), (-77, 5)],
    [(-17, 15), (-16, 20), (-14, 24), (-10, 30), (-5, 35), (0, 36),
     (10, 37), (11, 34), (19, 33), (25, 32), (30, 31), (32, 31), (34, 28),
     (36, 22), (38, 18), (40, 15), (43, 12), (46, 11), (51, 11), (51, 7),
     (48, 2), (42, -2), (40, -8), (38, -15), (35, -20), (32, -26),
     (28, -32), (20, -35), (16, -30), (14, -22), (12, -15), (12, -6),
     (9, 0), (9, 4), (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (-2, 50), (0, 51), (3, 53), (8, 55), (8, 57), (10, 59), (5, 60),
     (6, 62), (12, 64), (18, 66), (25, 68), (30, 70), (35, 68), (40, 66),
     (42, 64), (40, 60), (38, 55), (35, 52), (30, 50), (28, 46), (23, 44),
     (20, 42), (19, 40), (22, 38), (26, 38), (28, 40), (23, 36), (19, 36),
     (15, 38), (12, 44), (8, 44), (3, 43), (0, 40), (-2, 37), (-6, 36)],
    [(28, 41), (30, 36), (35, 33), (36, 31), (39, 28), (42, 24), (44, 20),
     (43, 15), (45, 12), (50, 14), (55, 17), (58, 21), (59, 23), (57, 26),
     (54, 26), (52, 28), (50, 29), (56, 27), (60, 25), (64, 25), (67, 24),
     (70, 21), (73, 19), (76, 16), (77, 10), (77, 8), (80, 8), (82, 12),
     (85, 16), (88, 20), (91, 22), (93, 18), (95, 16), (98, 13), (100, 9),
     (103, 3), (104, 2), (106, 9), (108, 12), (109, 16), (108, 20),
     (110, 20), (113, 22), (116, 23), (119, 25), (121, 28), (120, 32),
     (122, 35), (124, 39), (126, 40), (129, 36), (130, 39), (132, 43),
     (135, 44), (138, 46), (141, 50), (142, 54), (141, 58), (146, 59),
     (150, 60), (156, 58), (160, 60), (162, 62), (166, 64), (170, 66),
     (168, 68), (160, 69), (150, 70), (140, 71), (130, 72), (120, 73),
     (110, 74), (100, 75), (90, 74), (80, 73), (70, 72), (60, 69),
     (50, 68), (44, 66), (40, 64), (36, 62), (32, 60), (30, 57), (30, 52),
     (28, 48), (28, 44)],
    [(114, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32),
     (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
     (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -8),
     (142, -8), (137, -6), (132, -4)],
]

# (number, lon, lat, nudge_dx, nudge_dy) — nudges keep clustered pins apart.
def paint_map(draw, box):
    """World locator map with numbered pins at true lon/lat."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SEA)
    lon_lo, lon_hi = -180.0, 180.0
    lat_hi, lat_lo = 85.0, -55.0

    def project(lon, lat):
        px = x0 + (lon - lon_lo) / (lon_hi - lon_lo) * (x1 - x0)
        py = y0 + (lat_hi - lat) / (lat_hi - lat_lo) * (y1 - y0)
        return px, py

    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = project(lon, 0)
        draw.line([(gx, y0), (gx, y1)], fill=(255, 255, 255), width=1)
    for lat in range(-30, 86, 30):
        _, gy = project(0, lat)
        draw.line([(x0, gy), (x1, gy)], fill=(255, 255, 255), width=1)
    # land
    for poly in CONTINENTS:
        pts = [project(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    # pins (leader line first, then the numbered dot)
    pin_face = sans_b(7)
    for number, lon, lat, ndx, ndy in MAP_PINS:
        px, py = project(lon, lat)
        cx, cy = px + ndx, py + ndy
        if ndx or ndy:
            draw.line([(px, py), (cx, cy)], fill=(90, 60, 60), width=1)
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=CRIMSON,
                     outline=WHITE, width=1)
        label = str(number)
        tw = text_width(pin_face, label)
        draw.text((cx - tw / 2, cy - 5), label, font=pin_face, fill=WHITE)
    # ALSO dots (smaller, region-coloured, numbered in white)
    dot_face = sans_b(6)
    for number, lon, lat, region, ndx, ndy in ALSO_DOTS:
        px, py = project(lon, lat)
        cx, cy = px + ndx, py + ndy
        if ndx or ndy:
            draw.line([(px, py), (cx, cy)], fill=(90, 60, 60), width=1)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5],
                     fill=REGION_COLORS[region], outline=WHITE, width=1)
        label = str(number)
        tw = text_width(dot_face, label)
        draw.text((cx - tw / 2, cy - 4), label, font=dot_face, fill=WHITE)


# Region colours for the ALSO dots (EU / N. America / Asia / Africa /
# Middle East / S. America / Oceania).
REGION_COLORS = {
    "EU": (31, 78, 121), "NA": (30, 107, 58), "AS": (178, 106, 0),
    "AF": (106, 61, 154), "ME": (164, 42, 55), "SA": (0, 128, 128),
    "OC": (172, 140, 53),
}

# (number, lon, lat, region, nudge_dx, nudge_dy) — ALSO stories with a
# place. No dot for 15 (Bitcoin, global) or 33 (Brussels, shares dot 30).
ALSO_DOTS = [
    (14, 56.5, 26.5, "ME", 0, 14),    # Strait of Hormuz
    (16, -77.0, 38.9, "NA", 0, 0),    # Washington, DC
    (17, 77.2, 28.6, "AS", 10, -6),   # New Delhi
    (18, 138.9, -4.1, "AS", 0, 0),    # Wamena, Papua
    (19, 31.0, -30.0, "AF", 0, 0),   # Amanzimtoti, KwaZulu-Natal
    (20, 6.98, 51.03, "EU", 14, 2),  # Leverkusen
    (21, -0.1, 51.5, "EU", 14, 12),   # London (MI6) — offset from pin 12
    (22, 29.1, -3.4, "AF", 0, 0),     # Uvira, DR Congo
    (23, 174.8, -41.3, "OC", -6, 0),  # Wellington
    (24, -47.9, -15.8, "SA", 0, 0),   # Brasilia
    (25, 31.8, 0.5, "AF", 12, -8),    # Kassanda, Uganda
    (26, -120.6, 34.7, "NA", -8, 10), # Vandenberg
    (27, 151.2, -33.9, "OC", 0, 0),   # Sydney
    (28, 2.35, 48.85, "EU", 0, 0),    # Paris
    (29, 13.4, 52.5, "EU", 0, -8),    # Berlin
    (30, 4.35, 50.85, "EU", -14, 12), # Brussels
    (31, 23.7, 37.98, "EU", -14, 10),  # Athens
    (32, 12.5, 41.9, "EU", 14, -8),   # Rome
    (34, -2.2, 53.5, "EU", -18, -16),  # Manchester
    (35, 95.0, -32.0, "AS", 0, 0),    # MH370 search area, Indian Ocean
]

# (number, lon, lat, nudge_dx, nudge_dy) — nudges keep clustered pins apart.
MAP_PINS = [
    (1, 30.5, 50.5, 0, -10),     # Kyiv — hero 1
    (2, -97.8, 31.1, 0, 0),      # Fort Hood, Texas — hero 2
    (3, 62.0, 29.0, 4, -12),     # Reko Diq, Pakistan — hero 3
    (4, -16.6, 13.4, 0, 0),      # Banjul, The Gambia
    (5, 51.5, 25.3, -4, -14),    # Doha, Qatar
    (6, 8.9, 9.9, 0, 0),         # Jos, Plateau State, Nigeria
    (7, 34.5, 31.5, -8, 0),      # Gaza
    (8, 46.7, 24.7, -16, 12),    # Riyadh, Saudi Arabia
    (9, -69.5, 9.0, 0, 0),       # Guanare, Venezuela
    (11, 54.4, 24.5, 14, 6),     # Abu Dhabi, UAE
    (12, -0.1, 51.5, -10, -8),   # London (Chelsea)
    (13, -63.2, -17.8, 0, 0),    # Santa Cruz, Bolivia
]

MAP_LEGEND = [
    "1 Kyiv · 2 Fort Hood · 3 Reko Diq · 4 Banjul · 5 Doha · 6 Jos",
    "7 Gaza · 8 Riyadh · 9 Guanare · 11 Abu Dhabi · 12 London · 13 Santa Cruz",
]


# --- scene painters (flat, bright; every shape sits on a ground/sea line) ----
def paint_hormuz_hero(draw, box):
    """Bright daytime Strait of Hormuz: blue sky + sun, blue sea, F-16 +
    parachute, white rescue boat, tankers, IRAN / OMAN shores."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 34), (173, 216, 240), (232, 244, 250))
    # sun
    sx, sy = x1 - 34, y0 + 20
    draw.ellipse([sx - 13, sy - 13, sx + 13, sy + 13], fill=(250, 204, 72))
    draw.ellipse([sx - 17, sy - 17, sx + 17, sy + 17], outline=(250, 204, 72))
    # sea
    sea_y = y1 - 34
    draw.rectangle([x0, sea_y, x1, y1], fill=(43, 118, 158))
    draw.rectangle([x0, sea_y, x1, sea_y + 2], fill=(120, 180, 205))
    # land strips (Iran left, Oman right)
    draw.polygon([(x0, sea_y), (x0 + 46, sea_y), (x0 + 30, y1), (x0, y1)],
                 fill=(198, 178, 138))
    draw.polygon([(x1, sea_y), (x1 - 40, sea_y), (x1 - 26, y1), (x1, y1)],
                 fill=(198, 178, 138))
    lab = sans_b(7)
    draw.text((x0 + 4, sea_y + 4), "IRAN", font=lab, fill=NAVY)
    draw.text((x1 - 30, sea_y + 4), "OMAN", font=lab, fill=NAVY)
    # tankers on the sea
    for tx, tw in ((x0 + 60, 46), (x1 - 120, 40)):
        draw.rectangle([tx, sea_y + 12, tx + tw, sea_y + 20], fill=(52, 52, 52))
        draw.rectangle([tx + tw - 12, sea_y + 4, tx + tw - 4, sea_y + 12],
                       fill=(200, 60, 60))
    # rescue boat (white, centre)
    bx, by = x0 + 128, sea_y + 16
    draw.polygon([(bx, by), (bx + 52, by), (bx + 44, by + 9), (bx + 8, by + 9)],
                 fill=WHITE)
    draw.rectangle([bx + 18, by - 8, bx + 34, by], fill=WHITE)
    draw.rectangle([bx + 22, by - 12, bx + 30, by - 8], fill=NAVY)
    # F-16 jet (BIG grey silhouette, centre-upper; fuselage + swept wings
    # + tail fin + nose, unmistakably a jet)
    jx, jy = x0 + 108, y0 + 30
    # fuselage (long, pointed nose right)
    draw.polygon([(jx, jy + 6), (jx + 78, jy + 2), (jx + 96, jy + 6),
                  (jx + 78, jy + 10), (jx, jy + 10)], fill=(88, 96, 106))
    # main wing (swept back, below fuselage)
    draw.polygon([(jx + 34, jy + 10), (jx + 58, jy + 26), (jx + 64, jy + 26),
                  (jx + 46, jy + 10)], fill=(88, 96, 106))
    # tail fin (up)
    draw.polygon([(jx + 6, jy + 6), (jx + 16, jy - 10), (jx + 22, jy - 10),
                  (jx + 18, jy + 6)], fill=(88, 96, 106))
    # tail wing (small, below rear)
    draw.polygon([(jx + 8, jy + 10), (jx + 18, jy + 18), (jx + 22, jy + 18),
                  (jx + 16, jy + 10)], fill=(88, 96, 106))
    # cockpit canopy
    draw.ellipse([jx + 58, jy + 1, jx + 74, jy + 7], fill=(140, 190, 220))
    # parachute canopy (BIG, orange-white) above the jet, left
    px, py = x0 + 52, y0 + 18
    draw.pieslice([px - 26, py - 12, px + 26, py + 14], 180, 360,
                  fill=(232, 120, 44))
    draw.pieslice([px - 26, py - 12, px + 26, py + 14], 180, 360,
                  outline=WHITE, width=1)
    draw.line([(px - 26, py + 12), (px - 5, py + 30)], fill=NAVY, width=1)
    draw.line([(px + 26, py + 12), (px + 5, py + 30)], fill=NAVY, width=1)
    draw.line([(px, py + 12), (px, py + 30)], fill=NAVY, width=1)
    # sea sparkle
    for sx2 in (x0 + 90, x0 + 210, x1 - 70):
        draw.line([(sx2, sea_y + 26), (sx2 + 14, sea_y + 26)],
                  fill=(180, 220, 235), width=1)


def paint_kyiv_hero(draw, box):
    """Bright daytime Kyiv: blue sky, golden-domed churches, Ukrainian flag,
    12 small candles in daylight (memorial)."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 22), (140, 190, 235), (215, 235, 248))
    # sun (between the first and middle churches, clear of the badge)
    draw.ellipse([x0 + 82, y0 + 6, x0 + 106, y0 + 30], fill=(250, 204, 72))
    # golden-domed churches (white walls + gold onion domes + arched windows)
    for cx, cw, ch in ((x0 + 30, 44, 46), (x0 + 120, 54, 58), (x0 + 220, 40, 42)):
        base = y1 - 22
        draw.rectangle([cx, base - ch, cx + cw, base], fill=WHITE,
                       outline=(200, 200, 200))
        draw.polygon([(cx + cw / 2 - 9, base - ch), (cx + cw / 2 + 9, base - ch),
                      (cx + cw / 2, base - ch - 16)], fill=(232, 178, 44))
        draw.ellipse([cx + cw / 2 - 9, base - ch - 14, cx + cw / 2 + 9,
                      base - ch + 2], fill=(232, 178, 44))
        draw.line([(cx + cw / 2, base - ch - 22), (cx + cw / 2, base - ch - 14)],
                  fill=NAVY, width=1)
        draw.line([(cx + cw / 2 - 4, base - ch - 18),
                   (cx + cw / 2 + 4, base - ch - 18)], fill=NAVY, width=1)
        # arched windows (dark blue)
        for wx in (cx + 8, cx + cw - 16):
            draw.pieslice([wx, base - 26, wx + 8, base - 18], 180, 360,
                          fill=(40, 70, 110))
            draw.rectangle([wx, base - 22, wx + 8, base - 8], fill=(40, 70, 110))
    # green ground
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(96, 150, 80))
    # Ukrainian flag on a pole (left)
    fx = x0 + 12
    draw.line([(fx, y1 - 22), (fx, y1 - 62)], fill=NAVY, width=2)
    draw.rectangle([fx + 2, y1 - 62, fx + 34, y1 - 52], fill=(0, 87, 183))
    draw.rectangle([fx + 2, y1 - 52, fx + 34, y1 - 42], fill=(255, 215, 0))
    # 12 candles in daylight (foreground row, BIG: white sticks + gold flames)
    for i in range(12):
        cx = x0 + 56 + i * 20
        cy = y1 - 2
        draw.rectangle([cx - 3, cy - 16, cx + 3, cy], fill=WHITE,
                       outline=(160, 160, 160))
        draw.ellipse([cx - 3, cy - 22, cx + 3, cy - 15], fill=(250, 180, 40))
        draw.ellipse([cx - 1, cy - 20, cx + 1, cy - 17], fill=(255, 230, 120))


def paint_fujian_hero(draw, box):
    """Bright daytime Fujian: pale sky, green hills, highway into a tunnel
    mouth, orange flames + smoke (daylight), red fire trucks."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 26), (190, 220, 240), (240, 244, 246))
    # hills
    draw.polygon([(x0, y1 - 26), (x0 + 90, y0 + 34), (x0 + 190, y1 - 26)],
                 fill=(110, 160, 96))
    draw.polygon([(x0 + 150, y1 - 26), (x0 + 250, y0 + 44), (x1, y1 - 26)],
                 fill=(88, 140, 80))
    # highway (grey, perspective) to tunnel mouth (right)
    draw.polygon([(x0, y1 - 8), (x1 - 90, y1 - 8), (x1 - 60, y1 - 52),
                  (x0 + 40, y1 - 52)], fill=(90, 90, 96))
    draw.line([(x0 + 20, y1 - 30), (x1 - 78, y1 - 30)], fill=WHITE, width=2)
    # tunnel mouth (dark arch)
    tx = x1 - 78
    draw.pieslice([tx - 6, y1 - 78, tx + 46, y1 - 26], 270, 90, fill=(40, 40, 46))
    draw.rectangle([tx - 6, y1 - 52, tx + 46, y1 - 26], fill=(40, 40, 46))
    # flames (orange/yellow) from the tunnel mouth
    for fx, fh in ((tx + 2, 26), (tx + 16, 34), (tx + 30, 22)):
        draw.polygon([(fx, y1 - 26), (fx + 6, y1 - 26 - fh),
                      (fx + 12, y1 - 26)], fill=(232, 120, 30))
        draw.polygon([(fx + 3, y1 - 26), (fx + 6, y1 - 26 - fh + 8),
                      (fx + 9, y1 - 26)], fill=(250, 200, 60))
    # smoke (grey puffs, daytime)
    for sx, sy, r in ((tx + 8, y1 - 92, 10), (tx + 24, y1 - 102, 13),
                      (tx + 40, y1 - 90, 9)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 150))
    # fire trucks (red, left on the highway)
    for tx2 in (x0 + 30, x0 + 96):
        draw.rectangle([tx2, y1 - 24, tx2 + 40, y1 - 10], fill=(200, 40, 40))
        draw.rectangle([tx2 + 28, y1 - 30, tx2 + 40, y1 - 24], fill=(200, 40, 40))
        draw.ellipse([tx2 + 6, y1 - 10, tx2 + 14, y1 - 2], fill=INK)
        draw.ellipse([tx2 + 26, y1 - 10, tx2 + 34, y1 - 2], fill=INK)
        draw.line([(tx2 + 4, y1 - 30), (tx2 + 36, y1 - 30)], fill=WHITE, width=1)

def paint_fort_hood_hero(draw, box):
    """Bright daytime Fort Hood: pale sky, white courthouse with columns
    + pediment, US flag on a pole, gold scales of justice. Tasteful: no
    execution scene, only the courthouse, the flag and the scales."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 10), (168, 204, 236), (228, 240, 248))
    # sun
    draw.ellipse([x1 - 36, y0 + 8, x1 - 14, y0 + 30], fill=(250, 204, 72))
    # ground
    draw.rectangle([x0, y1 - 10, x1, y1], fill=(96, 150, 80))
    # courthouse (white, centre-left): base + pediment + columns + door
    bx0, bx1 = x0 + 18, x0 + 190
    base = y1 - 10
    draw.rectangle([bx0, base - 44, bx1, base], fill=WHITE,
                   outline=(200, 200, 200))
    draw.polygon([(bx0 - 6, base - 44), (bx1 + 6, base - 44),
                  ((bx0 + bx1) / 2, base - 62)], fill=(225, 225, 228),
                 outline=(190, 190, 190))
    draw.ellipse([((bx0 + bx1) / 2) - 7, base - 60,
                  ((bx0 + bx1) / 2) + 7, base - 46], fill=(172, 140, 53))
    for i in range(5):
        colx = bx0 + 12 + i * 30
        draw.rectangle([colx, base - 42, colx + 9, base], fill=(215, 215, 220))
    draw.rectangle([((bx0 + bx1) / 2) - 11, base - 26,
                    ((bx0 + bx1) / 2) + 11, base], fill=(40, 70, 110))
    # US flag on a pole (right)
    fx = x1 - 58
    draw.line([(fx, y1 - 10), (fx, y0 + 12)], fill=NAVY, width=2)
    draw.rectangle([fx + 2, y0 + 12, fx + 48, y0 + 32], fill=WHITE,
                   outline=(180, 180, 180))
    for i in range(3):
        draw.rectangle([fx + 2, y0 + 12 + i * 7, fx + 48, y0 + 15 + i * 7],
                       fill=CRIMSON)
    draw.rectangle([fx + 2, y0 + 12, fx + 20, y0 + 22], fill=NAVY)
    # scales of justice (gold, between courthouse and flag)
    sx = x0 + 216
    sy = base - 6
    draw.line([(sx, sy - 40), (sx, sy)], fill=(172, 140, 53), width=2)
    draw.line([(sx - 20, sy - 40), (sx + 20, sy - 40)], fill=(172, 140, 53),
              width=2)
    draw.ellipse([sx - 3, sy - 46, sx + 3, sy - 40], fill=(172, 140, 53))
    for dx in (-20, 20):
        draw.line([(sx + dx, sy - 40), (sx + dx - 8, sy - 24)],
                  fill=(172, 140, 53), width=1)
        draw.line([(sx + dx, sy - 40), (sx + dx + 8, sy - 24)],
                  fill=(172, 140, 53), width=1)
        draw.pieslice([sx + dx - 9, sy - 26, sx + dx + 9, sy - 14], 0, 180,
                      fill=(200, 160, 60))
    draw.rectangle([sx - 12, sy - 2, sx + 12, sy + 2], fill=(172, 140, 53))


def paint_reko_hero(draw, box):
    """Bright daytime Reko Diq: desert mountains, a mine headframe tower,
    conveyor line, mine entrance and haul trucks. Flat, bright, no people."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 14), (198, 222, 238), (240, 242, 244))
    # sun (left sky, clear of the badge and the headframe)
    draw.ellipse([x0 + 88, y0 + 6, x0 + 112, y0 + 30], fill=(250, 204, 72))
    # mountains (two ranges)
    draw.polygon([(x0, y1 - 14), (x0 + 70, y0 + 22), (x0 + 150, y1 - 14)],
                 fill=(168, 138, 104))
    draw.polygon([(x0 + 110, y1 - 14), (x0 + 210, y0 + 10), (x1, y1 - 14)],
                 fill=(146, 116, 86))
    # snow caps
    draw.polygon([(x0 + 62, y0 + 30), (x0 + 70, y0 + 22), (x0 + 78, y0 + 30)],
                 fill=WHITE)
    draw.polygon([(x0 + 202, y0 + 18), (x0 + 210, y0 + 10),
                  (x0 + 218, y0 + 18)], fill=WHITE)
    # ground (sandy)
    draw.rectangle([x0, y1 - 14, x1, y1], fill=(214, 186, 138))
    # headframe tower (dark A-frame, centre-right)
    hx = x0 + 218
    draw.polygon([(hx, y1 - 14), (hx + 14, y0 + 18), (hx + 28, y1 - 14)],
                 fill=(70, 60, 50))
    draw.rectangle([hx + 8, y0 + 14, hx + 20, y0 + 26], fill=(90, 78, 64))
    draw.line([(hx + 14, y0 + 26), (hx + 14, y1 - 14)], fill=(50, 42, 36),
              width=2)
    # conveyor line from tower to the left
    draw.line([(hx, y0 + 34), (x0 + 96, y1 - 30)], fill=(90, 78, 64), width=3)
    # mine entrance (dark arch, left)
    mx = x0 + 56
    draw.rectangle([mx, y1 - 34, mx + 44, y1 - 14], fill=(60, 50, 44))
    draw.pieslice([mx, y1 - 44, mx + 44, y1 - 22], 180, 360, fill=(60, 50, 44))
    # haul trucks (orange, foreground)
    for tx2 in (x0 + 130, x0 + 250):
        draw.rectangle([tx2, y1 - 12, tx2 + 44, y1 - 2], fill=(200, 140, 40))
        draw.rectangle([tx2 + 30, y1 - 20, tx2 + 44, y1 - 12],
                       fill=(200, 140, 40))
        draw.ellipse([tx2 + 6, y1 - 4, tx2 + 14, y1 + 2], fill=INK)
        draw.ellipse([tx2 + 30, y1 - 4, tx2 + 38, y1 + 2], fill=INK)


# --- small-panel painters (flat, bright; box ~196x48) ------------------------
def paint_reko_diq(draw, box):
    """Balochistan mountains + mine entrance."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1), (200, 224, 238), (238, 240, 242))
    draw.polygon([(x0, y1), (x0 + 50, y0 + 10), (x0 + 110, y1)], fill=(150, 120, 88))
    draw.polygon([(x0 + 80, y1), (x0 + 140, y0 + 4), (x1, y1)], fill=(128, 100, 72))
    # mine entrance (dark arch) + rails
    mx = x0 + 78
    draw.rectangle([mx, y1 - 22, mx + 36, y1], fill=(60, 50, 44))
    draw.pieslice([mx, y1 - 30, mx + 36, y1 - 8], 180, 360, fill=(60, 50, 44))
    draw.line([(x0 + 10, y1 - 2), (x1 - 10, y1 - 2)], fill=(90, 70, 55), width=2)
    # small truck
    draw.rectangle([x0 + 130, y1 - 14, x0 + 158, y1 - 4], fill=(200, 140, 40))
    draw.ellipse([x0 + 134, y1 - 4, x0 + 142, y1 + 2], fill=INK)
    draw.ellipse([x0 + 146, y1 - 4, x0 + 154, y1 + 2], fill=INK)


def paint_hasan(draw, box):
    """US flag at half-mast + rifle (tasteful, flat)."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1), (210, 226, 240), (240, 242, 246))
    # flag pole + flag at half-mast
    px = x0 + 30
    draw.line([(px, y0 + 6), (px, y1 - 4)], fill=NAVY, width=2)
    draw.rectangle([px + 2, y0 + 10, px + 52, y0 + 30], fill=WHITE,
                   outline=(180, 180, 180))
    for i in range(3):
        draw.rectangle([px + 2, y0 + 10 + i * 7, px + 52, y0 + 13 + i * 7],
                       fill=CRIMSON)
    draw.rectangle([px + 2, y0 + 10, px + 22, y0 + 20], fill=NAVY)
    # rifle leaning (brown stock + black barrel)
    rx = x0 + 120
    draw.line([(rx, y1 - 4), (rx + 34, y0 + 12)], fill=(120, 82, 50), width=3)
    draw.line([(rx + 34, y0 + 12), (rx + 52, y0 + 4)], fill=INK, width=2)
    draw.rectangle([rx + 8, y1 - 10, rx + 26, y1 - 4], fill=(120, 82, 50))


def paint_waltz(draw, box):
    """White House: white building + dome + columns + lawn."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 10), (170, 205, 235), (225, 238, 248))
    draw.rectangle([x0, y1 - 10, x1, y1], fill=(96, 150, 80))
    # main block
    draw.rectangle([x0 + 48, y1 - 34, x1 - 48, y1 - 10], fill=WHITE,
                   outline=(200, 200, 200))
    # dome
    cx = (x0 + x1) / 2
    draw.pieslice([cx - 16, y1 - 52, cx + 16, y1 - 28], 180, 360, fill=WHITE,
                  outline=(200, 200, 200))
    draw.line([(cx, y1 - 54), (cx, y1 - 48)], fill=NAVY, width=1)
    # columns
    for i in range(4):
        colx = x0 + 62 + i * 22
        draw.rectangle([colx, y1 - 32, colx + 6, y1 - 10], fill=(220, 220, 220))
    # podium (small)
    draw.rectangle([cx - 12, y1 - 20, cx + 12, y1 - 10], fill=NAVY)


def paint_bolton(draw, box):
    """Courthouse: grey columns + pediment + gavel."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (200, 210, 224), (236, 238, 242))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(150, 150, 150))
    # pediment + columns
    draw.polygon([(x0 + 40, y0 + 12), (x1 - 40, y0 + 12), ((x0 + x1) / 2, y0 + 2)],
                 fill=(120, 120, 128))
    for i in range(4):
        colx = x0 + 52 + i * 24
        draw.rectangle([colx, y0 + 14, colx + 8, y1 - 8], fill=(200, 200, 205))
    draw.rectangle([x0 + 40, y0 + 12, x1 - 40, y0 + 16], fill=(140, 140, 148))
    # gavel (brown, right)
    gx = x1 - 34
    draw.line([(gx, y1 - 22), (gx + 22, y1 - 30)], fill=(120, 82, 50), width=3)
    draw.rectangle([gx + 18, y1 - 34, gx + 30, y1 - 26], fill=(120, 82, 50))


def paint_nvidia_line(draw, box):
    """Data-viz: falling red line on white, grid."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=WHITE)
    for gy in range(3):
        gyv = y0 + 8 + gy * 12
        draw.line([(x0 + 4, gyv), (x1 - 4, gyv)], fill=(230, 230, 230), width=1)
    pts = [(x0 + 8, y0 + 8), (x0 + 50, y0 + 12), (x0 + 92, y0 + 10),
           (x0 + 134, y0 + 22), (x0 + 176, y0 + 38)]
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i + 1]], fill=CRIMSON, width=2)
    for px, py in pts:
        draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=CRIMSON)
    draw.text((x0 + 6, y0 + 2), "$150", font=sans(7), fill=MUTED)
    draw.text((x1 - 34, y1 - 10), "$139", font=sans_b(7), fill=CRIMSON)


def paint_asteroid(draw, box):
    """Bright space: sun + grey asteroid + small probe."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(24, 38, 64))
    # sun (top-right, bright)
    draw.ellipse([x1 - 30, y0 + 4, x1 - 8, y0 + 26], fill=(250, 204, 72))
    # stars
    for sx, sy in ((x0 + 20, y0 + 8), (x0 + 60, y0 + 16), (x0 + 140, y0 + 6),
                   (x0 + 90, y0 + 30), (x0 + 170, y0 + 28)):
        draw.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=WHITE)
    # asteroid (irregular grey rock, left-centre)
    ax, ay = x0 + 44, y0 + 26
    draw.polygon([(ax - 22, ay), (ax - 12, ay - 12), (ax + 8, ay - 14),
                  (ax + 22, ay - 4), (ax + 16, ay + 10), (ax - 6, ay + 14)],
                 fill=(150, 148, 142), outline=(110, 108, 102))
    draw.ellipse([ax - 8, ay - 6, ax + 2, ay + 2], fill=(120, 118, 112))
    # probe (small box + solar panels, right)
    px, py = x0 + 128, y0 + 20
    draw.rectangle([px - 10, py - 4, px - 2, py + 4], fill=(120, 120, 128))
    draw.rectangle([px + 6, py - 8, px + 14, py + 8], fill=NAVY)
    draw.rectangle([px, py - 2, px + 6, py + 2], fill=(200, 200, 200))
    # sampling arm (line from probe to asteroid)
    draw.line([(px - 10, py + 2), (ax + 18, ay - 2)], fill=WHITE, width=1)


def paint_hiv(draw, box):
    """Clinic building + red cross + vial."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (200, 228, 240), (240, 246, 248))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(140, 170, 120))
    # clinic
    draw.rectangle([x0 + 30, y0 + 12, x0 + 110, y1 - 8], fill=WHITE,
                   outline=(200, 200, 200))
    draw.rectangle([x0 + 58, y0 + 16, x0 + 82, y0 + 28], fill=CRIMSON)
    draw.rectangle([x0 + 64, y0 + 12, x0 + 76, y0 + 32], fill=CRIMSON)
    for wx in (x0 + 38, x0 + 88):
        draw.rectangle([wx, y0 + 34, wx + 12, y0 + 44], fill=(140, 190, 220))
    # vial (green liquid, right)
    vx = x0 + 140
    draw.rectangle([vx, y0 + 18, vx + 16, y1 - 8], fill=(220, 240, 220),
                   outline=NAVY)
    draw.rectangle([vx + 2, y1 - 22, vx + 14, y1 - 10], fill=(40, 160, 80))
    draw.rectangle([vx + 4, y0 + 12, vx + 12, y0 + 18], fill=NAVY)


def paint_tunisia(draw, box):
    """Bright blue sea + small wooden boat + sun."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 16), (150, 200, 235), (220, 238, 248))
    draw.ellipse([x1 - 30, y0 + 6, x1 - 10, y0 + 26], fill=(250, 204, 72))
    draw.rectangle([x0, y1 - 16, x1, y1], fill=(43, 118, 158))
    draw.rectangle([x0, y1 - 16, x1, y1 - 14], fill=(120, 180, 205))
    # boat (wooden hull + mast + people dots)
    bx, by = x0 + 62, y1 - 14
    draw.polygon([(bx, by), (bx + 72, by), (bx + 62, by + 10), (bx + 10, by + 10)],
                 fill=(150, 100, 50))
    draw.line([(bx + 36, by), (bx + 36, by - 18)], fill=(90, 60, 30), width=2)
    for px in (bx + 16, bx + 32, bx + 48):
        draw.ellipse([px - 2, by - 6, px + 2, by - 2], fill=NAVY)
    # waves
    for wx in (x0 + 12, x0 + 150):
        draw.line([(wx, y1 - 6), (wx + 18, y1 - 6)], fill=(180, 220, 235), width=1)


def paint_sarov(draw, box):
    """Grey nuclear facility + dome + yellow warning triangle."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (205, 210, 220), (238, 240, 244))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(160, 160, 160))
    # facility block + dome + chimney
    draw.rectangle([x0 + 40, y0 + 16, x0 + 120, y1 - 8], fill=(180, 180, 185),
                   outline=(140, 140, 145))
    draw.pieslice([x0 + 66, y0 + 2, x0 + 94, y0 + 18], 180, 360, fill=(200, 200, 205))
    draw.rectangle([x0 + 122, y0 + 6, x0 + 132, y1 - 8], fill=(160, 160, 165))
    # windows
    for wx in (x0 + 48, x0 + 72, x0 + 96):
        draw.rectangle([wx, y0 + 24, wx + 10, y0 + 32], fill=(90, 110, 130))
    # warning triangle (yellow, right)
    tx, ty = x1 - 34, y0 + 12
    draw.polygon([(tx, ty + 18), (tx + 10, ty), (tx + 20, ty + 18)],
                 fill=(250, 200, 40), outline=INK)
    draw.text((tx + 7, ty + 6), "!", font=sans_b(9), fill=INK)


def paint_mi6(draw, box):
    """MI6 tower (stepped, green-grey) + circuit dots."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 6), (190, 205, 220), (235, 240, 244))
    draw.rectangle([x0, y1 - 6, x1, y1], fill=(140, 150, 140))
    # stepped tower
    draw.rectangle([x0 + 60, y0 + 18, x0 + 136, y1 - 6], fill=(110, 130, 110))
    draw.rectangle([x0 + 72, y0 + 8, x0 + 124, y0 + 18], fill=(96, 116, 96))
    # windows (rows of small squares)
    for r in range(2):
        for c in range(6):
            wx = x0 + 66 + c * 11
            wy = y0 + 22 + r * 9
            draw.rectangle([wx, wy, wx + 6, wy + 5], fill=(220, 230, 220))
    # circuit dots + lines (right)
    for cx, cy in ((x1 - 30, y0 + 10), (x1 - 18, y0 + 20), (x1 - 34, y0 + 28)):
        draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=CRIMSON)
    draw.line([(x1 - 30, y0 + 10), (x1 - 18, y0 + 20)], fill=CRIMSON, width=1)
    draw.line([(x1 - 18, y0 + 20), (x1 - 34, y0 + 28)], fill=CRIMSON, width=1)

def paint_gambia(draw, box):
    """Gambia: pale sky, a small polling station with a striped awning,
    three coloured marble drums (green / red / blue), voters in front.
    No painted text."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (190, 216, 238), (238, 244, 248))
    draw.ellipse([x1 - 22, y0 + 4, x1 - 8, y0 + 18], fill=(250, 204, 72))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(150, 170, 120))
    # polling station (white hut, left)
    hx0, hx1 = x0 + 8, x0 + 78
    base = y1 - 8
    draw.rectangle([hx0, base - 26, hx1, base], fill=WHITE,
                   outline=(190, 190, 190))
    draw.polygon([(hx0 - 4, base - 26), (hx1 + 4, base - 26),
                  ((hx0 + hx1) / 2, base - 36)], fill=(60, 130, 80))
    # striped awning over the door
    for i, c in enumerate([(0, 150, 60), (200, 40, 40), (30, 90, 180)]):
        draw.rectangle([hx0 + 6 + i * 18, base - 16, hx0 + 24 + i * 18,
                        base - 8], fill=c)
    draw.rectangle([hx0 + 30, base - 14, hx0 + 42, base], fill=(60, 60, 60))
    # three marble drums (green / red / blue) with pipes
    for i, c in enumerate([(0, 150, 60), (200, 40, 40), (30, 90, 180)]):
        dx = x0 + 92 + i * 30
        draw.line([(dx + 7, base - 26), (dx + 7, base - 20)], fill=INK, width=2)
        draw.ellipse([dx, base - 20, dx + 14, base - 6], fill=c)
        draw.ellipse([dx + 3, base - 20, dx + 11, base - 14], fill=(255, 255, 255))
    # two voters (simple figures)
    for vx, c in ((x0 + 150, (40, 90, 150)), (x0 + 172, (180, 60, 60))):
        draw.ellipse([vx, base - 30, vx + 8, base - 22], fill=(180, 140, 100))
        draw.rectangle([vx - 1, base - 22, vx + 9, base - 6], fill=c)


def paint_doha(draw, box):
    """Doha Forum: pale sky, Doha skyline (towers + one pyramid-shaped
    hotel), a row of small flags, sea at the bottom."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 6), (186, 212, 236), (238, 244, 248))
    draw.ellipse([x1 - 24, y0 + 4, x1 - 10, y0 + 18], fill=(250, 204, 72))
    # sea
    draw.rectangle([x0, y1 - 6, x1, y1], fill=(120, 170, 200))
    base = y1 - 6
    # towers (left to right)
    towers = [(x0 + 6, 30, 14), (x0 + 26, 22, 12), (x0 + 44, 34, 14),
              (x0 + 62, 18, 12), (x0 + 80, 28, 12)]
    for tx, th, tw in towers:
        draw.rectangle([tx, base - th, tx + tw, base], fill=(120, 140, 165))
        draw.line([(tx + 2, base - th + 4), (tx + tw - 2, base - th + 4)],
                  fill=(200, 220, 240), width=1)
        draw.line([(tx + 2, base - th + 10), (tx + tw - 2, base - th + 10)],
                  fill=(200, 220, 240), width=1)
    # pyramid hotel (Sheraton-like, centre-right)
    draw.polygon([(x0 + 104, base), (x0 + 128, base - 30), (x0 + 152, base)],
                 fill=(150, 160, 180))
    draw.polygon([(x0 + 118, base - 18), (x0 + 128, base - 30),
                  (x0 + 138, base - 18)], fill=(220, 225, 235))
    # flags (right)
    for i, c in enumerate([(160, 40, 60), (0, 150, 60), (30, 90, 180),
                           (200, 160, 40)]):
        fx = x0 + 160 + i * 8
        draw.line([(fx, base), (fx, base - 20)], fill=INK, width=1)
        draw.rectangle([fx + 1, base - 20, fx + 7, base - 14], fill=c)


def paint_nigeria(draw, box):
    """Plateau villages: pale sky, three thatched huts, grey smoke columns
    rising. Tasteful: smoke only, no flames, no people."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (200, 214, 228), (240, 240, 238))
    draw.ellipse([x1 - 24, y0 + 4, x1 - 10, y0 + 18], fill=(250, 204, 72))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(170, 150, 100))
    base = y1 - 8
    # smoke columns (grey puffs) behind the huts
    for sx, sy, r in ((x0 + 40, base - 34, 7), (x0 + 46, base - 40, 5),
                      (x0 + 130, base - 36, 7), (x0 + 136, base - 42, 5),
                      (x0 + 88, base - 30, 5)):
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(150, 150, 150))
    # huts (round walls + thatch cones)
    for hx in (x0 + 22, x0 + 78, x0 + 132):
        draw.rectangle([hx, base - 16, hx + 34, base], fill=(190, 150, 100))
        draw.polygon([(hx - 4, base - 16), (hx + 17, base - 30),
                      (hx + 38, base - 16)], fill=(150, 110, 60))
        draw.rectangle([hx + 13, base - 10, hx + 21, base], fill=(60, 45, 30))


def paint_gaza(draw, box):
    """Gaza storm: grey-blue sky, diagonal rain, a row of white tents
    standing in blue puddles."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 10), (150, 170, 190), (200, 210, 220))
    # rain lines
    for i in range(14):
        rx = x0 + 8 + i * 14
        draw.line([(rx, y0 + 4), (rx - 4, y0 + 16)], fill=(120, 140, 160),
                  width=1)
    # ground + puddles
    draw.rectangle([x0, y1 - 10, x1, y1], fill=(140, 130, 110))
    for px in (x0 + 20, x0 + 80, x0 + 140):
        draw.ellipse([px, y1 - 8, px + 44, y1 - 2], fill=(120, 160, 200))
    base = y1 - 10
    # tents (white triangles with a small door)
    for tx in (x0 + 12, x0 + 70, x0 + 128):
        draw.polygon([(tx, base), (tx + 20, base - 26), (tx + 40, base)],
                     fill=WHITE, outline=(180, 180, 180))
        draw.polygon([(tx + 15, base), (tx + 20, base - 12),
                      (tx + 25, base)], fill=(120, 120, 120))


def paint_houthi(draw, box):
    """Riyadh interception: pale sky, a city skyline, a missile with a
    smoke trail arcing in, and an orange interception burst."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 8), (190, 214, 236), (238, 242, 246))
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(150, 150, 150))
    base = y1 - 8
    # skyline (tall tower = Kingdom Centre style, centre-left)
    draw.rectangle([x0 + 10, base - 26, x0 + 24, base], fill=(140, 155, 175))
    draw.polygon([(x0 + 10, base - 26), (x0 + 17, base - 32),
                  (x0 + 24, base - 26)], fill=(140, 155, 175))
    draw.rectangle([x0 + 30, base - 16, x0 + 44, base], fill=(160, 170, 185))
    draw.rectangle([x0 + 150, base - 20, x0 + 166, base], fill=(150, 160, 178))
    draw.rectangle([x0 + 170, base - 12, x0 + 188, base], fill=(165, 172, 185))
    # missile (small rocket) with smoke trail arcing from the top-left
    draw.line([(x0 + 60, y0 + 4), (x0 + 92, y0 + 14)], fill=(180, 180, 180),
              width=3)
    draw.polygon([(x0 + 92, y0 + 10), (x0 + 100, y0 + 15), (x0 + 92, y0 + 20)],
                 fill=(80, 80, 80))
    # interception burst (orange starburst, top-right)
    bx, by = x0 + 140, y0 + 12
    for dx, dy in ((-10, 0), (10, 0), (0, -8), (0, 8), (-7, -7), (7, -7),
                   (-7, 7), (7, 7)):
        draw.line([(bx, by), (bx + dx, by + dy)], fill=(220, 120, 30), width=2)
    draw.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=(250, 200, 60))


def paint_machado(draw, box):
    """Guanare: pale sky, a mountain road with a convoy of three cars,
    a white basilica with a dome, small crowd dots along the road."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 12), (190, 214, 236), (240, 242, 246))
    draw.ellipse([x1 - 24, y0 + 4, x1 - 10, y0 + 18], fill=(250, 204, 72))
    # mountains
    draw.polygon([(x0, y1 - 12), (x0 + 40, y0 + 16), (x0 + 90, y1 - 12)],
                 fill=(150, 160, 130))
    # basilica (white church with dome, right)
    bx0 = x0 + 140
    base = y1 - 12
    draw.rectangle([bx0, base - 22, bx0 + 40, base], fill=WHITE,
                   outline=(190, 190, 190))
    draw.ellipse([bx0 + 8, base - 34, bx0 + 32, base - 16], fill=(200, 210, 220))
    draw.line([(bx0 + 20, base - 40), (bx0 + 20, base - 34)], fill=INK, width=1)
    # road (grey band)
    draw.rectangle([x0, base - 6, x1, y1], fill=(120, 120, 120))
    draw.line([(x0, base - 1), (x1, base - 1)], fill=WHITE, width=1)
    # convoy (three cars)
    for cx, c in ((x0 + 16, (240, 240, 240)), (x0 + 52, (60, 60, 60)),
                  (x0 + 88, (240, 240, 240))):
        draw.rectangle([cx, base - 12, cx + 26, base - 5], fill=c)
        draw.rectangle([cx + 6, base - 17, cx + 20, base - 12], fill=c)
        draw.ellipse([cx + 4, base - 6, cx + 10, base - 1], fill=INK)
        draw.ellipse([cx + 16, base - 6, cx + 22, base - 1], fill=INK)
    # crowd dots along the road
    for dx in range(0, 3):
        draw.ellipse([x0 + 122 + dx * 6, base - 16, x0 + 126 + dx * 6,
                      base - 12], fill=(40, 60, 120))


def paint_hadjar(draw, box):
    """Abu Dhabi qualifying at dusk: dark blue evening sky, floodlight
    poles with light cones, a red F1 car on a dark track."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 12), (30, 45, 80), (70, 95, 140))
    # stars
    for sx, sy in ((x0 + 20, y0 + 6), (x0 + 60, y0 + 10), (x0 + 120, y0 + 5),
                   (x0 + 170, y0 + 9)):
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=WHITE)
    # floodlight poles with cones
    for fx in (x0 + 30, x0 + 160):
        draw.line([(fx, y1 - 12), (fx, y0 + 10)], fill=(200, 200, 200), width=2)
        draw.polygon([(fx - 8, y0 + 8), (fx + 8, y0 + 8), (fx + 22, y1 - 12),
                      (fx - 22, y1 - 12)], fill=(200, 210, 230))
    # track
    draw.rectangle([x0, y1 - 12, x1, y1], fill=(50, 50, 60))
    draw.line([(x0, y1 - 6), (x1, y1 - 6)], fill=WHITE, width=1)
    # red F1 car (low, sleek: body + rear wing + wheels)
    cx = x0 + 70
    draw.rectangle([cx, y1 - 11, cx + 56, y1 - 5], fill=(200, 30, 30))
    draw.polygon([(cx + 40, y1 - 11), (cx + 56, y1 - 11), (cx + 52, y1 - 6)],
                 fill=(220, 60, 60))
    draw.rectangle([cx + 52, y1 - 13, cx + 56, y1 - 5], fill=(160, 20, 20))
    draw.ellipse([cx + 8, y1 - 5, cx + 16, y1 + 1], fill=INK)
    draw.ellipse([cx + 36, y1 - 5, cx + 44, y1 + 1], fill=INK)


def paint_chelsea(draw, box):
    """Stamford Bridge: green pitch, white lines, a goal with a net,
    a ball, one blue and one red figure."""
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=(40, 130, 60))
    # mowing stripes
    for i in range(6):
        if i % 2 == 0:
            draw.rectangle([x0 + i * 33, y0, x0 + (i + 1) * 33, y1],
                           fill=(50, 145, 70))
    # touchline + centre line
    draw.rectangle([x0 + 4, y0 + 4, x1 - 4, y1 - 4], outline=WHITE, width=1)
    draw.line([(x0 + (x1 - x0) // 2, y0 + 4), (x0 + (x1 - x0) // 2, y1 - 4)],
              fill=WHITE, width=1)
    # goal (white posts + net, right)
    gx = x1 - 34
    draw.rectangle([gx, y0 + 12, gx + 26, y0 + 34], outline=WHITE, width=2)
    for i in range(1, 4):
        draw.line([(gx + i * 6, y0 + 12), (gx + i * 6, y0 + 34)],
                  fill=(220, 220, 220), width=1)
    # ball (white, mid-pitch)
    bx, by = x0 + 90, y1 - 16
    draw.ellipse([bx - 4, by - 4, bx + 4, by + 4], fill=WHITE)
    # two figures (blue attacker, red defender)
    for fx, c in ((x0 + 60, (0, 60, 180)), (x0 + 110, (200, 40, 40))):
        draw.ellipse([fx, y1 - 32, fx + 8, y1 - 24], fill=(180, 140, 100))
        draw.rectangle([fx - 1, y1 - 24, fx + 9, y1 - 10], fill=c)
        draw.line([(fx + 2, y1 - 10), (fx, y1 - 2)], fill=INK, width=2)
        draw.line([(fx + 6, y1 - 10), (fx + 8, y1 - 2)], fill=INK, width=2)


def paint_bolivia(draw, box):
    """Santa Cruz roadblock: pale sky, Andes with snow caps, a mountain
    road with a red-white barrier, cones and a stopped bus."""
    x0, y0, x1, y1 = box
    sky_gradient(draw, (x0, y0, x1, y1 - 12), (190, 214, 236), (240, 242, 246))
    draw.ellipse([x1 - 24, y0 + 4, x1 - 10, y0 + 18], fill=(250, 204, 72))
    # Andes (two ranges, snow caps)
    draw.polygon([(x0, y1 - 12), (x0 + 50, y0 + 10), (x0 + 110, y1 - 12)],
                 fill=(140, 130, 120))
    draw.polygon([(x0 + 42, y0 + 18), (x0 + 50, y0 + 10), (x0 + 58, y0 + 18)],
                 fill=WHITE)
    draw.polygon([(x0 + 80, y1 - 12), (x0 + 140, y0 + 16), (x1, y1 - 12)],
                 fill=(120, 112, 104))
    # road
    draw.rectangle([x0, y1 - 12, x1, y1], fill=(120, 120, 120))
    # bus (stopped, left)
    bx = x0 + 12
    draw.rectangle([bx, y1 - 22, bx + 44, y1 - 12], fill=(220, 180, 40))
    for i in range(3):
        draw.rectangle([bx + 5 + i * 13, y1 - 20, bx + 14 + i * 13, y1 - 15],
                       fill=(200, 230, 240))
    draw.ellipse([bx + 6, y1 - 13, bx + 12, y1 - 8], fill=INK)
    draw.ellipse([bx + 32, y1 - 13, bx + 38, y1 - 8], fill=INK)
    # red-white barrier (centre-right) + cones
    rx = x0 + 120
    draw.line([(rx, y1 - 12), (rx, y1 - 26)], fill=INK, width=2)
    draw.line([(rx + 44, y1 - 12), (rx + 44, y1 - 26)], fill=INK, width=2)
    draw.rectangle([rx, y1 - 26, rx + 44, y1 - 20], fill=(200, 40, 40))
    draw.rectangle([rx + 11, y1 - 26, rx + 22, y1 - 20], fill=WHITE)
    draw.rectangle([rx + 33, y1 - 26, rx + 44, y1 - 20], fill=WHITE)
    for cx in (x0 + 104, x0 + 172):
        draw.polygon([(cx, y1 - 12), (cx + 4, y1 - 20), (cx + 8, y1 - 12)],
                     fill=(220, 120, 30))


def draw_labeled_lines(draw, x, y, prefix, rest, face, width, leading,
                       prefix_fill, rest_fill):
    """Wrap `rest` so line 0 fits after the bold prefix; draw both."""
    prefix_face = sans_b(8)
    prefix_w = text_width(prefix_face, prefix)
    lines = wrap_lines(face, rest, width - prefix_w)
    draw.text((x, y), prefix, font=prefix_face, fill=prefix_fill)
    draw.text((x + prefix_w, y), lines[0], font=face, fill=rest_fill)
    for i, line in enumerate(lines[1:]):
        draw.text((x, y + (i + 1) * leading), line, font=face,
                  fill=rest_fill)
    return len(lines)


def data_badge(draw, x, y, text):
    """Small navy pill with white bold text (top-right of an illustration)."""
    face = sans_b(8)
    w = text_width(face, text) + 12
    draw.rounded_rectangle([x - w, y, x, y + 14], radius=3, fill=NAVY)
    draw.text((x - w + 6, y + 2), text, font=face, fill=WHITE)


def grade_chip(draw, x, y, grade):
    """Small grade chip (right-aligned, ends at x)."""
    face = sans_b(8)
    w = text_width(face, grade) + 10
    draw.rounded_rectangle([x - w, y, x, y + 12], radius=2,
                           fill=GRADE_FILL[grade])
    draw.text((x - w + 5, y + 1), grade, font=face, fill=WHITE)
    return w


# --- page sections -----------------------------------------------------------
def build_topbar(draw):
    draw.rectangle([0, 0, PAGE_W, 22], fill=NAVY)
    draw.text((MARGIN, 4), "THE WORLD IN ONE DAY", font=sans_b(12),
              fill=LIGHT_GOLD)
    right = "35 STORIES · 6 CONTINENTS · 13 PICTURED · ALL DATED 5 DEC · TIMES UTC"
    face = sans(9)
    draw.text((PAGE_W - MARGIN - text_width(face, right), 5), right,
              font=face, fill=WHITE)


def build_masthead(draw):
    # Navy masthead band (beats the cream masthead at 300px: the white /
    # gold date on navy is the strongest element on the page, as in the
    # dev rank-1 entry). The band merges with the navy top bar above it.
    draw.rectangle([0, 22, PAGE_W, 82], fill=NAVY)
    face = serif_b(36)
    x = MARGIN
    for text, fill in (("Saturday ", WHITE), ("5 December", LIGHT_GOLD),
                       (" 2026", WHITE)):
        draw.text((x, 26), text, font=face, fill=fill)
        x += text_width(face, text)
    draw.text((MARGIN, 66),
              "Russian strikes kill 12+ · US executes Fort Hood gunman · "
              "Reko Diq siege ends · Gambia votes · Tianwen-2 samples asteroid",
              font=serif_i(13), fill=WHITE)


def build_numbers_strip(draw):
    y0, y1 = 84, 132
    draw.rectangle([0, y0, PAGE_W, y1], fill=PAPER)
    draw.line([(0, y0), (PAGE_W, y0)], fill=NAVY, width=2)
    draw.line([(0, y1), (PAGE_W, y1)], fill=NAVY, width=2)
    draw.text((14, y0 + 8), "SATURDAY", font=sans_b(10), fill=CRIMSON)
    draw.text((14, y0 + 20), "IN NUMBERS", font=sans_b(10), fill=CRIMSON)
    cells = [
        ("12+", "killed in Ukraine strikes", NAVY, "1"),
        ("8", "hostages dead, Reko Diq", NAVY, "3"),
        ("65 yrs", "since last US military execution", NAVY, "2"),
        ("1.15M", "registered Gambia voters", NAVY, "4"),
        ("123", "Russian drones launched", NAVY, "1"),
        ("6,750", "delegates at 24th Doha Forum", NAVY, "5"),
    ]
    cell_w = (CONTENT_W - 92) / 6.0
    for i, (number, label, colour, ref) in enumerate(cells):
        cx = MARGIN + 92 + i * cell_w
        if i:
            draw.line([(cx, y0 + 6), (cx, y1 - 6)], fill=RULE, width=1)
        draw.text((cx + 8, y0 + 4), number, font=sans_b(23), fill=colour)
        # small circled story number after the big number
        num_face = sans_b(9)
        tx = cx + 8 + text_width(sans_b(23), number) + 4
        draw.ellipse([tx, y0 + 8, tx + 13, y0 + 21], fill=CRIMSON)
        draw.text((tx + 4, y0 + 9), ref, font=num_face, fill=WHITE)
        draw.text((cx + 8, y0 + 31), label, font=sans(8), fill=MUTED)


def build_timeline_strip(draw):
    y0, y1 = 132, 154
    draw.rectangle([0, y0, PAGE_W, y1], fill=NAVY)
    items = [("00:29", "Houthi missile downed"),
             ("03:59", "Tianwen-2 samples asteroid"),
             ("05:28", "Kyiv barrage, 2 dead"),
             ("08:00", "Gambia polls open"),
             ("14:00", "Hadjar on pole"),
             ("19:17", "Hasan executed")]
    x = MARGIN + 4
    label_face = sans_b(8)
    draw.text((x, y0 + 7), "SATURDAY IN UTC", font=label_face,
              fill=LIGHT_GOLD)
    x += text_width(label_face, "SATURDAY IN UTC") + 14
    time_face = sans_b(8)
    text_face = sans(8)
    for time, text in items:
        draw.text((x, y0 + 7), time, font=time_face, fill=LIGHT_GOLD)
        x += text_width(time_face, time) + 4
        draw.text((x, y0 + 7), text, font=text_face, fill=WHITE)
        x += text_width(text_face, text) + 4
        draw.text((x, y0 + 7), "·", font=text_face, fill=WHITE)
        x += text_width(text_face, "·") + 8


# --- heroes (stories 1-3) ----------------------------------------------------
HEROES = [
    {"num": 1, "grade": "CONFIRMED", "kicker": "UKRAINE · WAR",
     "badge": "12 KILLED",
     "headline": "Russian missiles kill 12 across Ukraine",
     "facts": ["A 05:28 UTC barrage hit Kyiv (2 dead, 17 hurt) and the",
               "Kaniv dam; 123 drones and 25 cruise missiles launched."],
     "why": "Strikes keep hitting cities as peace talks stall — and an "
            "IAEA truce lets crews repair the ZNPP power line.",
     "source": "Sat 5 Dec · Reuters · Al Jazeera · IAEA",
     "kind": "kyiv"},
    {"num": 2, "grade": "OFFICIAL", "kicker": "UNITED STATES · JUSTICE",
     "badge": "1ST SINCE 1961",
     "headline": "US executes Fort Hood gunman by firing squad",
     "facts": ["Ex-Army major Nidal Hasan — who killed 13 in 2009 and was",
               "sentenced to death in 2013 — was put to death at 19:17 UTC",
               "by a 14-soldier firing squad."],
     "why": "First US military execution in 65 years — and the first "
            "by firing squad since 1945.",
     "source": "Sat 5 Dec · US Army · AP · BBC",
     "kind": "forthood"},
    {"num": 3, "grade": "CONFIRMED", "kicker": "PAKISTAN · SECURITY",
     "badge": "8 HOSTAGES DEAD",
     "headline": "Reko Diq siege ends: 8 hostages and soldier dead",
     "facts": ["BLF raiders hit Barrick's copper-gold mine; 8 hostages",
               "executed, 7 gunmen killed, 1 soldier dead."],
     "why": "Commandos evacuated 1,000+ workers; Barrick suspends "
            "operations at a giant untapped deposit.",
     "source": "Sat 5 Dec · AP · Reuters · Barrick",
     "kind": "rekohero"},
]

HERO_W = 330
HERO_H = 230
HERO_GAP = 7
HERO_Y = 154


def build_one_hero(draw, x, y, spec):
    draw.rectangle([x, y, x + HERO_W, y + HERO_H], fill=PAPER,
                   outline=RULE, width=1)
    kind = spec["kind"]
    ill = (x, y, x + HERO_W, y + 96)
    if kind == "kyiv":
        paint_kyiv_hero(draw, ill)
    elif kind == "forthood":
        paint_fort_hood_hero(draw, ill)
    elif kind == "rekohero":
        paint_reko_hero(draw, ill)
    number_badge(draw, x + 14, y + 14, spec["num"], radius=10)
    data_badge(draw, x + HERO_W - 6, y + 6, spec["badge"])
    draw.text((x + 6, y + 100), spec["kicker"], font=sans_b(10),
              fill=CRIMSON)
    draw_wrapped(draw, x + 6, y + 112, spec["headline"], sans_b(17),
                 NAVY, HERO_W - 12, 18, max_lines=2)
    fact_face = sans(10)
    for i, line in enumerate(spec["facts"]):
        draw.text((x + 6, y + 150 + i * 11), line, font=fact_face, fill=BODY)
    # WHY starts right below the last fact line: hero 2 has 3 fact lines
    # (the 2013 sentence fix), the others 2 — the +2 gap keeps the old
    # y+174 for 2-line heroes, so only hero 2 moves.
    why_y = y + 150 + len(spec["facts"]) * 11 + 2
    used = draw_labeled_lines(draw, x + 6, why_y, "WHY IT MATTERS: ",
                              spec["why"], sans(10), HERO_W - 12, 11,
                              CRIMSON, BODY)
    sy = why_y + used * 11 + 4
    draw.text((x + 6, sy), spec["source"], font=sans(8), fill=MUTED)
    grade_chip(draw, x + HERO_W - 6, sy - 1, spec["grade"])


def build_heroes(draw):
    for i, spec in enumerate(HEROES):
        x = MARGIN + i * (HERO_W + HERO_GAP)
        build_one_hero(draw, x, HERO_Y, spec)


# --- small panels (stories 4-13) ----------------------------------------------
PANELS = [
    {"num": 4, "grade": "CONFIRMED", "kicker": "THE GAMBIA · ELECTION",
     "badge": "1.15M VOTERS",
     "headline": "Gambia finishes marble vote; count begins",
     "facts": ["1.15M registered voters, 7 candidates;",
               "polls open 08:00–17:00 GMT; results Sunday."],
     "source": "Sat 5 Dec · IEC · AP",
     "kind": "gambia"},
    {"num": 5, "grade": "OFFICIAL", "kicker": "QATAR · DIPLOMACY",
     "badge": "6,750 DELEGATES",
     "headline": "Doha Forum opens on 'global trust'",
     "facts": ["24th forum: 6,750 people from 126",
               "countries; Guterres, Steinmeier attend."],
     "source": "Sat 5 Dec · QNA · Doha Forum",
     "kind": "doha"},
    {"num": 6, "grade": "CONFIRMED", "kicker": "NIGERIA · VIOLENCE",
     "badge": "30 KILLED",
     "headline": "At least 30 killed in Plateau villages",
     "facts": ["Attacks Thu–Fri in Barkin Ladi;",
               "houses and churches burned."],
     "source": "Sat 5 Dec · Reuters · The Conclave",
     "kind": "nigeria"},
    {"num": 7, "grade": "CONFIRMED", "kicker": "GAZA · STORM",
     "badge": "12 CAMPS FLOODED",
     "headline": "Winter storm floods 12 Gaza tent camps",
     "facts": ["Flooded overnight; 4,000+ affected,",
               "1.4m live in tents."],
     "source": "Sat 5 Dec · Al Jazeera · Anadolu",
     "kind": "gaza"},
    {"num": 8, "grade": "CONFIRMED", "kicker": "SAUDI ARABIA · YEMEN",
     "badge": "MISSILE DOWNED",
     "headline": "Saudis down Houthi missile aimed at Riyadh",
     "facts": ["Coalition intercepts a missile + drone;",
               "Houthis hit Farasan port pier."],
     "source": "Sat 5 Dec · Reuters · Al Jazeera",
     "kind": "houthi"},
    {"num": 9, "grade": "CONFIRMED", "kicker": "VENEZUELA · POLITICS",
     "badge": "NO INJURIES",
     "headline": "Stones thrown at Machado's convoy",
     "facts": ["En route to the Coromoto shrine in",
               "Guanare; the convoy continued."],
     "source": "Sat 5 Dec · Reuters · AFP",
     "kind": "machado"},
    {"num": 10, "grade": "OFFICIAL", "kicker": "CHINA · SPACE",
     "badge": "FIRST SAMPLE",
     "headline": "China touches an asteroid",
     "facts": ["Tianwen-2 samples Kamo'oalewa,",
               "the smallest body ever sampled."],
     "source": "Sat 5 Dec · CNSA · SpaceNews",
     "kind": "asteroid"},
    {"num": 11, "grade": "CONFIRMED", "kicker": "UAE · FORMULA 1",
     "badge": "1:23.956",
     "headline": "Hadjar takes first F1 pole at Abu Dhabi",
     "facts": ["Beats Antonelli by 0.117; Russell 3rd;",
               "the race is Sunday."],
     "source": "Sat 5 Dec · Formula1.com · Reuters",
     "kind": "hadjar"},
    {"num": 12, "grade": "CONFIRMED", "kicker": "ENGLAND · FOOTBALL",
     "badge": "3–0",
     "headline": "Chelsea beat 10-man Liverpool 3–0",
     "facts": ["Caicedo 17', Emegha 82', Estevao 87';",
               "Barcola sent off on 60'."],
     "source": "Sat 5 Dec · Reuters · Guardian",
     "kind": "chelsea"},
    {"num": 13, "grade": "CONFIRMED", "kicker": "BOLIVIA · UNREST",
     "badge": "DAY SIX",
     "headline": "Diesel strike hits day six nationwide",
     "facts": ["Strike began 30 Nov; union left talks",
               "4 Dec; roadblocks in Santa Cruz."],
     "source": "Sat 5 Dec · Reuters · Infobae",
     "kind": "bolivia"},
]

PANEL_W = 196
PANEL_H = 120
PANEL_GAP = 6
PANEL_Y0 = 386


def build_one_panel(draw, x, y, spec):
    draw.rectangle([x, y, x + PANEL_W, y + PANEL_H], fill=PAPER,
                   outline=RULE, width=1)
    kind = spec["kind"]
    ill = (x, y, x + PANEL_W, y + 48)
    if kind == "gambia":
        paint_gambia(draw, ill)
    elif kind == "doha":
        paint_doha(draw, ill)
    elif kind == "nigeria":
        paint_nigeria(draw, ill)
    elif kind == "gaza":
        paint_gaza(draw, ill)
    elif kind == "houthi":
        paint_houthi(draw, ill)
    elif kind == "machado":
        paint_machado(draw, ill)
    elif kind == "asteroid":
        paint_asteroid(draw, ill)
    elif kind == "hadjar":
        paint_hadjar(draw, ill)
    elif kind == "chelsea":
        paint_chelsea(draw, ill)
    elif kind == "bolivia":
        paint_bolivia(draw, ill)
    number_badge(draw, x + 10, y + 10, spec["num"], radius=8)
    data_badge(draw, x + PANEL_W - 4, y + 4, spec["badge"])
    draw.text((x + 5, y + 51), spec["kicker"], font=sans_b(8), fill=CRIMSON)
    draw_wrapped(draw, x + 5, y + 61, spec["headline"], sans_b(12),
                 NAVY, PANEL_W - 10, 13, max_lines=2)
    fact_face = sans(9)
    for i, line in enumerate(spec["facts"]):
        draw.text((x + 5, y + 88 + i * 10), line, font=fact_face, fill=BODY)
    draw.text((x + 5, y + 109), spec["source"], font=sans(7), fill=MUTED)
    grade_chip(draw, x + PANEL_W - 4, y + 108, spec["grade"])


def build_panels(draw):
    for row in range(2):
        for col in range(5):
            spec = PANELS[row * 5 + col]
            x = MARGIN + col * (PANEL_W + PANEL_GAP)
            y = PANEL_Y0 + row * (PANEL_H + PANEL_GAP)
            build_one_panel(draw, x, y, spec)


# --- map + ALSO (stories 14-35) ------------------------------------------------
ALSO = [
    (14, "CLAIM", "IRAN — IRGC claims 5 tankers caught fire in Gulf (IRGC)"),
    (15, "CONFIRMED", "GLOBAL — Bitcoin crashes to $40,782; $4.3B gone (CoinDesk)"),
    (16, "CONFIRMED", "USA — Trump names Waltz press secretary (Reuters)"),
    (17, "OFFICIAL", "INDIA — SpiceJet halts scheduled flights (SpiceJet)"),
    (18, "CONFIRMED", "INDONESIA — Army flies 3 Hercules to airlift Wamena (Antara)"),
    (19, "REPORTED", "SOUTH AFRICA — Gales fell lighthouse, KwaZulu-Natal (IOL)"),
    (20, "CONFIRMED", "GERMANY — Schick treble, Leverkusen 3–1 Gladbach (Reuters)"),
    (21, "CONFIRMED", "WORLD — MI6 warns of catastrophic AI risks (Guardian)"),
    (22, "OFFICIAL", "DR CONGO — West: rebels must halt push on Uvira (US State)"),
    (23, "CONFIRMED", "NEW ZEALAND — Recounts keep Labour seats (Reuters)"),
    (24, "CONFIRMED", "BRAZIL — Court nears OK of law to cut Bolsonaro term (AJ)"),
    (25, "CONFIRMED", "UGANDA — Bus crash kills 10 in Kassanda (Uganda Police)"),
    (26, "CONFIRMED", "USA — SpaceX launches NROL-132; F9 lands (SpaceX)"),
    (27, "CONFIRMED", "AUSTRALIA — Sydney cools after 40°C heatwave peak (BoM)"),
    (28, "CONFIRMED", "FRANCE — Tourist visas for Russians halved (Reuters)"),
    (29, "CONFIRMED", "GERMANY — AfD seeks its first state premier (Reuters)"),
    (30, "REPORTED", "BELGIUM — De Wever calls coalition talks (Reuters)"),
    (31, "CONFIRMED", "GREECE — Tax portal goes offline after cyberattack (BBC)"),
    (32, "CONFIRMED", "ITALY — Meloni pledges €2.5B energy-bill relief (Bloomberg)"),
    (33, "CONFIRMED", "EUROPE — EU, NATO, Kyiv urge Russia to talk (Reuters)"),
    (34, "CONFIRMED", "ENGLAND — Man Utd 3–1 Coventry; Pochettino first win (IANS)"),
    (35, "CONFIRMED", "SCIENCE — MH370 search to resume, 12 years on (Bernama)"),
]


def build_map_and_also(draw):
    y0 = 638
    # --- map (left) ---
    mx = MARGIN
    draw.text((mx, y0 + 2), "WHERE IT HAPPENED · PINS 1–13 + ALSO DOTS",
              font=sans_b(10), fill=NAVY)
    paint_map(draw, (mx, y0 + 18, mx + 330, y0 + 192))
    draw.rectangle([mx, y0 + 18, mx + 330, y0 + 192], outline=RULE, width=1)
    legend_face = sans(8)
    draw.text((mx, y0 + 196), MAP_LEGEND[0], font=legend_face, fill=BODY)
    draw.text((mx, y0 + 207), MAP_LEGEND[1], font=legend_face, fill=BODY)
    draw.text((mx, y0 + 218), "10 SPACE — Kamo'oalewa (no ground pin).",
              font=legend_face, fill=MUTED)
    # dots legend: coloured squares + short region labels
    lx = mx
    ly = y0 + 229
    draw.text((lx, ly), "DOTS = ALSO:", font=sans_b(8), fill=BODY)
    lx += text_width(sans_b(8), "DOTS = ALSO:") + 6
    for region, label in (("EU", "EU"), ("NA", "N.AM"), ("AS", "ASIA"),
                          ("AF", "AFR"), ("ME", "M.EAST"), ("SA", "S.AM"),
                          ("OC", "OCE")):
        draw.rectangle([lx, ly + 1, lx + 8, ly + 9],
                       fill=REGION_COLORS[region])
        lx += 11
        draw.text((lx, ly), label, font=legend_face, fill=BODY)
        lx += text_width(legend_face, label) + 8
    # --- ALSO (right) ---
    ax = MARGIN + 340
    draw.text((ax, y0 + 2), "ALSO ON SATURDAY 5 DECEMBER · 22 MORE",
              font=sans_b(11), fill=NAVY)
    draw.line([(ax, y0 + 17), (PAGE_W - MARGIN, y0 + 17)], fill=NAVY, width=1)
    rows_top = y0 + 22
    row_h = (890 - rows_top) / 11.0
    col_w = (PAGE_W - MARGIN - ax - 10) / 2.0
    for idx, (number, grade, text) in enumerate(ALSO):
        col = 0 if idx < 11 else 1
        row = idx % 11
        cx = ax + col * (col_w + 10)
        ry = rows_top + row * row_h
        grade_square(draw, cx, ry + 1, grade, size=12, height=10)
        # Rank 1 winner style (Rendi, 6 Des ~10:44 WIB, "dari ketebalannya"):
        # ONLY the location is bold; the rest is regular weight. (Before:
        # whole line bold.) Split "LOC — rest" at the first em dash; draw
        # the bold head then the regular tail right after it.
        if " — " in text:
            loc, rest = text.split(" — ", 1)
            rest = " — " + rest
        else:
            loc, rest = text, ""
        # Uniform ALSO thickness (fix 6 Dec ~19:15 WIB, Rendi: "perbaiki
        # semuanya"): EVERY row is size 10 — no shrink-to-fit. The old
        # loop started at 12 and shrank to 9, so the 22 rows rendered in
        # 4 different sizes (cap height 10px vs 5px). The three longest
        # rows (#19/#20/#34) were shortened in the ALSO list above so
        # all 22 fit at 10 against the 309-unit column limit (measured
        # with text_width, not guessed).
        size = 10
        fb, fr = sans_b(size), sans(size)
        head = "%d. %s" % (number, loc)
        draw.text((cx + 16, ry), head, font=fb, fill=BODY)
        draw.text((cx + 16 + text_width(fb, head), ry), rest, font=fr, fill=BODY)


# --- DATE CHECK + footer -------------------------------------------------------
def build_date_check(draw):
    y0, y1 = 890, 972
    draw.rectangle([MARGIN, y0, PAGE_W - MARGIN, y1], fill=(255, 248, 240),
                   outline=CRIMSON, width=2)
    draw.text((MARGIN + 6, y0 + 4), "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT",
              font=sans_b(9), fill=CRIMSON)
    face = sans(9)
    prev_days = (
        "F-16 down (4 Dec) · Fujian fire Fri night (4 Dec) · "
        "Sarov blast Thu (3 Dec) · Bolton sentenced (4 Dec) · US payrolls "
        "−6,000 (4 Dec) · WHO meningitis warning (4 Dec) · Holiday pardon "
        "(4 Dec) · Havana leaflets (4 Dec) · Ethiopia overhaul "
        "(3 Dec) · Kyiv mall strike (3 Dec) · Nauru HIV tests (1 Dec) · "
        "India 850-seat bill (6 Dec) · Sydney heat peaked Fri (4 Dec) · "
        "TSMC 5th fab (4 Dec) · Qwen4 released (4 Dec) · "
        "Shiveluch eruption (4 Dec) · St. Louis fire "
        "(4 Dec) · Beirut grenade (3–4 Dec) · Nvidia 10-Q miss "
        "(4 Dec) · Tunisia boat sinks (4 Dec) · Princeton freed "
        "(3 Dec) · HIV shot in Zambia (25 Nov)")
    not_yet = (
        "Waltz starts 1 Jan 2027 · Tianwen-2 samples reach Earth Nov 2027 · "
        "Lagarde WEF chair starts ~Mar 2027 · Fed meets 9 Dec · Abu Dhabi "
        "GP race is Sunday (Hadjar pole is Saturday qualifying) · Gambia "
        "results due Sunday · MH370 search resumes Sunday")
    on_page = ("Nigeria toll reported Sat, attacks Thu–Fri · Waltz named "
               "Fri night US, Sat UTC")
    used = draw_labeled_lines(draw, MARGIN + 6, y0 + 16, "PREVIOUS DAYS: ",
                              prev_days, face, CONTENT_W - 12, 11, CRIMSON,
                              BODY)
    used += draw_labeled_lines(draw, MARGIN + 6, y0 + 16 + used * 11,
                               "NOT YET: ",
                               not_yet, face, CONTENT_W - 12, 11, CRIMSON,
                               BODY)
    draw_labeled_lines(draw, MARGIN + 6, y0 + 16 + used * 11,
                       "ON THIS PAGE: ",
                       on_page, face, CONTENT_W - 12, 11, CRIMSON, BODY)


def build_footer(draw):
    y = 976
    items = [("OFFICIAL", "the authority's own word/count"),
             ("CONFIRMED", "two or more outlets agree"),
             ("REPORTED", "one outlet"),
             ("CLAIM", "one side's word, unverified")]
    x = MARGIN
    word_face = sans_b(8)
    def_face = sans(8)
    for grade, definition in items:
        draw.rectangle([x, y, x + 8, y + 8], fill=GRADE_FILL[grade])
        x += 11
        draw.text((x, y), grade, font=word_face, fill=GRADE_FILL[grade])
        x += text_width(word_face, grade) + 3
        draw.text((x, y), definition, font=def_face, fill=BODY)
        x += text_width(def_face, definition) + 4
        draw.text((x, y), "·", font=def_face, fill=MUTED)
        x += text_width(def_face, "·") + 8
    draw.text((MARGIN, y + 12), "HOW SURE: every story above carries its "
              "grade. All times UTC. Drawn in code, no photos.",
              font=def_face, fill=MUTED)
    tail = "Pictures are drawings, not photos."
    draw.text((PAGE_W - MARGIN - text_width(def_face, tail), y + 12), tail,
              font=sans_b(8), fill=NAVY)


# --- main ----------------------------------------------------------------------
def main():
    full = Image.new("RGB", (PAGE_W * SCALE, PAGE_H * SCALE), CREAM)
    draw = ScaledDraw(ImageDraw.Draw(full), full)
    build_topbar(draw)
    build_masthead(draw)
    build_numbers_strip(draw)
    build_timeline_strip(draw)
    build_heroes(draw)
    build_panels(draw)
    build_map_and_also(draw)
    build_date_check(draw)
    build_footer(draw)
    image = full.resize((PAGE_W, PAGE_H), Image.LANCZOS)
    image.save(OUT_PATH, format="PNG")


if __name__ == "__main__":
    main()
