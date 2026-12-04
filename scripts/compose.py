#!/usr/bin/env python3
"""Compose the news-image-20261203 entry: 6 text-free editorial panels +
programmatic masthead + caption bars -> 1024x1024 entry.png + 300px preview.

Build-time tool only (not part of the graded program). Reads the six raw
panels from ../panels/, crops them to their slots, and draws ALL text
programmatically with real fonts — the image generator never renders text.

Layout (1024x1024): masthead 0..136 (#0F172A + 4px crimson rule), grid
12px outer margin, 8px gutters. Row 1: 348px (496/496, v4: was 500/492 —
centre gutter now x 508-516 on all three rows). Rows 2-3: 250px
(496/496). Caption bars: 80px (heroes) / 65px (v6: was 76px — the solid
bar ate 30.4% of Rows 2-3 height; 65px is 26% and buys 11px of art
clearance). SOLID navy ink (#0F172A, alpha 255; v5: was a 110->232
gradient — the gradient let light art bleed through at the bar top,
Canada eyebrow 6.23:1), eyebrow 23px bold #FBBF24 + headline FIXED 27px
bold white (v6: was 28px auto-fit to 26px — unified size, >= 24px
margin on every headline). Headlines are geographically self-contained
in v5 (place name in every headline; Hormuz attributed as an Iran/IRGC
claim) and de-duplicated vs their eyebrow in v6 (zero shared words).
v6 (Audit #6 Fixes #2+#3): Kyiv demoted Hormuz from the top-left hero
slot (swap — no Dec 3 Africa/LatAm story exists in the kit's sources,
so the swap is the documented fallback); Rows 2-3 bars 76 -> 65px;
kicker ochre -> amber (10.69:1); Canada chart clarified (rising
arrow + goal flag removed, line ends flat below the target line).
v7 (Audit #7 Fixes #1-#3): Hormuz row REPLACED by a corroborated Dec 3
Venezuela story (González returns from exile — CC BY photo from the
Aug 12 2024 campaign, used as an illustrative portrait, not a Dec 3
photo); Kyiv casualty fix (4 dead, 26 hurt); Gaza eyebrow shortened
to "WINTER CRISIS • AID"; Canada headline reworded ("set to miss")
+ red X enlarged; the Hormuz mine surgery is deleted with the panel.
v8 (Audit #8 Fixes #2+#3): Venezuela re-cropped tighter (González +
flag, MUD/Unidad banner text excluded — see VENEZUELA_CROP); Canada
red X shrunk to the audit's 350-450px range (v7 overshot to 657px);
Papua casualty fix (at least 38, Dec 3 Amnesty/Coordinating Ministry
figure — was "at least 37"); caption bars harmonized to 65px on all
six panels (Row 1 was 80px); lossless recompression attempt to
under ~440KB.
v9 (Audit #9 Fix #2): caption-bar text offsets lifted (eyebrow +9 ->
+2, headline +34 -> +25) — the v8 offsets put the headline LINE BOX
at bar_top+42..bar_top+69, 4px past the 65px bar bottom (and 1-4px
past on Rows 2-3, where the same offsets predated the 80->65px
harmonization); the probe now asserts bar containment.
v10 (Audit #10 Fix #3): micro-legibility at 300px — eyebrow 23 -> 25px
(measured: 24px gives NO ink-height gain, still 17px ink, just shifted
down 1px; 25px lifts ink 17 -> 18px, 5.0 -> 5.3px at 300px) and headline
word spaces widened +2px (natural space 7.02px -> 9.02px, 2.06 -> 2.64px
at 300px; +3px was rejected — Kyiv would hit 442.2px vs the 444px cap,
1.8px slack). Headlines are now drawn word-by-word via
headline_layout() so the widened spaces are the compositor's own
geometry, which the probe imports and asserts.
v11 (Audit #11 Fixes #2+#3 + Kyiv correction): Kyiv casualty fix
("4 dead, 26 hurt" -> "4 dead, 12 hurt" — AP, citing the Kyiv City
Military Administration: the Oasis mall strike killed 4 and wounded
12; 26 is the Obolonskyi DISTRICT injured figure, 31 is two districts,
5/23 is the Kyiv city total); EYEBROW_DY 2 -> 1 (the v10 25px eyebrow
tightened the eyebrow/headline box gap to 4px; +1 restores a 5px gap);
Path B Axis-5 cohesion — the Aug 2024 Venezuela PHOTO is replaced by
a generated editorial illustration in the same gouache/screenprint
style as the other five panels (homecoming: González at the arrival
gate, arms raised, crowd + tricolor flag), so all six panels are now
one illustration system and the archival-date mismatch is gone. The
photo is retired to lab/v10-venezuela-photo.webp; the Venezuela slot
now uses the centre crop like every other panel (the fixed
VENEZUELA_CROP window was photo-specific and is deleted).
v13 (Audit #13 Fixes #1+#3): 300px thumbnail focal-hierarchy
re-balance — Gaza foreground luminance lift (gamma lift, ramped to
the bottom, so the tents/floodwater read at 300px without washing
out the storm top); Canada leaf re-generated smaller (left half
only, open sky right — the compositor-drawn chart leads); Papua
re-generated with the map higher and sea margin below (CROP_DY tuned
so the main-landmass clearance lands 12-16px, ring stays visible);
headline word spacing +2.5px Kyiv / +3.5px Papua (fractional extra
now supported — headline_layout() already works in float space).
v14 (Audit #14 Fixes #1+#2): harmonize Bitcoin luminance (65 ->
82-90, gamma lift 0.82 -> 0.60) + restore Canada/Gaza palette
margin to >= 92% (palette pull: off-palette pixels nudged 35% toward
the nearest brand colour, pre-quantization — the v13 luminance work
traded palette margin for focal hierarchy); headline micro-crowding
relief — Kyiv trimmed to "Kyiv mall hit: 4 dead, 12 hurt" and Gaza
to "Gaza rains flood 20,000+ tents" so all widened widths land
<= 425px at >= 3.0px spacing (Papua +2.8px = 425.0px exactly — its
411px natural width makes >= 3.0px and <= 425px mutually exclusive);
Papua map lifted 8px (CROP_DY -130 -> -122) so the tail tip clears
>= 8px.
"""
import argparse
import glob
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(os.path.dirname(HERE))
PANELS_DIR = os.path.join(WORKSPACE, "panels")
REPO = os.path.dirname(HERE)
OUT_PNG = os.path.join(REPO, "entry.png")
OUT_PREVIEW = os.path.join(REPO, "artifacts", "preview-300px.png")

