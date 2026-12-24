from datetime import datetime
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import generate_last_signal as signal
from generate_profile_art import ASSETS, CARD_WIDTH, HEADINGS, ROOT, project_layout
from note_art import DARK, LIGHT
from outline_cards import lighten, outline
from outlined_type import Type
from validate_profile_assets import EXPECTED_ASSETS, validate_assets

SVG = '{http://www.w3.org/2000/svg}'


class ThemeArtTests(unittest.TestCase):
    def test_linked_pictures_stay_on_one_line(self):
        """GitHub ends the paragraph at a line-leading <source>, which empties the <picture>."""
        readme = (Path(__file__).resolve().parents[1] / 'README.md').read_text(encoding='utf-8')
        self.assertNotRegex(readme, r'<a [^>]*><picture>[ \t]*\n')

    def test_readme_images_exist_and_each_theme_fits_budget(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        images = set(re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme))
        self.assertGreater(len(images), 50)
        for name in sorted(images):
            with self.subTest(image=name):
                self.assertTrue((ROOT / name).is_file(), 'README image is missing from assets')
        # Visitors download one theme, and never the fonts or the social preview.
        light = {name for name in images if name.endswith('-light.svg')}
        for theme in (light, images - light):
            self.assertLess(sum((ROOT / name).stat().st_size for name in theme), 1_500_000)

    def test_committed_svgs_have_accessible_metadata_and_stay_small(self):
        for path in ASSETS.rglob('*.svg'):
            with self.subTest(path=path.name):
                root = ET.parse(path).getroot()
                self.assertLess(path.stat().st_size, 150_000)
                self.assertTrue(root.findtext(SVG + 'title'))
                self.assertTrue(root.findtext(SVG + 'desc'))

    def test_heading_variants_and_project_cards_match_source(self):
        for slug, heading in HEADINGS.items():
            for variant in ('', '-light'):
                root = ET.parse(ASSETS / f'headings/{slug}{variant}.svg').getroot()
                self.assertEqual(root.findtext(SVG + 'title'), heading)
        groups = json.loads((ROOT / 'data/projects.json').read_text(encoding='utf-8'))
        for projects in groups.values():
            heights = set()
            for project in projects:
                root = ET.parse(ASSETS / 'projects' / f'{project["slug"]}.svg').getroot()
                self.assertEqual(root.findtext(SVG + 'title'), project['name'])
                heights.add(root.attrib['height'])
            self.assertEqual(len(heights), 1)

    def test_project_card_text_stays_inside_the_card(self):
        text = Type()
        groups = json.loads((ROOT / 'data/projects.json').read_text(encoding='utf-8'))
        for project in (item for projects in groups.values() for item in projects):
            titles, subtitles, stack, _ = project_layout(project)
            for lines, size, face, weight in ((titles, 42, 'serif', 400), (subtitles, 19, 'sans', 600),
                                              (stack, 17, 'sans', 500)):
                for line in lines:
                    with self.subTest(project=project['slug'], line=line):
                        self.assertLessEqual(text.measure(line, size, face, weight), CARD_WIDTH - 46)

    def test_outlined_error_cards_are_still_rejected(self):
        card = ('<svg xmlns="http://www.w3.org/2000/svg"><rect width="9" height="9"/>'
                '<text class="header">{}</text></svg>')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, EXPECTED_ASSETS[2])
            for message in ('Something went wrong!', 'API rate limit exceeded'):
                with self.subTest(message=message):
                    path.write_text(outline(card.format(message)), encoding='utf-8')
                    self.assertNotIn('<text', path.read_text(encoding='utf-8'))
                    with self.assertRaisesRegex(ValueError, 'error card'):
                        validate_assets(Path(tmp), [path.name])
            path.write_text(outline(card.format('754 commits')), encoding='utf-8')
            self.assertEqual(validate_assets(Path(tmp), [path.name]), 1)

    def test_light_twins_swap_every_ink_and_text_stays_readable(self):
        self.assertEqual(lighten(' '.join(DARK).lower()), ' '.join(LIGHT))
        self.assertEqual(lighten('#3178c6'), '#3178c6')

        def luminance(color):
            channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
            return sum(share * (value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4)
                       for share, value in zip((.2126, .7152, .0722), channels))

        for ink in (DARK, LIGHT):
            for role in ('ink', 'soft', 'gold', 'emerald'):
                for ground in (ink.ground, '#0D1117' if ink is DARK else '#FFFFFF'):
                    with self.subTest(role=role, ground=ground):
                        bright, dim = sorted((luminance(getattr(ink, role)), luminance(ground)), reverse=True)
                        self.assertGreaterEqual((bright + .05) / (dim + .05), 4.5)

    def test_signal_selects_latest_public_push_and_escapes_the_name(self):
        pushed_at, name = signal.latest_public_repo([
            {'name': 'private', 'private': True, 'pushed_at': '2026-12-10T23:00:00Z'},
            {'name': 'latest<&', 'private': False, 'pushed_at': '2026-12-10T01:00:00Z'},
            {'name': 'older', 'private': False, 'pushed_at': '2026-12-09T23:00:00Z'},
        ])
        self.assertEqual(pushed_at, datetime.fromisoformat('2026-12-10T01:00:00+00:00'))
        self.assertIn('latest<&', ET.fromstring(signal.render_signal(pushed_at, name))
                      .findtext(SVG + 'desc'))

    def test_signal_api_failure_leaves_the_previous_file_intact(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp, 'last-signal.svg')
            output.write_text('previous snapshot', encoding='utf-8')
            with patch('sys.argv', ['signal', 'example', '--output', str(output)]), \
                    patch.object(signal.urllib.request, 'urlopen', side_effect=URLError('offline')):
                with self.assertRaises(SystemExit) as error:
                    signal.main()
            self.assertEqual(error.exception.code, 1)
            self.assertEqual(output.read_text(encoding='utf-8'), 'previous snapshot')
