from datetime import datetime
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import URLError
import xml.etree.ElementTree as ET

from scripts import generate_last_signal as signal
from scripts.generate_profile_art import ASSETS, HEADINGS, ROOT

SVG = '{http://www.w3.org/2000/svg}'


class ThemeArtTests(unittest.TestCase):
    def test_committed_svgs_have_accessible_metadata_and_fit_budget(self):
        files = list(ASSETS.rglob('*.svg'))
        self.assertLess(sum(path.stat().st_size for path in ASSETS.rglob('*') if path.is_file()),
                        1_500_000)
        for path in files:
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
