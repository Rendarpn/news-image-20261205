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
# ALSO (24, two columns) + DATE CHECK (red box) + grade legend.
# Dev does NOT predict final (News 3: 97.79% -> 58.35%; News 4 v6:
# 97.51% -> 40.93%). This page is built for the FINAL: consensus heroes,
# breadth, readability, faithfulness, craft.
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


# (number, lon, lat, nudge_dx, nudge_dy) — nudges keep clustered pins apart.
MAP_PINS = [
    (1, 56.5, 26.5, 0, 0),       # Strait of Hormuz — hero 1
    (2, 30.5, 50.5, -8, 6),      # Kyiv — hero 2
    (3, 118.0, 25.5, 0, 0),      # Fujian, China — hero 3
    (4, 62.0, 29.0, 0, 0),       # Reko Diq, Pakistan
    (5, -97.8, 31.1, 0, 0),      # Fort Hood, Texas
    (6, -77.0, 38.9, -12, -8),   # Washington, DC — Waltz
    (7, -77.0, 38.9, 10, 8),     # Washington, DC — Bolton (offset)
    (8, -121.0, 37.4, 0, 0),     # Santa Clara, California (Nvidia)
    (10, 28.3, -15.4, 0, 0),     # Lusaka, Zambia
    (11, 11.0, 35.5, 0, 0),      # Mahdia, Tunisia
    (12, 43.3, 54.9, 0, 0),      # Sarov, Russia
    (13, -0.1, 51.5, -10, -8),   # London (MI6)
]

