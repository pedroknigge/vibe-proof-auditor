#!/usr/bin/env python3
"""site/ is a static page: its version, links, ids and facts must be true."""

from __future__ import annotations

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

from vibe_proof_auditor import checklist_contract

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
REPO = "https://github.com/pedroknigge/vibe-proof-auditor"


class Page(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: list[str] = []
        self.links: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if key == "id":
                self.ids.append(value or "")
            elif key in ("href", "src"):
                self.links.append(value or "")


class SiteTests(unittest.TestCase):
    def setUp(self) -> None:
        self.version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.html = (SITE / "index.html").read_text(encoding="utf-8")
        self.llms = (SITE / "llms.txt").read_text(encoding="utf-8")
        self.page = Page()
        self.page.feed(self.html)

    def test_version_is_the_release_version(self) -> None:
        for name, text in (("index.html", self.html), ("llms.txt", self.llms)):
            named = set(re.findall(r"\b\d+\.\d+\.\d+\b", text))
            self.assertEqual(
                named, {self.version}, f"update the version in site/{name}"
            )
        self.assertIn(f'"softwareVersion": "{self.version}"', self.html)

    def test_links_and_ids_resolve(self) -> None:
        self.assertEqual(len(self.page.ids), len(set(self.page.ids)), "duplicate id")
        links = self.page.links + re.findall(r"\]\((\S+?)\)", self.llms)
        for link in links:
            if link.startswith("#"):
                self.assertIn(link[1:], self.page.ids, link)
            elif link.startswith(f"{REPO}/blob/main/"):
                self.assertTrue((ROOT / link.split("/blob/main/")[1]).is_file(), link)
            elif not link.startswith("https://"):
                self.assertTrue((SITE / link).is_file(), link)

    def test_scored_item_count_matches_the_inventory(self) -> None:
        count = len(checklist_contract.scored_items())
        self.assertIn(
            f'<span class="stat__value">{count}</span>'
            '<span class="stat__label">scored items in the ledger</span>',
            self.html,
        )
        self.assertEqual(self.html.count('class="card cat-card"'), 10)


if __name__ == "__main__":
    unittest.main()