NAVY = (15, 23, 42)
CREAM = (245, 240, 230)
CRIMSON = (200, 50, 43)
OCHRE = (217, 138, 43)
AMBER = (251, 191, 36)
WHITE = (255, 255, 255)

FONT_DATE = "/usr/share/fonts/truetype/noto/NotoSans-ExtraCondensedBold.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_SEMI = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"

# (slot, panel prefix, x, y, w, h, eyebrow, headline, bar height)
# v7: Hormuz row REPLACED by Venezuela (Audit #7 Fix #1 — the
# uncorroborated IRGC claim leaves the poster; the replacement is a
# corroborated Dec 3 story, Edmundo González returning to Venezuela
# after 27 months in exile, AP/DW/Al Jazeera/MercoPress/AFP). The
# Venezuela panel is a CC BY campaign photo (Aug 12 2024), used as an
# illustrative portrait like the other panels' illustrations — pure
# crop + caption, no raster surgery. Kyiv casualty fix (4 dead, 26
# hurt, KCMA/Obolon); Gaza eyebrow shortened; Canada headline
# reworded + red X enlarged. Eyebrow/headline copy de-duplicated:
# zero words shared between a panel's eyebrow and its headline.
# v8: Papua "at least 38" (Dec 3 Amnesty/Coordinating Ministry
# figure, was "at least 37"); caption bars harmonized to 65px on all
# six panels (Row 1 was 80px — Audit #8 Fix #3; 15px more art
# visible on Row 1, caption text 15px lower, same sizes).
PANELS = [
    ("kyiv", "panel-kyiv", 12, 148, 496, 348,
     "UKRAINE \u2022 CONFLICT", "Kyiv mall hit: 4 dead, 12 hurt", 65),
    ("venezuela", "panel-venezuela", 516, 148, 496, 348,
     "VENEZUELA \u2022 POLITICS", "Gonz\u00e1lez ends 27-month exile", 65),
    ("gaza", "panel-gaza", 12, 504, 496, 250,
     "WINTER CRISIS \u2022 AID", "Gaza rains flood 20,000+ tents", 65),
    ("papua", "panel-papua", 516, 504, 496, 250,
     "INDONESIA \u2022 UNREST", "Papua violence kills at least 38", 65),
    ("canada", "panel-canada", 12, 762, 496, 250,
     "OTTAWA \u2022 EMISSIONS", "Canada set to miss 2030 goal", 65),
    ("bitcoin", "panel-bitcoin", 516, 762, 496, 250,
     "GLOBAL MARKETS \u2022 FINANCE", "Bitcoin hits 2-year low", 65),
]

# Vertical crop-bias (px in source space) so key art survives the
# center-crop: bitcoin's coin sits near the source top, canada's leaf tip
# near the source top; shift those crop windows up.
# v13: papua -130 — the v13 Papua source sits the map higher with sea
# below; shifting the window up brings the map down in the frame so the
# main-landmass clearance lands ~12-16px (dy 0 left it ~55px, map too
# high, smoke band dominant) while the target ring (source y ~110)
# stays fully visible. Tuned by probe measurement, see STATUS-v13.md.
# v14: papua -122 — lift the map 8px (clearance 16 -> ~24px) so the
# eastern tail tip (lowest white ink, was 1px) clears >= 8px; the
# target ring stays fully visible (verified by 2x crop).
CROP_DY = {"bitcoin": -90, "canada": -40, "papua": -122}

# v11: the Aug 2024 Venezuela PHOTO is retired (lab/v10-venezuela-photo.webp)
# and replaced by a generated editorial illustration in the same style
# as the other five panels, so the Venezuela slot now uses the centre
# crop like every other panel. The v8 fixed crop window
# VENEZUELA_CROP = (120, 0, 761, 450) was photo-specific (it excluded
# the podium banner text at source y 455+) and is deleted with the photo.


