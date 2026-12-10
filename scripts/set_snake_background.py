"""Give Platane's snake SVGs dark panels and reduced-motion support."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

from validate_profile_assets import SVG, has_visible_content


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='+', type=Path)
    args = parser.parse_args()

    ET.register_namespace('', SVG[1:-1])
    for path in args.files:
        tree = ET.parse(path)
        root = tree.getroot()
        if root.tag != SVG + 'svg' or not has_visible_content(root):
            raise ValueError(f'Expected a visible snake SVG: {path}')
        x, y, width, height = root.attrib['viewBox'].split()
        root.insert(0, ET.Element(SVG + 'rect', {
            'x': x, 'y': y, 'width': width, 'height': height,
            'rx': '12', 'fill': '#070B09',
        }))
        ET.SubElement(root, SVG + 'style').text = (
            '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }'
        )
        title = ET.Element(SVG + 'title', {'id': 'profile-title'})
        title.text = 'GitHub contribution snake'
        description = root.find(SVG + 'desc')
        if description is None:
            description = ET.SubElement(root, SVG + 'desc')
        description.set('id', 'profile-description')
        description.text = ('An animated snake traces the GitHub contribution calendar. '
                            'Generated with Platane/snk.')
        root.insert(0, title)
        root.set('role', 'img')
        root.set('aria-labelledby', 'profile-title profile-description')
        tree.write(path, encoding='utf-8')


if __name__ == '__main__':
    main()
