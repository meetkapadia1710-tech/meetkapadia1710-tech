from datetime import date
from pathlib import Path
import sys
import unittest
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from generate_doomsday_countdown import render_countdown


def card_text(day):
    root = ET.fromstring(render_countdown(day))
    return ' '.join(element.text for element in root.findall('.//{http://www.w3.org/2000/svg}text'))


class CountdownTests(unittest.TestCase):
    def test_counts_days_before_release(self):
        self.assertEqual(
            card_text(date(2026, 12, 16)),
            'AVENGERS: DOOMSDAY 02 DAYS UNTIL DEC 18, 2026',
        )
        self.assertEqual(
            card_text(date(2026, 12, 17)),
            'AVENGERS: DOOMSDAY 01 DAY UNTIL DEC 18, 2026',
        )

    def test_shows_in_theaters_through_december_31(self):
        for day in (date(2026, 12, 18), date(2026, 12, 31)):
            with self.subTest(day=day):
                self.assertEqual(
                    card_text(day),
                    'AVENGERS: DOOMSDAY NOW IN THEATERS US RELEASE · DEC 18, 2026',
                )

    def test_shows_internships_from_january_1(self):
        for day in (date(2027, 1, 1), date(2028, 1, 1)):
            with self.subTest(day=day):
                self.assertEqual(card_text(day), 'OPEN TO SDE & FULL-STACK INTERNSHIPS')
