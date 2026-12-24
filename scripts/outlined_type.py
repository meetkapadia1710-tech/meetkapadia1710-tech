"""Local OFL font outlines for the profile's generated SVGs."""
from functools import lru_cache
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / 'assets/fonts'
FACES = {
    'serif': 'InstrumentSerif-Regular.ttf',
    'mono': 'IBMPlexMono-Medium.ttf',
    'sans': 'SourceSans3-Variable.ttf',
}


@lru_cache(maxsize=None)
def load_face(face, weight):
    font = TTFont(FONTS / FACES[face])
    location = {'wght': weight} if face == 'sans' else None
    return font.getGlyphSet(location=location), font.getBestCmap(), font['head'].unitsPerEm


class Type:
    """Reuse glyph shapes within a document, keeping individual SVGs small."""

    def __init__(self):
        self.glyphs = {}

    def measure(self, label, size, face='sans', weight=400, tracking=0):
        glyphs, cmap, em = load_face(face, weight)
        widths = sum(glyphs[cmap.get(ord(char), '.notdef')].width for char in label)
        return widths * size / em + max(0, len(label) - 1) * tracking

    def wrap(self, label, width, size, face='sans', weight=400):
        lines = []
        line = ''
        for word in label.split():
            candidate = f'{line} {word}' if line else word
            if line and self.measure(candidate, size, face, weight) > width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
        return lines

    def line(self, x, y, label, size, color, face='sans', weight=400, tracking=0,
             align='left'):
        glyphs, cmap, em = load_face(face, weight)
        scale = size / em
        if align == 'center':
            x -= self.measure(label, size, face, weight, tracking) / 2
        elif align == 'right':
            x -= self.measure(label, size, face, weight, tracking)
        uses, advance = [], 0
        for char in label:
            glyph_name = cmap.get(ord(char), '.notdef')
            glyph = glyphs[glyph_name]
            key = (face, weight, glyph_name)
            if key not in self.glyphs:
                pen = SVGPathPen(glyphs, ntos=lambda value: str(round(value)))
                glyph.draw(pen)
                self.glyphs[key] = (f't{len(self.glyphs)}', pen.getCommands())
            identifier, commands = self.glyphs[key]
            if commands:
                uses.append(f'<use href="#{identifier}" x="{advance:.0f}"/>')
            advance += glyph.width + tracking / scale
        return (f'<g fill="{color}" aria-label="{escape(label, quote=True)}" '
                f'transform="translate({x:.2f} {y:.2f}) scale({scale:.6f} {-scale:.6f})">{"".join(uses)}</g>')

    def outline(self, x, y, label, size, face='serif', weight=400, tracking=0, align='left'):
        """Return one absolute path, for display lettering that needs strokes or patterns."""
        glyphs, cmap, em = load_face(face, weight)
        scale = size / em
        if align != 'left':
            x -= self.measure(label, size, face, weight, tracking) / (2 if align == 'center' else 1)
        pen = SVGPathPen(glyphs, ntos=lambda value: f'{value:.1f}'.removesuffix('.0'))
        for char in label:
            glyph = glyphs[cmap.get(ord(char), '.notdef')]
            glyph.draw(TransformPen(pen, (scale, 0, 0, -scale, x, y)))
            x += glyph.width * scale + tracking
        return pen.getCommands()

    def defs(self):
        return '<defs>' + ''.join(f'<path id="{identifier}" d="{commands}"/>'
                                 for identifier, commands in self.glyphs.values() if commands) + '</defs>'


def svg(width, height, title, description, artwork, typography):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title description">
<title id="title">{escape(title)}</title>
<desc id="description">{escape(description)}</desc>
{typography.defs()}
{artwork}
</svg>
'''
