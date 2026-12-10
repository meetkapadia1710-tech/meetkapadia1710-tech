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
        tree.write(path, encoding='utf-8')


if __name__ == '__main__':
    main()