# v10 (Audit #10 Fix #3): eyebrow size + headline word spacing.
# EYEBROW_SIZE 25 (was 23): measured with PIL — 24px gives NO ink-height
# gain (bbox (0,9,w,26), still 17px ink, just shifted down 1px and wider);
# 25px lifts ink 17 -> 18px (bbox (0,9,w,27)), 5.0 -> 5.3px at 300px.
# At 25px the eyebrow box is bar_top+11..bar_top+29 (top >= bar_top+8,
# 3px margin; 4px gap to the headline box top at bar_top+33) — containment
# holds. Longest eyebrow "GLOBAL MARKETS • FINANCE" is 356px at 25px vs
# 468px available. HEADLINE_SPACE_EXTRA +2px: the natural space advance
# at 27px is 7.02px (2.06px at 300px — the word-fusion floor); +2px
# makes it 9.02px (2.64px at 300px). +3px was rejected: Kyiv would reach
# 442.2px vs the 444px cap (1.8px slack); at +2px Kyiv is 436.2px.
EYEBROW_SIZE = 25
HEADLINE_SPACE_EXTRA = 2
# v13 (Audit #13 Fix #3): fractional spacing — Kyiv +2.5px (436.2 ->
# 439.2px, 4.8px below the 444px cap) and Papua +3.5px (426.0 ->
# 428.5px), to relieve the residual 300px word-fusion on those two
# headlines. headline_layout() already works in float space (space
# advance + extra, offsets are floats, PIL draws at float positions),
# so fractional extras need no code change — only these values.
# All others keep their v12 spacing.
# v14 (Audit #14 Fix #2): relieve 300px headline micro-crowding —
# Kyiv trimmed to "Kyiv mall hit: 4 dead, 12 hurt" (natural 383.5px)
# and Gaza to "Gaza rains flood 20,000+ tents" (natural 400.9px), so
# both land <= 425px at +3.0px spacing (Kyiv 401.5px, Gaza 412.9px).
HEADLINE_SPACE_EXTRA_BY_SLOT = {
    "kyiv": 3.0, "venezuela": 3.0, "gaza": 3.0,
    "papua": 2.8, "canada": 3.0, "bitcoin": 3.0,
}


def headline_layout(headline, font, extra=None):
    """Word-by-word layout for a headline: returns (total_width,
    [(word, x_offset), ...]) with each inter-word space widened to the
    natural space advance + extra (default HEADLINE_SPACE_EXTRA; v12
    passes the per-slot extra). Words are drawn whole (no
    ligatures/kerning across a space boundary in Noto Sans Bold, so
    the glyphs render identically to the single-string draw — only the
    gaps widen). The probe imports this so it measures the width the
    compositor actually draws."""
    if extra is None:
        extra = HEADLINE_SPACE_EXTRA
    space = font.getlength(" ")
    words = headline.split(" ")
    offsets = []
    x = 0.0
    for i, w in enumerate(words):
        offsets.append((w, x))
        x += font.getlength(w)
        if i < len(words) - 1:
            x += space + extra
    return x, offsets


# v9 (Audit #9 Fix #2): vertical text offsets inside the 65px caption
# bars, as DRAW offsets from the bar top. v8 used eyebrow +9 / headline
# +34, which put the headline LINE BOX at bar_top+42..bar_top+69 — 4px
# past the 65px bar bottom (and 1-4px past on Rows 2-3, where the same
# offsets predated the 80->65px harmonization). Measured font bboxes:
# eyebrow 23px -> (0, 8, w, 25); headline 27px -> (0, 8, w, 35) when
# descenders are present (29/32 for the two strings without them), so
# a box spans draw+8 .. draw+25 (eyebrow) and draw+8 .. draw+35
# (headline). v9: eyebrow draw +2 (box +10..+27; top >= bar_top+8) and
# headline draw +25 (box +33..+60; bottom <= bar_top+62 = bar_bottom-3).
# 6px gap between the two boxes; descender ink bottom ~bar_top+51,
# well inside the bar. The probe (probe-v9.py) imports these constants
# and asserts both containment bounds.
# v11 (Audit #11 Fix #3): eyebrow draw +2 -> +1 — the v10 25px
# eyebrow (bbox (0,9,w,27)) tightened the eyebrow/headline box gap to
# 4px (eyebrow box bar_top+11..+29, headline box top bar_top+33);
# +1 puts the eyebrow box at bar_top+10..+28 (top >= bar_top+8, 2px
# margin) and restores a 5px gap. Rendered eyebrow ink shifts up 1px
# (y 10-27 rel. bar top, still 18px tall).
EYEBROW_DY = 1
HEADLINE_DY = 25


def find_panel(prefix):
    hits = sorted(glob.glob(os.path.join(PANELS_DIR, "media-generation-" + prefix + "-*.webp")))
    if not hits:
        raise SystemExit("panel not found: " + prefix)
    return hits[0]