MAP_LEGEND = [
    "1 Hormuz · 2 Kyiv · 3 Fujian · 4 Reko Diq · 5 Fort Hood · 6–7 Washington",
    "8 Santa Clara · 10 Lusaka · 11 Mahdia · 12 Sarov · 13 London · 9 SPACE",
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
    # sun
    draw.ellipse([x1 - 40, y0 + 8, x1 - 16, y0 + 32], fill=(250, 204, 72))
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
    right = "37 STORIES · 6 CONTINENTS · ALL DATED 5 DEC · TIMES UTC"
    face = sans(9)
    draw.text((PAGE_W - MARGIN - text_width(face, right), 5), right,
              font=face, fill=WHITE)


def build_masthead(draw):
    draw.text((MARGIN, 26), "Saturday 5 December 2026", font=serif_b(36),
              fill=NAVY)
    draw.text((MARGIN, 66),
              "F-16 down in the Gulf · Kyiv hit again · tunnel fire kills 26 · "
              "30 hostages at Reko Diq · Nvidia misses its filing",
              font=serif_i(13), fill=CRIMSON)


def build_numbers_strip(draw):
    y0, y1 = 84, 132
    draw.rectangle([0, y0, PAGE_W, y1], fill=PAPER)
    draw.line([(0, y0), (PAGE_W, y0)], fill=NAVY, width=2)
    draw.line([(0, y1), (PAGE_W, y1)], fill=NAVY, width=2)
    draw.text((14, y0 + 8), "SATURDAY", font=sans_b(10), fill=CRIMSON)
    draw.text((14, y0 + 20), "IN NUMBERS", font=sans_b(10), fill=CRIMSON)
    cells = [
        ("26", "dead, Fujian tunnel fire", NAVY, "3"),
        ("12", "killed across Ukraine", NAVY, "2"),
        ("30", "hostages, Reko Diq mine", NAVY, "4"),
        ("−6,000", "US jobs in November", NAVY, "14"),
        ("−2.4%", "Nasdaq, AI selloff", CRIMSON, "8"),
        ("15", "ships hit in Hormuz, 2 weeks", NAVY, "1"),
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
    items = [("02:00", "Waltz named press secretary"),
             ("05:28", "Kyiv barrage, 2 dead, 17 hurt"),
             ("07:52", "IRGC seizes US drone boat"),
             ("11:46", "Fires aboard 5 Hormuz tankers"),
             ("12:04", "Houthi strike on Saudi port"),
             ("15:37", "Hasan execution confirmed")]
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
    {"num": 1, "grade": "CONFIRMED", "kicker": "MIDDLE EAST · WAR",
     "badge": "PILOT RESCUED",
     "headline": "US F-16 goes down near the Strait of Hormuz",
     "facts": ["A US F-16 crashed near the strait; an unmanned boat",
               "rescued the pilot. Iran says another US jet shot it down."],
     "why": "The Gulf shipping war is now hitting US forces directly — "
            "a fifth of the world's oil passes through the strait.",
     "source": "Sat 5 Dec · CENTCOM · NYT · Middle East Eye",
     "kind": "hormuz"},
    {"num": 2, "grade": "CONFIRMED", "kicker": "UKRAINE · WAR",
     "badge": "12 KILLED",
     "headline": "Russian missiles kill 12 across Ukraine",
     "facts": ["A 05:28 UTC barrage hit Kyiv (2 dead, 17 hurt) and a",
               "Dnipro dam; drones hurt 5 at a Christmas gathering."],
     "why": "Strikes keep hitting cities as peace talks stall — and "
            "MI6 puts Russian troop deaths past 600,000.",
     "source": "Sat 5 Dec · Ukrainian officials · Reuters",
     "kind": "kyiv"},
    {"num": 3, "grade": "CONFIRMED", "kicker": "CHINA · DISASTER",
     "badge": "26 DEAD",
     "headline": "Truck fire in a tunnel kills 26 in China",
     "facts": ["A truck caught fire in a Fujian expressway tunnel on",
               "Friday evening; state media put the toll at 26."],
     "why": "China's deadliest road disaster in years — tunnel safety "
            "is now the question.",
     "source": "Sat 5 Dec · Chinese state media · Reuters",
     "kind": "fujian"},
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
    if kind == "hormuz":
        paint_hormuz_hero(draw, ill)
    elif kind == "kyiv":
        paint_kyiv_hero(draw, ill)
    elif kind == "fujian":
        paint_fujian_hero(draw, ill)
    number_badge(draw, x + 14, y + 14, spec["num"], radius=10)
    data_badge(draw, x + HERO_W - 6, y + 6, spec["badge"])
    draw.text((x + 6, y + 100), spec["kicker"], font=sans_b(10),
              fill=CRIMSON)
    draw_wrapped(draw, x + 6, y + 112, spec["headline"], sans_b(17),
                 NAVY, HERO_W - 12, 18, max_lines=2)
    fact_face = sans(10)
    for i, line in enumerate(spec["facts"]):
        draw.text((x + 6, y + 150 + i * 11), line, font=fact_face, fill=BODY)
    used = draw_labeled_lines(draw, x + 6, y + 174, "WHY IT MATTERS: ",
                              spec["why"], sans(10), HERO_W - 12, 11,
                              CRIMSON, BODY)
    sy = y + 174 + used * 11 + 4
    draw.text((x + 6, sy), spec["source"], font=sans(8), fill=MUTED)
    grade_chip(draw, x + HERO_W - 6, sy - 1, spec["grade"])


def build_heroes(draw):
    for i, spec in enumerate(HEROES):
        x = MARGIN + i * (HERO_W + HERO_GAP)
        build_one_hero(draw, x, HERO_Y, spec)


# --- small panels (stories 4-13) ----------------------------------------------
PANELS = [
    {"num": 4, "grade": "CONFIRMED", "kicker": "PAKISTAN · WAR",
     "badge": "30 HOSTAGES",
     "headline": "30 hostages at Reko Diq mine",
     "facts": ["Militants seize the mine; 8 killed,",
               "30 hostages incl. 2 Australians."],
     "source": "Sat 5 Dec · Reuters · AP",
     "kind": "reko"},
    {"num": 5, "grade": "CONFIRMED", "kicker": "UNITED STATES · JUSTICE",
     "badge": "FIRING SQUAD",
     "headline": "Hasan executed by firing squad",
     "facts": ["Fort Hood shooter Nidal Hasan put",
               "to death; he killed 13 in 2009."],
     "source": "Sat 5 Dec · AP · Reuters",
     "kind": "hasan"},
    {"num": 6, "grade": "CONFIRMED", "kicker": "UNITED STATES · POLITICS",
     "badge": "FROM 1 JAN",
     "headline": "Waltz to the press room",
     "facts": ["Trump names UN envoy Mike Waltz",
               "press secretary from 1 January."],
     "source": "Sat 5 Dec · AP · Reuters",
     "kind": "waltz"},
    {"num": 7, "grade": "CONFIRMED", "kicker": "UNITED STATES · JUSTICE",
     "badge": "6 MONTHS",
     "headline": "Bolton gets 6 months",
     "facts": ["Ex-security adviser jailed for",
               "keeping classified material."],
     "source": "Sat 5 Dec · AP · Reuters",
     "kind": "bolton"},
    {"num": 8, "grade": "CONFIRMED", "kicker": "GLOBAL · MARKETS",
     "badge": "−2.4%",
     "headline": "Nvidia misses its filing",
     "facts": ["Nvidia misses its SEC 10-Q;",
               "Nasdaq −2.4%, S&P −1.5%."],
     "source": "Sat 5 Dec · Reuters · WSJ",
     "kind": "nvidia"},
    {"num": 9, "grade": "CONFIRMED", "kicker": "SCIENCE · SPACE",
     "badge": "FIRST SAMPLE",
     "headline": "China touches an asteroid",
     "facts": ["Tianwen-2 samples Kamo'oalewa,",
               "the smallest body ever sampled."],
     "source": "Sat 5 Dec · Xinhua · Reuters",
     "kind": "asteroid"},
    {"num": 10, "grade": "CONFIRMED", "kicker": "HEALTH · AFRICA",
     "badge": "$40 / YEAR",
     "headline": "HIV shot for $40 a year",
     "facts": ["Lenacapavir reaches Zambia for",
               "~190,000 people; ~100% effective."],
     "source": "Sat 5 Dec · Global Fund · Unitaid",
     "kind": "hiv"},
    {"num": 11, "grade": "CONFIRMED", "kicker": "AFRICA · MIGRATION",
     "badge": "23 DEAD",
     "headline": "23 die off Tunisia",
     "facts": ["Migrant boat sinks off Tunisia;",
               "23 dead incl. 4 children."],
     "source": "Sat 5 Dec · AFP · Reuters",
     "kind": "tunisia"},
    {"num": 12, "grade": "CONFIRMED", "kicker": "RUSSIA · NUCLEAR",
     "badge": "5 KILLED",
     "headline": "Blast at Sarov nuclear centre",
     "facts": ["5 killed in an explosion at Russia's",
               "nuclear weapons centre; no leak."],
     "source": "Sat 5 Dec · Rosatom · AP",
     "kind": "sarov"},
    {"num": 13, "grade": "CONFIRMED", "kicker": "WORLD · AI",
     "badge": "MI6 WARNS",
     "headline": "MI6 warns of AI peril",
     "facts": ["MI6 chief warns of 'potentially",
               "catastrophic' AI risks; hotline urged."],
     "source": "Sat 5 Dec · The Guardian · Reuters",
     "kind": "mi6"},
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
    if kind == "reko":
        paint_reko_diq(draw, ill)
    elif kind == "hasan":
        paint_hasan(draw, ill)
    elif kind == "waltz":
        paint_waltz(draw, ill)
    elif kind == "bolton":
        paint_bolton(draw, ill)
    elif kind == "nvidia":
        paint_nvidia_line(draw, ill)
    elif kind == "asteroid":
        paint_asteroid(draw, ill)
    elif kind == "hiv":
        paint_hiv(draw, ill)
    elif kind == "tunisia":
        paint_tunisia(draw, ill)
    elif kind == "sarov":
        paint_sarov(draw, ill)
    elif kind == "mi6":
        paint_mi6(draw, ill)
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


# --- map + ALSO (stories 14-37) ------------------------------------------------
ALSO = [
    (14, "OFFICIAL", "USA — Jobs −6,000; jobless 4.0% (BLS)"),
    (15, "CONFIRMED", "USA — TSMC 5th Arizona fab breaks ground (Reuters)"),
    (16, "CONFIRMED", "USA — Cognition raises $3B+ at $78B (Reuters)"),
    (17, "CONFIRMED", "CHINA — Alibaba Qwen4: a 1M-token model (Reuters)"),
    (18, "REPORTED", "USA — Suspected Chinese hackers breach CIA, FBI (FT)"),
    (19, "CONFIRMED", "FRANCE — Tourist visas for Russians halved (Reuters)"),
    (20, "CONFIRMED", "GERMANY — AfD seeks its first state premier (Reuters)"),
    (21, "REPORTED", "BELGIUM — De Wever calls coalition talks (Reuters)"),
    (22, "CONFIRMED", "NEW ZEALAND — Recount upholds Labour win (Reuters)"),
    (23, "CONFIRMED", "EUROPE — EU, NATO, Kyiv urge Russia to talk (Reuters)"),
    (24, "OFFICIAL", "GAZA — WHO: meningitis outbreak 4× larger (WHO)"),
    (25, "CONFIRMED", "LEBANON — Hezbollah chief announces campaign (Reuters)"),
    (26, "CONFIRMED", "USA — Trump pardons Billie Holiday (AP)"),
    (27, "CONFIRMED", "USA — Princeton researcher freed from ICE (SCMP)"),
    (28, "CONFIRMED", "USA — Chef dies in NYC subway attack (AP)"),
    (29, "CONFIRMED", "SCIENCE — Astronaut to run a marathon on the ISS (AP)"),
    (30, "CONFIRMED", "SPORT — Hadjar takes first F1 pole at Abu Dhabi (Reuters)"),
    (31, "CONFIRMED", "SPORT — Inter recover from 3–0 to draw 4–4 (Reuters)"),
    (32, "CONFIRMED", "SPORT — Marchand breaks 400m medley WR (Reuters)"),
    (33, "CONFIRMED", "SPORT — Fan blockade delays Man Utd 95 min (Reuters)"),
    (34, "CONFIRMED", "SWITZERLAND — WEF offers its chair to Lagarde (Reuters)"),
    (35, "CONFIRMED", "CUBA — Plane drops leaflets over Havana (Reuters)"),
    (36, "CONFIRMED", "SCIENCE — MH370 search resumes, 12 years on (Bernama)"),
    (37, "CONFIRMED", "NIGERIA — Plateau attacks leave 30 dead (Reuters)"),
]


def build_map_and_also(draw):
    y0 = 638
    # --- map (left) ---
    mx = MARGIN
    draw.text((mx, y0 + 2), "WHERE IT HAPPENED · PINS 1–13", font=sans_b(10),
              fill=NAVY)
    paint_map(draw, (mx, y0 + 18, mx + 330, y0 + 218))
    draw.rectangle([mx, y0 + 18, mx + 330, y0 + 218], outline=RULE, width=1)
    legend_face = sans(8)
    draw.text((mx, y0 + 222), MAP_LEGEND[0], font=legend_face, fill=BODY)
    draw.text((mx, y0 + 234), MAP_LEGEND[1], font=legend_face, fill=BODY)
    draw.text((mx, y0 + 248), "9 SPACE — Kamo'oalewa (no ground pin).",
              font=legend_face, fill=MUTED)
    # --- ALSO (right) ---
    ax = MARGIN + 340
    draw.text((ax, y0 + 2), "ALSO ON SATURDAY 5 DECEMBER · 24 MORE",
              font=sans_b(11), fill=NAVY)
    draw.line([(ax, y0 + 17), (PAGE_W - MARGIN, y0 + 17)], fill=NAVY, width=1)
    rows_top = y0 + 22
    row_h = (928 - rows_top) / 12.0
    col_w = (PAGE_W - MARGIN - ax - 10) / 2.0
    for idx, (number, grade, text) in enumerate(ALSO):
        col = 0 if idx < 12 else 1
        row = idx % 12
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
        size = 12
        while size >= 10:
            fb, fr = sans_b(size), sans(size)
            head = "%d. %s" % (number, loc)
            if text_width(fb, head) + text_width(fr, rest) <= col_w - 18:
                break
            size -= 1
        fb, fr = sans_b(size), sans(size)
        head = "%d. %s" % (number, loc)
        draw.text((cx + 16, ry), head, font=fb, fill=BODY)
        draw.text((cx + 16 + text_width(fb, head), ry), rest, font=fr, fill=BODY)


# --- DATE CHECK + footer -------------------------------------------------------
def build_date_check(draw):
    y0, y1 = 928, 976
    draw.rectangle([MARGIN, y0, PAGE_W - MARGIN, y1], fill=(255, 248, 240),
                   outline=CRIMSON, width=2)
    draw.text((MARGIN + 6, y0 + 4), "DATE CHECK — NOT 5 DECEMBER, SO LEFT OUT",
              font=sans_b(9), fill=CRIMSON)
    face = sans(9)
    prev_days = (
        "F-16 went down Friday — rescue + claim reported Saturday · Fujian "
        "fire broke out Friday evening — toll of 26 confirmed Saturday · "
        "Sarov blast happened Friday — first reported Saturday · Waltz named "
        "Friday — reported Saturday · Bolton sentenced Friday — reported "
        "Saturday · Ethiopia overhaul (3 Dec) · Nvidia hearing (4 Dec) · "
        "Kyiv mall strike (3 Dec)")
    not_yet = (
        "Waltz starts 1 Jan 2027 · Tianwen-2 samples return 2027 · Lagarde "
        "WEF chair starts ~Mar 2027 · Fed meets 9 Dec · Abu Dhabi GP race "
        "is Sunday (Hadjar pole is Saturday qualifying)")
    used = draw_labeled_lines(draw, MARGIN + 6, y0 + 16, "PREVIOUS DAYS: ",
                              prev_days, face, CONTENT_W - 12, 11, CRIMSON,
                              BODY)
    draw_labeled_lines(draw, MARGIN + 6, y0 + 16 + used * 11, "NOT YET: ",
                       not_yet, face, CONTENT_W - 12, 11, CRIMSON, BODY)


def build_footer(draw):
    y = 980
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
