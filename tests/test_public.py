import csv
import json
import re
import unittest
from html.parser import HTMLParser
from urllib.parse import urlsplit

from verify import DATA, DOCS, verify_grades, verify_notes, verify_probes


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.grades = json.loads((DATA / "grades.json").read_bytes())
        self.review = json.loads((DATA / "review.json").read_bytes())
        with (DATA / "probes.csv").open(newline="") as f:
            self.probes = list(csv.DictReader(f))

    def test_saved_evidence(self):
        verify_grades(self.grades)
        verify_notes(self.review)
        verify_probes(self.probes)

    def test_duplicate_replay(self):
        self.grades[-1] = self.grades[0]
        with self.assertRaises(ValueError):
            verify_grades(self.grades)

    def test_mismatched_artifact(self):
        self.grades[0]["submission_sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            verify_grades(self.grades)

    def test_altered_grade(self):
        self.grades[0]["reward"] = 0
        with self.assertRaises(ValueError):
            verify_grades(self.grades)

    def test_missing_probe(self):
        with self.assertRaises(ValueError):
            verify_probes(self.probes[:-1])

    def test_altered_inversion(self):
        self.review["mismatches"][0]["expected"] = 2
        with self.assertRaises(ValueError):
            verify_notes(self.review)


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.targets = [], []

    def handle_starttag(self, tag, attrs):
        for attr, value in attrs:
            if attr == "id":
                self.ids.append(value)
            if attr in ("href", "src"):
                self.targets.append(value)


class SiteTests(unittest.TestCase):
    def test_links(self):
        for path in DOCS.glob("*.html"):
            with self.subTest(path=path):
                self.check_page(path)

    def check_page(self, path):
        page = Links()
        page.feed(path.read_text(encoding="utf8"))
        self.assertEqual(len(set(page.ids)), len(page.ids))
        for link in page.targets:
            u = urlsplit(link)
            if u.scheme in ("mailto", "https"):
                continue
            if u.path:
                target = (DOCS / u.path).resolve()
                self.assertTrue(target.is_relative_to(DOCS) and target.is_file(), link)
            if u.fragment:
                destination = page
                if u.path:
                    destination = Links()
                    destination.feed(target.read_text(encoding="utf8"))
                self.assertIn(u.fragment, destination.ids)

    def test_markdown_files(self):
        for md in DOCS.parent.glob("*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf8")):
                if not urlsplit(link).scheme:
                    self.assertTrue((md.parent / link).exists(), link)
