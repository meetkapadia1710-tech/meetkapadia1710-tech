"""Outline plain SVG labels from the telemetry and technology renderers."""
import argparse
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from note_art import DARK, LIGHT
from outlined_type import Type

NS = '{http://www.w3.org/2000/svg}'
ET.register_namespace('', NS[1:-1])
STYLES = {
    'header': (24, DARK.ink, 400, 'serif'),
    'stat': (14, DARK.ink, 600, 'sans'),
    'lang-name': (12, DARK.ink, 500, 'sans'),
}


def outline(content):
    root = ET.fromstring(content)
    art = Type()

    def visit(parent, inherited):
        for index, element in enumerate(parent):
            properties = {**inherited, **element.attrib}
            if element.tag != NS + 'text':
                visit(element, properties)
                continue
            if len(element):
                raise ValueError('Expected a single flat SVG label')
            label = ' '.join((element.text or '').split())
            style = next((STYLES[item] for item in element.get('class', '').split()
                          if item in STYLES), (16, DARK.ink, 400, 'sans'))
            size = float(properties.get('font-size', style[0]))
            fill = element.get('fill', style[1])
            weight = int(properties.get('font-weight', style[2]))
            anchor = {'middle': 'center', 'end': 'right'}.get(properties.get('text-anchor'), 'left')
            face = properties.get('data-face', style[3])
            line = ET.fromstring(art.line(float(element.get('x', '0')), float(element.get('y', '0')),
                                          label, size, fill, face, weight, align=anchor))
            for item in line.iter():
                item.tag = NS + item.tag
            # The line positions itself, so inherited placement belongs to a group around it.
            kept = {key: element.attrib[key] for key in ('transform', 'data-testid', 'opacity', 'clip-path')
                    if key in element.attrib}
            if kept:
                wrapper = ET.Element(NS + 'g', kept)
                wrapper.append(line)
                line = wrapper
            parent.remove(element)
            parent.insert(index, line)

    visit(root, root.attrib)
    definitions = ET.fromstring(art.defs())
    if len(definitions):
        for element in definitions.iter():
            element.tag = NS + element.tag
        root.insert(0, definitions)
        return ET.tostring(root, encoding='unicode') + '\n'
    return content


def lighten(content):
    """Swap the dark note's inks for the paper note's."""
    inks = {dark.lower(): light for dark, light in zip(DARK, LIGHT)}
    return re.sub('#[0-9a-fA-F]{6}', lambda match: inks.get(match[0].lower(), match[0]), content)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cards', nargs='+', type=Path)
    parser.add_argument('--light', action='store_true', help='Also write a -light.svg twin of each card')
    args = parser.parse_args()
    for card in args.cards:
        output = outline(card.read_text(encoding='utf-8'))
        card.write_text(output, encoding='utf-8', newline='\n')
        if args.light:
            card.with_name(f'{card.stem}-light.svg').write_text(lighten(output), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
