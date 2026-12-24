"""Engrave the hooded iron mask with a ruling machine.

Medal engravers traced a relief with parallel lines, letting the surface push each
line sideways and its lighting decide how heavily the line was cut. This does the same
for a height field, so the face is drawn by nothing but the width of its lines.
"""
from functools import lru_cache
import math

from note_art import closed, palette

FACE = [(0, -152), (38, -150), (72, -132), (95, -90), (102, -34), (99, 28), (89, 82),
        (70, 130), (44, 168), (18, 184), (0, 186)]
OPENING = [(0, -200), (46, -190), (90, -154), (118, -96), (129, -20), (127, 62), (114, 138),
           (92, 200), (60, 246), (28, 268), (0, 274)]
HOOD = [(0, -276), (44, -258), (96, -218), (138, -156), (162, -78), (172, 10), (180, 92),
        (206, 156), (254, 204), (314, 244), (352, 300), (360, 380), (0, 380)]
EYE = [(17, -16), (34, -27), (80, -47), (86, -40), (83, -20), (60, -8), (34, -1)]
GLINT = [(33, -14), (74, -32), (76, -25), (58, -14), (38, -8)]
MOUTH = [(0, 96), (47, 92), (43, 124), (0, 130)]
LIGHT_FROM = (-.52, -.58, .63)


def clamp(value, low=0.0, high=1.0):
    return max(low, min(high, value))


def ease(low, high, value):
    share = clamp((value - low) / (high - low))
    return share * share * (3 - 2 * share)


def curve(points, detail=7):
    """Round a control polygon with a Catmull-Rom spline."""
    out = []
    padded = [points[0], *points, points[-1]]
    for a, b, c, d in zip(padded, padded[1:], padded[2:], padded[3:]):
        for step in range(detail):
            t = step / detail
            out.append(tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t
                                   + (3 * q - p - 3 * r + s) * t ** 3)
                             for p, q, r, s in zip(a, b, c, d)))
    return [*out, points[-1]]


def mirrored(half):
    return [*half, *[(-x, y) for x, y in reversed(half) if x > .01]]


FACE_LINE, OPENING_LINE = mirrored(curve(FACE)), mirrored(curve(OPENING))
HOOD_LINE = mirrored([*curve(HOOD[:-1]), HOOD[-1]])


def width_at(outline, y):
    """Half-width of a mirrored outline at a height, or -1 beyond it."""
    best = -1.0
    for (x0, y0), (x1, y1) in zip(outline, outline[1:]):
        if min(y0, y1) <= y <= max(y0, y1) and y0 != y1:
            best = max(best, abs(x0 + (x1 - x0) * (y - y0) / (y1 - y0)))
    return best


@lru_cache(maxsize=None)
def half_width(name, y):
    return width_at({'face': FACE_LINE, 'opening': OPENING_LINE, 'hood': HOOD_LINE}[name], y)


def face_height(x, y):
    side = abs(x)
    dome = 98 * math.sqrt(max(.015, 1 - (side / 110) ** 2 * .94 - ((y - 14) / 212) ** 2 * .62))
    above = (-22 - .33 * side) - y
    brow = 17 * (math.exp(-above / 34) if above >= 0 else math.exp(above / 2.6))
    brow *= ease(104, 84, side)
    along = (y + 34) / 94
    # A round-backed ridge that widens to a pointed tip, so no edge is dead straight.
    spread = side / (9 + 17 * clamp(along) ** 1.5)
    nose = (9 + 23 * clamp(along)) * math.exp(-spread ** 2 * 1.9)
    nose *= ease(-.15, .08, along) * ease(1.10, .93, along + side / 150)
    # The cheek plate overlaps the jaw along a falling seam.
    seam = 60 + .20 * side - y
    cheek = 7 * ease(20, 34, side) * (math.exp(-seam / 26) if seam >= 0 else math.exp(seam / 2.2))
    socket = -13 * math.exp(-((side - 52) / 30) ** 2 - ((y + 18) / 17) ** 2)
    muzzle = 9 * math.exp(-(side / 46) ** 4 - ((y - 112) / 34) ** 4)
    chin = 10 * math.exp(-(side / 26) ** 2 - ((y - 160) / 18) ** 2)
    return dome + brow + nose + cheek + socket + muzzle + chin