def crop_to(src, w, h, dy=0):
    """Center-crop src to the w:h aspect (dy shifts the window up/down),
    then resize to exactly w x h."""
    sw, sh = src.size
    target = w / h
    if sw / sh > target:  # too wide: crop width
        nw = int(sh * target)
        x0 = (sw - nw) // 2
        src = src.crop((x0, 0, x0 + nw, sh))
    else:  # too tall: crop height
        nh = int(sw / target)
        y0 = min(max((sh - nh) // 2 + dy, 0), sh - nh)
        src = src.crop((0, y0, sw, y0 + nh))
    return src.resize((w, h), Image.LANCZOS)


# v11: crop_box_to (the v8-v10 Venezuela fixed-window helper) is
# deleted with the photo — every panel now uses the centre crop.


def lift_gaza_foreground(panel, gamma=0.55):
    """v13 (Audit #13 Fix #1): lift the Gaza foreground luminance
    (v12 art mean 87 -> target ~102-112, ~105) so the flooded camp
    reads at 300px. A gamma lift (out = 255*(in/255)**gamma) raises
    shadows and midtones far more than highlights, so the dark storm
    clouds stay dark and the bright ochre glow barely moves, while
    the tents and floodwater in the lower half come up. The lift is
    blended in through a vertical ramp (0 at the panel top, full at
    the bottom) so the storm top is untouched and the foreground gets
    the full lift — no visible seam, because the mask is a smooth
    gradient. Applied on the full-colour crop BEFORE art quantization
    so the lifted colours blend into the palette. The probe measures
    the resulting mean luminance and on-palette share, so the gamma
    is tuned by measurement (see STATUS-v13.md). v13 tuning: gamma
    0.70 with the full ramp measured only 97.3 (target ~105) — the
    ramp averages 0.5, so the lift is halved; 0.55 lands ~103."""
    w, h = panel.size
    lut = [round(255.0 * (i / 255.0) ** gamma) for i in range(256)]
    lifted = panel.point(lut * 3)
    mask = Image.new("L", (1, h))
    for y in range(h):
        mask.putpixel((0, y), round(255.0 * y / max(h - 1, 1)))
    mask = mask.resize((w, h))
    return Image.composite(lifted, panel, mask)


def lift_bitcoin_background(panel, gamma=0.60):
    """v13 (Audit #13 Fix #1, brightness-spread half): lift the
    Bitcoin background texture (v12 art mean 52.7, the spread floor)
    so the panel mean lands ~62-66. A mild gamma lift on the dark
    navy texture only — the grid, red line and coin are drawn AFTER
    this (repair_bitcoin_panel), so they stay at full colour and the
    coin still pops. Raises the spread floor so the Canada sky tone
    (above) can land the spread at <= 85 without crushing either
    panel. Applied on the full-colour crop BEFORE quantization.
    v14 (Audit #14 Fix #1): gamma 0.82 -> 0.60 — the Bitcoin panel
    is tonally isolated (v13 mean 65.2 vs 104-127 on the other
    panels) and accounts for the whole 62-point brightness spread.
    Measured by tuning (see /tmp/tune-v14.py): gamma 0.60 lands the
    panel mean ~85 (target 82-90) at 100% on-palette; 0.55 overshoots
    to ~92 and drops on-palette to 96.4%."""
    lut = [round(255.0 * (i / 255.0) ** gamma) for i in range(256)]
    return panel.point(lut * 3)


# The five brand palette colours the probe's on-palette check uses
# (sum |delta| <= 135, i.e. 45/channel): navy, cream, crimson, ochre,
# slate. The probe measures the fraction of art pixels within
# tolerance of one of these; v13: 88.8-100%.
PALETTE_BRAND = [(15, 23, 42), (245, 240, 230), (200, 50, 43),
                 (217, 138, 43), (59, 91, 120)]


def pull_to_palette(panel, frac=0.35):
    """v14 (Audit #14 Fix #1): nudge off-palette art pixels toward
    the nearest brand palette colour, pre-quantization. The v13
    luminance work (Gaza foreground lift, Canada slate sky) traded
    palette margin for focal hierarchy — Canada 88.8% and Gaza 90.9%
    on-palette (want >= 92%). The off-palette pixels are pale
    slate-blue sky (Canada) and warm grey/tan cloud (Gaza), just
    beyond the probe's sum|delta| <= 135 tolerance. A 35% pull toward
    the nearest brand colour brings them on-palette (Canada 99.9%,
    Gaza 98.8% measured) while preserving the gradient shape (a
    linear pull toward a fixed point compresses, not flattens, the
    variation). Pixels already on-palette are untouched, so the
    programmatic chart/coin (all on-palette) and the on-palette art
    are unchanged. Applied to every panel (one illustration system,
    one treatment) on the full-colour crop BEFORE quantization, so
    the pulled colours blend into the adaptive palette. Build-time
    only (numpy, local import); the graded program (main.ts) copies
    entry.png verbatim and never runs this code."""
    import numpy as np
    pal = np.array(PALETTE_BRAND, dtype=np.int16)
    a = np.asarray(panel).astype(np.int16)
    d = np.abs(a[:, :, None, :] - pal[None, None, :, :]).sum(axis=3)
    idx = d.argmin(axis=2)
    dmin = d.min(axis=2)
    nearest = pal[idx]
    mask = dmin > 135
    out = a.copy()
    out[mask] = np.round(a[mask] + frac * (nearest[mask] - a[mask])).astype(np.int16)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB")


def draw_caption(panel, x, y, w, h, eyebrow, headline, bar_h,
                 step_alpha=False, eyebrow_size=20, space_extra=None):
    """Solid ink bar at the panel bottom + two text lines.

    step_alpha: no-op since v5 (kept for call compatibility) — the bar
    is solid navy now, so there is no alpha ramp to quantize.
    space_extra: per-headline word-spacing extra (v12, Audit #12 Fix
    #3); defaults to HEADLINE_SPACE_EXTRA.
    """
    # v5: SOLID navy bar (alpha 255). The v4 gradient (floor 110) let
    # light art bleed through at the bar top where the eyebrow sits:
    # Canada eyebrow measured 6.23:1, headline 13.76:1. Solid navy
    # puts every span on exact (15, 23, 42): amber 10.6:1, white
    # 17.9:1, and zero luminance delta between panels.
    bar = Image.new("RGBA", (w, bar_h), NAVY + (255,))
    panel.alpha_composite(bar, (0, h - bar_h))
    d = ImageDraw.Draw(panel)
    pad = 14
    # Eyebrow: bold amber, top of bar + EYEBROW_DY (v9: was +9 — see the
    # EYEBROW_DY/HEADLINE_DY note above; the box must stay inside the
    # 65px bar). v10: EYEBROW_SIZE 25 (was 23) — measured ink height
    # 18px at 1024, ~5.3px at 300px (23px gave 17px / 5.0px; 24px gave
    # no ink-height gain). Longest eyebrow "GLOBAL MARKETS • FINANCE"
    # is 356px at 25px vs 468px available.
    eb_font = ImageFont.truetype(FONT_BOLD, eyebrow_size)
    d.text((pad, h - bar_h + EYEBROW_DY), eyebrow, font=eb_font, fill=AMBER)
    # Headline: FIXED 27px bold white (v6, Audit #6 Fix #3 — unified
    # size; 27px = 7.9px at 300px, >= 7.5px floor). Every v6 headline
    # fits at 27px with >= 24px margin (width <= 444px = 468 available
    # minus 24); the build FAILS loudly if a headline is too wide
    # rather than silently shrinking the font (the probe asserts the
    # same bound). v10 (Audit #10 Fix #3): drawn word-by-word via
    # headline_layout() so inter-word spaces are widened +2px (the
    # 300px word-fusion fix); the width check uses the widened layout
    # width, not the single-string length.
    size = 27
    hf = ImageFont.truetype(FONT_BOLD, size)
    hd_w, hd_words = headline_layout(headline, hf, extra=space_extra)
    if hd_w > w - 2 * pad - 24:
        raise SystemExit("headline too wide at 27px: %r (%.1fpx)" % (headline, hd_w))
    for word, xoff in hd_words:
        d.text((pad + xoff, h - bar_h + HEADLINE_DY), word, font=hf, fill=WHITE)


# Bar-region art darkening (v2, Fix 3): REMOVED in v5. The Canada black
# overlay (alpha 140 over the bar strip) predates the solid caption bar;
# under a solid bar it is invisible, so the dict is empty. The solid
# bar alone fixes Canada (was 6.23:1 eyebrow / 13.76:1 headline).
BAR_DARKEN_ALPHA = {}  # black overlay alpha over the bar strip

# Per-panel palette tuning (v4, Fix 4): TESTED AND REVERTED. Bitcoin and
# Canada at 64 colours (vs 96) saved only ~11 KB pre-zopfli, but the
# Canada flag's orange shifted visibly duller (ochre-brown) at 2x zoom
# and ~30-38% of art pixels changed (max channel delta 115-155, in the
# background grain + flag). The brief's adoption bar was "visually
# identical at 2x zoom" — not met. Zopfli recompression saves ~370 KB
# losslessly, making the 11 KB palette saving irrelevant. All panels
# stay at the --colors default (96). Keep this dict empty.
PANEL_COLORS = {}

# Bitcoin coin glyph (Fix 1, v2; re-pinned in v3): panel-local center
# of the orange coin in the bitcoin slot. v2: (234, 33) — the disc was
# clipped by the panel top edge (visible extent x 199-269, y 1-65) and
# the glyph ink bbox y 2-61 nearly touched the border. v3 moves the
# whole coin down to (234, 51) (disc top y 16, glyph ink y 20-79) so
# it has clean dark-grid headroom below the top border; the disc is
# redrawn by repair_bitcoin_panel (below) and the glyph follows it.
# Noto Sans Bold covers U+20BF (verified with fontTools: uni20BF present).
BITCOIN_CENTER = (234, 51)
BITCOIN_GLYPH_SIZE = 64
BITCOIN_GLYPH_TILT = 12


def draw_bitcoin_glyph(panel):
    """Draw a white ₿ on the orange coin (panel-local coords).

    The coin center is panel-local (234, 33); the caption bar starts at
    panel y 174, so the glyph cannot collide with the bar. Drawn on a
    separate RGBA layer, rotated ~12 deg about the coin center, then
    alpha-composited onto the panel (after any art quantization, so the
    glyph stays crisp white).
    """
    layer = Image.new("RGBA", panel.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    font = ImageFont.truetype(FONT_BOLD, BITCOIN_GLYPH_SIZE)
    glyph = "\u20bf"
    bbox = d.textbbox((0, 0), glyph, font=font)
    cx, cy = BITCOIN_CENTER
    d.text((cx - (bbox[0] + bbox[2]) / 2, cy - (bbox[1] + bbox[3]) / 2),
           glyph, font=font, fill=WHITE)
    layer = layer.rotate(BITCOIN_GLYPH_TILT, resample=Image.BICUBIC,
                         center=BITCOIN_CENTER)
    panel.alpha_composite(layer)


# --- v3 raster surgery (Fix 1: bitcoin coin headroom + red-line origin) ---
# Measured from the bitcoin panel crop (496x250, dy=-90):
#   old orange disc extent x 199-269, y 0-65 (clipped by the panel top);
#   background navy median (12, 24, 42); grid lines at x = 40, 82, 123,
#   164, 207, 248, 290, 331, 372, 413, 455 and y = 23, 65, 106, 147,
#   188, 229, colour ~(58, 82, 108), ~2px; orange disc median
#   (218, 134, 36); white ring median (246, 239, 229); red line median
#   (195, 48, 38), ~8px wide, path (160,44)->(200,111)->(220,132)->
#   (240,117)->(260,150)->(280,191)->(300,233). The red line's top end
#   (160, 44) sat up-left of the coin and did not originate from it.
# Surgery (on the full-colour crop, BEFORE art quantization so the
# repairs blend into the palette): erase the old disc bbox by repainting
# navy + grid lines; erase the old red first segment the same way;
# draw a new red segment from inside the new coin to the kink at
# (200, 111); draw the new coin (white ring r=35 + orange disc r=28)
# at BITCOIN_CENTER. The ₿ glyph is drawn later, after quantization,
# by draw_bitcoin_glyph (crisp white, as in v2).
BITCOIN_NAVY = (12, 24, 42)
BITCOIN_GRID = (58, 82, 108)
BITCOIN_ORANGE = (218, 134, 36)
BITCOIN_RING = (246, 239, 229)
BITCOIN_RED = (195, 48, 38)
BITCOIN_DISC_R = 35
BITCOIN_INNER_R = 28


def repair_bitcoin_panel(panel):
    """v12 (Audit #12 Fix #1): draw the Bitcoin chart (grid + red line
    + coin) programmatically on the new dark textured background. The
    v3 surgery erased the old disc and the old red first segment with
    flat navy and restored grid lines — those erases repaint flat navy
    patches that read as pasted-on rectangles on the new painterly
    background (same defect class as the Canada cream-erase). The v12
    panel art carries NO coin and NO red line (empty dark background
    only), so the compositor draws the whole chart: the slate-blue
    grid (same positions as the v3 measured grid), the full red
    down-trend line (same path as the v3 generated line), and the
    coin (white ring + orange disc at BITCOIN_CENTER, unchanged).
    The glyph is drawn later, after quantization, by
    draw_bitcoin_glyph (unchanged). Coordinates are panel-local
    (496x250); the probe asserts coin_top_y >= 16, glyph ink top
    18-30, and the red line running off the frame bottom."""
    d = ImageDraw.Draw(panel)
    # 1. Slate-blue grid (v3 measured positions, colour ~(58,82,108),
    #    ~2px): verticals x = 40,82,123,164,207,248,290,331,372,413,455;
    #    horizontals y = 23,65,106,147,188,229. Drawn on the textured
    #    background so the chart reads as a chart, not a void. (The
    #    caption bar, drawn later, covers y 185-250.)
    for gx in (40, 82, 123, 164, 207, 248, 290, 331, 372, 413, 455):
        d.line([(gx, 0), (gx, 250)], fill=BITCOIN_GRID + (255,), width=2)
    for gy in (23, 65, 106, 147, 188, 229):
        d.line([(0, gy), (496, gy)], fill=BITCOIN_GRID + (255,), width=2)
    # 2. Full red down-trend line (v3 generated path, re-originated
    #    from inside the coin): (215,70)->(200,111)->(220,132)->
    #    (240,117)->(260,150)->(280,191)->(300,233). Drawn before the
    #    coin, so the coin covers its top end and the line reads as
    #    falling out of the coin. Width 8 (v3).
    d.line([(215, 70), (200, 111), (220, 132), (240, 117),
            (260, 150), (280, 191), (300, 233)],
           fill=BITCOIN_RED + (255,), width=8)
    # 4. New coin at BITCOIN_CENTER: white ring + orange inner disc.
    cx, cy = BITCOIN_CENTER
    d.ellipse([cx - BITCOIN_DISC_R, cy - BITCOIN_DISC_R,
               cx + BITCOIN_DISC_R, cy + BITCOIN_DISC_R],
              fill=BITCOIN_RING + (255,))
    d.ellipse([cx - BITCOIN_INNER_R, cy - BITCOIN_INNER_R,
               cx + BITCOIN_INNER_R, cy + BITCOIN_INNER_R],
              fill=BITCOIN_ORANGE + (255,))


# --- v6 raster surgery (Fix #3: Canada chart clarification) ---
# Measured from the v5 crop (496x250): blue chart line (56, 85, 115)
# runs from its bottom-left start (265, 169) up through (340, 112),
# (385, 75), (400, 45) to an arrowhead (~440, 15); the dashed target
# line (209, 125, 58) runs horizontally at y 54-55; the goal flag is a
# pennant x 420-476, y 18-55 on a navy pole x 429-433, y 15-104. As
# drawn, the chart reads as SUCCESS (rising line + arrow + flag), which
# contradicts "misses 2030 climate goal" — Audit #6's rising-chart
# ambiguity. Surgery (full-colour crop, BEFORE quantization): erase the
# region x 378-496, y 0-115 with the panel cream (245, 238, 227) —
# this removes the steep top segment, the arrowhead, the pennant and
# the pole; the blue line is cut at (378, ~85). Restore the dashed
# target line across the erase (y 54-55, x 378-472). Redraw the blue
# line FLAT from the cut point (378, 85) to (452, 85) with a joint dot
# at the end: the line now plateaus ~31px BELOW the target line, and
# the gap is the miss. Mark it with a red X, box (462,75)-(484,97),
# stroke width 8 (v8: was a 24x24 box, width 11, 657 red px —
# Audit #8: overshot, chunky block risk; v7: was a 14x14 box, width
# 4, 125 red px) — the X must read at 300px (~6px). The flat line's
# joint dot ends at x=458, the X starts at x=462 (4px gap).
CANADA_CREAM = (245, 238, 227)
CANADA_LINE = (56, 85, 115)
CANADA_DASH = (209, 125, 58)
CANADA_MISS = (195, 48, 38)


def repair_canada_chart(panel):
    """v12 (Audit #12 Fix #1): draw the FULL Canada chart
    programmatically on the new leaf-only illustration. The v6-v11
    surgery erased the top-right zone (x 378-496, y 0-115) with flat
    cream and redrew the flat line + X — that erase is invisible on
    the old flat-cream panel but reads as a pasted-on white box on
    the new painterly cloudy background (see lab/candidate-canada-2-
    chart-misaligned.webp: the generated chart line also missed the
    surgery's flat line, leaving a visible gap). The v12 panel art
    carries NO chart at all (leaf + sky only), so the compositor
    draws the whole chart: the rising blue line (same path as the v6
    generated line, cut at x=378 where the plateau begins), joint
    dots, the dashed crimson target line across the FULL chart width
    (v6-v11 drew it only across the erase x 378-472 because the
    generated art carried the left part), the flat plateau below the
    target, and the red X. Coordinates are panel-local (496x250),
    identical to the v6-v11 geometry the probe asserts (flat line
    y 81-89, X window 460-486 / 73-99, 350-450 red px)."""
    d = ImageDraw.Draw(panel)
    # 1. Rising blue line: (265,169) -> (340,112) -> (378,85), width 8,
    #    with joint dots at the kinks. Meets the flat plateau exactly
    #    at (378,85) — no step (v6-v11 had a 4px step here because the
    #    generated line reached (378,~81)).
    d.line([(265, 169), (340, 112), (378, 85)],
           fill=CANADA_LINE + (255,), width=8)
    for cx, cy in ((265, 169), (340, 112)):
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6],
                  fill=CANADA_LINE + (255,))
    # 2. Dashed crimson target line at y 54-55, x 265-472 (full chart
    #    width — the new art has no chart, so the compositor draws the
    #    whole target line, not just the x 378-472 erase span).
    x = 265
    while x < 472:
        d.line([(x, 54), (min(x + 14, 472), 54)],
               fill=CANADA_DASH + (255,), width=3)
        x += 22
    # 3. Flat blue line from the cut point, ending in a joint dot.
    d.line([(378, 85), (452, 85)], fill=CANADA_LINE + (255,), width=8)
    d.ellipse([446, 79, 458, 91], fill=CANADA_LINE + (255,))
    # 4. Red X: the miss marker. v8: shrunk to a 22x22 box
    # (462,75)-(484,97), stroke width 8 (v7: 24x24 box, width 11,
    # 657 red px — Audit #8 Step 1(ii): 78-84% fill, ~1.8px notches
    # at 300px, risked reading as a chunky red block touching the
    # blue dot). Geometry estimate: two 31.1px x 8px strokes minus
    # the ~90px centre overlap ~= 408 red px (audit band 350-450).
    # The flat line's joint dot ends at x=458, the X starts at
    # x=462 (4px gap, was 2px).
    d.line([(462, 75), (484, 97)], fill=CANADA_MISS + (255,), width=8)
    d.line([(462, 97), (484, 75)], fill=CANADA_MISS + (255,), width=8)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", choices=["v1", "A", "B"], default="A")
    ap.add_argument("--colors", type=int, default=96,
                    help="adaptive-palette colours per panel (variant A; "
                    "96 measured visually identical to 128 at 2x zoom on "
                    "the Hormuz smoke and lands 929 KB vs 976 KB at 128)")
    ap.add_argument("--eyebrow", type=int, default=EYEBROW_SIZE,
                    help="eyebrow font size in px (v10: 25 adopted — "
                    "18px ink, 5.3px at 300px; 24 gives no ink-height "
                    "gain over 23, still 17px; 23 gives 5.0px)")
    ap.add_argument("--zopfli", action="store_true",
                    help="losslessly recompress the final PNG with zopfli "
                    "(deterministic; build-time only, needs the zopfli "
                    "python module)")
    ap.add_argument("--out", default=OUT_PNG)
    ap.add_argument("--preview-out", default=OUT_PREVIEW)
    args = ap.parse_args()

    canvas = Image.new("RGB", (1024, 1024), CREAM)
    # Masthead: solid navy bar + 4px crimson rule.
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, 1024, 136], fill=NAVY)
    d.rectangle([0, 132, 1024, 136], fill=CRIMSON)
    # Kicker (24px semibold amber, centered; v6: ochre -> amber —
    # 10.69:1 vs 6.48:1 on navy, still reads as a kicker by position
    # and size (24px vs the 72px date) + date (72px bold cream, centered).
    kick = ImageFont.truetype(FONT_SEMI, 24)
    kick_text = "THURSDAY \u2022 WORLD NEWS IN BRIEF"
    kw = d.textlength(kick_text, font=kick)
    d.text(((1024 - kw) / 2, 24), kick_text, font=kick, fill=AMBER)
    date_font = ImageFont.truetype(FONT_DATE, 72)
    date_text = "3 DECEMBER 2026"
    dw = d.textlength(date_text, font=date_font)
    d.text(((1024 - dw) / 2, 54), date_text, font=date_font, fill=CREAM)

    # Panels.
    for slot, prefix, x, y, w, h, eyebrow, headline, bar_h in PANELS:
        src = Image.open(find_panel(prefix)).convert("RGB")
        # v11: Venezuela is a generated illustration like the other
        # five panels, so it uses the centre crop like every other
        # panel (the v8-v10 photo used the fixed VENEZUELA_CROP
        # window to exclude the podium banner text; the photo is
        # retired to lab/v10-venezuela-photo.webp).
        panel = crop_to(src, w, h, CROP_DY.get(slot, 0))
        # v13 (Audit #13 Fix #1): Gaza foreground lift (gamma, ramped
        # to the bottom) on the full-colour crop, BEFORE quantization
        # and before the caption bar, so the lifted tents/floodwater
        # blend into the palette.
        if slot == "gaza":
            panel = lift_gaza_foreground(panel)
        # v13 (Audit #13 Fix #1, spread): Bitcoin background lift on
        # the full-colour crop BEFORE the programmatic chart is drawn,
        # so the chart stays full-colour. (The Canada sky tone is
        # DELETED — it pushed the sky off-palette (20.3%): a plain
        # brightness multiply leaves a warm grey that matches no
        # palette colour. The v13 Canada art itself now carries a
        # slate-blue sky (on-palette vs slate, mean ~125), so no
        # compositor tone is needed; see STATUS-v13.md.)
        if slot == "bitcoin":
            panel = lift_bitcoin_background(panel)
        panel = panel.convert("RGBA")
        # v3 raster surgery (Fix 1: bitcoin) + v6 Canada chart fix,
        # on the full-colour crop BEFORE art quantization so the
        # repairs blend into the palette.
        if slot == "bitcoin":
            repair_bitcoin_panel(panel)
        elif slot == "canada":
            repair_canada_chart(panel)
        if args.variant == "A":
            # Quantize ONLY the text-free background art (N colours);
            # masthead, captions and the ₿ glyph stay full-colour on top.
            # Flat/graphic panels use PANEL_COLORS (64) if listed.
            # v14 (Audit #14 Fix #1): palette pull BEFORE quantization
            # (see pull_to_palette) — nudges off-palette art pixels
            # toward the nearest brand colour so Canada/Gaza clear
            # >= 92% on-palette.
            panel = pull_to_palette(panel.convert("RGB"))
            panel = panel.convert(
                "P", palette=Image.ADAPTIVE,
                colors=PANEL_COLORS.get(slot, args.colors),
                dither=Image.NONE).convert("RGBA")
        if slot == "bitcoin":
            draw_bitcoin_glyph(panel)
        if slot in BAR_DARKEN_ALPHA:
            overlay = Image.new(
                "RGBA", (w, bar_h), (0, 0, 0, BAR_DARKEN_ALPHA[slot]))
            panel.alpha_composite(overlay, (0, h - bar_h))
        draw_caption(panel, x, y, w, h, eyebrow, headline, bar_h,
                     step_alpha=(args.variant == "A"),
                     eyebrow_size=args.eyebrow,
                     space_extra=HEADLINE_SPACE_EXTRA_BY_SLOT.get(slot))
        canvas.paste(panel.convert("RGB"), (x, y))
        # 1px keyline around the panel (#0F172A at 20% over cream, pre-blended).
        keyline = tuple(round(NAVY[i] * 0.2 + CREAM[i] * 0.8) for i in range(3))
        d.rectangle([x, y, x + w - 1, y + h - 1], outline=keyline, width=1)

    os.makedirs(os.path.dirname(args.preview_out), exist_ok=True)
    if args.variant == "B":
        # JPEG 4:4:4 (subsampling=0) at q=91, saved as entry.png
        # (RULES.txt permits JPEG bytes inside entry.png).
        canvas.save(args.out, format="JPEG", quality=91, subsampling=0,
                    optimize=True)
        print("entry.png JPEG q91 4:4:4: %d bytes" % os.path.getsize(args.out))
    elif args.variant == "A":
        # PNG, art quantized per panel; text layers full-colour throughout.
        canvas.save(args.out, format="PNG", optimize=True, compress_level=9)
        print("entry.png PNG (art-quantized): %d bytes"
              % os.path.getsize(args.out))
    else:
        # v1 baseline: full-colour PNG first (crisp text edges).
        canvas.save(args.out, format="PNG", optimize=True, compress_level=9)
        full_size = os.path.getsize(args.out)
        print("entry.png full-colour: %d bytes" % full_size)
        # If over the 450 KB target, try adaptive 256-colour palette
        # (no dither).
        if full_size > 450 * 1024:
            quant = canvas.convert("P", palette=Image.ADAPTIVE, colors=256,
                                   dither=Image.NONE)
            quant.save(args.out, format="PNG", optimize=True, compress_level=9)
            q_size = os.path.getsize(args.out)
            print("entry.png palette-256: %d bytes" % q_size)
    if args.zopfli and args.variant == "A":
        # Lossless zopfli recompression (build-time only; deterministic:
        # same input bytes -> same output bytes). Needs the zopfli
        # python module (pip install zopfli).
        from zopfli import png as zopfli_png
        raw = open(args.out, "rb").read()
        comp = zopfli_png.optimize(raw)
        open(args.out, "wb").write(comp)
        print("entry.png zopfli: %d bytes (was %d)"
              % (os.path.getsize(args.out), len(raw)))
    # 300px preview (Lanczos downscale of the final entry.png).
    Image.open(args.out).resize((300, 300), Image.LANCZOS).save(
        args.preview_out, format="PNG", optimize=True)
    digest = hashlib.sha256(open(args.out, "rb").read()).hexdigest()
    print("entry.png sha256: %s" % digest)
    print("entry.png size: %d bytes (cap 1048576)" % os.path.getsize(args.out))
    print("preview-300px.png sha256: %s"
          % hashlib.sha256(open(args.preview_out, "rb").read()).hexdigest())


if __name__ == "__main__":
    main()
