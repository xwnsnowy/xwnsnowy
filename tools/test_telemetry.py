from datetime import date, timedelta
import unittest
from xml.etree import ElementTree
import telemetry as t


class ProfileTests(unittest.TestCase):
    def test_streak(self):
        self.assertEqual(t.streak([0, 1, 3, 0, 1]), (1, 2))
        self.assertEqual(t.streak([1, 1, 0]), (0, 2))

    def test_calendar_and_scope(self):
        days = [{'date': (date(2025, 1, 1)+timedelta(i)).isoformat(), 'contributionCount': 0}
                for i in range(365)]
        repo = dict(isPrivate=False, isFork=False, stargazerCount=1,
                    primaryLanguage={'name': 'A&B'})
        def request(cursor):
            return dict(contributionsCollection=dict(contributionCalendar=dict(weeks=[{'contributionDays': days}])),
                        repositories=dict(pageInfo=dict(hasNextPage=not cursor, endCursor='next'),
                                          nodes=[repo, dict(repo, isPrivate=True), dict(repo, isFork=True)]))
        data = t.collect(request)
        self.assertEqual(data[1:], (2, 2, {'A&B': 2}))
        for svg in t.render(*data).values():
            ElementTree.fromstring(svg)
        days.pop()
        with self.assertRaises(ValueError):
            t.collect(request)

    def test_chart_dates(self):
        days = [(date(2025,1,1) + timedelta(i), int(i in (281, 287, 363, 364))) for i in range(365)]
        svg = t.activity(days)
        self.assertIn('31 Dec', svg)
        self.assertIn('15 Oct', svg)
        self.assertEqual(svg.count('>2</text>'), 2)
        self.assertEqual(t.flight(days).count('style="animation:collect'), 4)
        self.assertEqual(t.city(days).count('stroke-dasharray="2 4"'), 4)

    def test_long_activity(self):
        days = [(date(2025,1,1) + timedelta(i), 1) for i in range(365)]
        self.assertEqual(t.streak([n for _, n in days]), (365, 365))
        self.assertEqual(t.flight(days).count('style="animation:collect'), 182)
        self.assertEqual(t.activity(days).count('>7</text>'), 12)

    def test_readme_assets(self):
        import re
        body = (t.OUT.parent / 'README.md').read_text()
        assets = re.findall(r'(?:src|srcset)="[^"]*/assets/([^"]+)"', body)
        assets = [name.split('?')[0] for name in assets]
        self.assertEqual(set(assets), {p.name for p in t.OUT.glob('*.svg')})
        for asset in assets:
            svg = (t.OUT / asset).read_text()
            root = ElementTree.fromstring(svg)
            self.assertIn('prefers-reduced-motion', svg)
            self.assertNotIn('<script', svg)
            self.assertNotIn('foreignObject', svg)
            ids = {el.get('id') for el in root.iter() if el.get('id')}
            self.assertTrue(set(re.findall(r'url\(#([^)]+)\)', svg)) <= ids)

    def test_profile_navigation(self):
        import re
        readme = (t.OUT.parent / 'README.md').read_text()
        headings = re.findall(r'^### (.+)$', readme, re.MULTILINE)
        # GitHub prefixes the IDs on the rendered profile with user-content-.
        targets = {'user-content-' + title.lower().replace(' ', '-') for title in headings}
        links = re.findall(r'href="#([^"]+)"', readme)
        self.assertTrue(links)
        self.assertTrue(set(links) <= targets)

    def test_chart_versioning(self):
        source = '<img src="./assets/stats.svg"> <img src="./assets/city.svg">'
        first = t.versioned_readme(source, {'stats': b'first'})
        self.assertIn('city.svg"', first)
        self.assertIn('https://raw.githubusercontent.com/xwnsnowy/xwnsnowy/main/assets/stats.svg?v=', first)
        self.assertEqual(t.versioned_readme(first, {'stats': b'first'}), first)
        self.assertNotEqual(t.versioned_readme(first, {'stats': b'next'}), first)
        with self.assertRaises(ValueError):
            t.versioned_readme(source + source, {'stats': b'first'})