def cloth_height(x, y):
    side = abs(x)
    inner = max(0.0, half_width('opening', round(y))) if y < 274 else 0
    outer = max(inner + 1, half_width('hood', round(y)))
    across = clamp((side - inner) / (outer - inner))
    roll = 34 * math.sin(math.pi * across ** .62)
    fall = ease(40, 210, y)
    folds = (3.4 + 7 * fall) * math.sin(side / (11 + 9 * fall) + y / 58 + (0 if x > 0 else 1.1))
    return roll + folds


def shade(height, x, y, rim):
    slope_x = (height(x + 1.4, y) - height(x - 1.4, y)) / 2.8
    slope_y = (height(x, y + 1.4) - height(x, y - 1.4)) / 2.8
    size = math.sqrt(slope_x ** 2 + slope_y ** 2 + 1)
    normal = (-slope_x / size, -slope_y / size, 1 / size)
    direct = max(0.0, sum(a * b for a, b in zip(normal, LIGHT_FROM)))
    gleam = max(0.0, normal[0] * -.29 + normal[1] * -.32 + normal[2] * .90) ** 26
    back = max(0.0, normal[0] * .92 + normal[2] * .1 - .38)
    return clamp(.05 + .86 * direct ** 1.25 + .42 * gleam + rim * back)


def ruled(height, bounds, inside, angle, pitch, push, light, rim, step=5.2, gain=1.0):
    """Cut parallel lines, displaced by relief, as filled strokes of varying width."""
    left, top, right, bottom = bounds
    along = (math.cos(angle), math.sin(angle))
    normal = (-along[1], along[0])
    corners = [(x, y) for x in (left, right) for y in (top, bottom)]
    offsets = [x * normal[0] + y * normal[1] for x, y in corners]
    lengths = [x * along[0] + y * along[1] for x, y in corners]
    strokes = []
    for row in range(math.ceil((max(offsets) - min(offsets)) / pitch)):
        offset = min(offsets) + row * pitch
        run = []
        for column in range(math.ceil((max(lengths) - min(lengths)) / step) + 1):
            distance = min(lengths) + column * step
            x = offset * normal[0] + distance * along[0]
            y = offset * normal[1] + distance * along[1]
            lift = push * height(x, y) if inside(x, y, 26) else 0
            x, y = x - lift * normal[0], y - lift * normal[1]
            weight = 0
            if inside(x, y, step):
                tone = shade(height, x, y, rim)
                weight = pitch * gain * (.06 + .80 * (1 - tone) if light else .04 + .86 * tone ** 1.15)
            if weight > .32:
                run.append((x, y, weight / 2))
            else:
                strokes.append(run)
                run = []
        strokes.append(run)
    paths = []
    for run in strokes:
        if len(run) > 1:
            paths.append(closed([(x + normal[0] * w, y + normal[1] * w) for x, y, w in run]
                                + [(x - normal[0] * w, y - normal[1] * w) for x, y, w in reversed(run)]))
    return ''.join(paths)


def polygon(points, flip=False):
    return closed([(-x if flip else x, y) for x, y in points])


def within(name):
    return lambda x, y, margin: abs(x) <= half_width(name, round(y)) + margin


@lru_cache(maxsize=None)
def portrait(light, floor=330):
    """Draw the bust around (0, 0): roughly 720 wide, from -276 down to `floor`."""
    ink = palette(light)
    metal, cloth = (ink.ink, '#0F5A39') if light else ('#DCEBDD', '#41B87A')
    shadow = '#072317' if light else '#04110B'
    face = ruled(face_height, (-106, -156, 106, 190), within('face'), 0, 4.3, .22, light, .34, step=5.6)
    lit = within('hood')
    side = []
    for sign in (1, -1):
        side.append(ruled(cloth_height, (0, -280, 364, floor) if sign > 0 else (-364, -280, 0, floor),
                          lambda x, y, m, sign=sign: x * sign >= -1 and lit(x, y, m)
                          and abs(x) >= half_width('opening', round(y)) - 8 - m,
                          math.radians(58 * sign), 5.6, .26, light, .42, step=10.5))
    eyes = ''.join(polygon(EYE, flip) for flip in (False, True))
    glints = ''.join(polygon(GLINT, flip) for flip in (False, True))
    slots = ''
    for index in range(-3, 4):
        x, lean = index * 12.4, index * -.5
        slots += closed([(x - 3.6, 97), (x + 3.6, 97), (x + 3.4 + lean, 125 - abs(index) * .8),
                         (x - 3.4 + lean, 125 - abs(index) * .8)])
    seams = ''.join(closed([(s * 25, 62), (s * 60, 71), (s * 97, 74), (s * 96, 77), (s * 60, 74), (s * 25, 65)])
                    + closed([(s * 50, 91), (s * 53, 91), (s * 60, 128), (s * 66, 138), (s * 63, 139), (s * 57, 129)])
                    for s in (1, -1))
    rivets = ''.join(f'<circle cx="{s * x}" cy="{y}" r="3.6"/>' for s in (1, -1)
                     for x, y in ((58, -124), (88, -78), (90, 52), (76, 98), (38, 158)))
    clasps = ''.join(f'<g transform="translate({s * 126} 226)"><circle r="25" fill="{shadow}" stroke="{ink.gold}" stroke-width="3"/>'
                     f'<circle r="18.5" fill="none" stroke="{ink.gold}" stroke-width="1.2"/>'
                     f'<path d="M0-13 11-4.500 7 9H-7L-11-4.500Z" fill="{ink.gold}"/></g>' for s in (1, -1))
    chain = ''.join(f'<ellipse cx="{x}" cy="{238 + 34 * (1 - (x / 104) ** 2):.1f}" rx="7.400" ry="4.200" '
                    f'transform="rotate({-37 * x / 104:.0f} {x} {238 + 34 * (1 - (x / 104) ** 2):.1f})"/>'
                    for x in range(-96, 97, 12))
    base = ink.ground if light else '#08160F'
    return f'''<defs>
<clipPath id="face"><path transform="scale(.1)" d="{closed(FACE_LINE)}"/></clipPath>
<clipPath id="cloth" clip-rule="evenodd"><path clip-rule="evenodd" transform="scale(.1)" d="{closed(HOOD_LINE)}{closed(OPENING_LINE)}"/></clipPath>
</defs>
<path transform="scale(.1)" d="{closed(HOOD_LINE)}" fill="{base if light else '#071C12'}"/>
<g clip-path="url(#cloth)"><path transform="scale(.1)" d="{''.join(side)}" fill="{cloth}"/></g>
<path transform="scale(.1)" d="{closed(OPENING_LINE)}" fill="{shadow}" stroke="{cloth}" stroke-width="22"/>
<path transform="scale(.1)" d="{closed(HOOD_LINE)}" fill="none" stroke="{cloth}" stroke-width="18"/>
<path transform="scale(.1)" d="{closed(FACE_LINE)}" fill="{base}"/>
<g clip-path="url(#face)"><path transform="scale(.1)" d="{face}" fill="{metal}"/></g>
<path transform="scale(.1)" d="{closed(FACE_LINE)}" fill="none" stroke="{metal}" stroke-width="16"/>
<path transform="scale(.1)" d="{seams}" fill="{shadow}"/>
<path transform="scale(.1)" d="{slots}" fill="{shadow}"/>
<g fill="{metal if not light else ink.ground}" stroke="{shadow}" stroke-width="1.800">{rivets}</g>
<path transform="scale(.1)" d="{eyes}" fill="{shadow}" stroke="{shadow}" stroke-width="30" stroke-linejoin="round"/>
<path class="eyes" transform="scale(.1)" d="{glints}" fill="{ink.eye}"/>
<g fill="none" stroke="{ink.gold}" stroke-width="2.200">{chain}</g>{clasps}'''
