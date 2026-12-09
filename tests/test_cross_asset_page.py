"""Tests for the cross-asset-regime-lens web page template. Run with: python3 -m unittest discover -s tests"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "skills" / "cross-asset-regime-lens" / "references" / "page-template.html"
TEMPLATES = ROOT / "skills" / "cross-asset-regime-lens" / "references" / "templates.md"

REPORT_RE = re.compile(r'<script type="application/json" id="report">(.*?)</script>', re.S)
FRAMEWORK_STAGES = [
    ["扩张", "边际收紧", "抽流动性", "修复"],
    ["平稳", "局部走阔", "扩散", "修复"],
    ["加杠杆", "拥挤", "去杠杆中", "出清"],
    ["收紧", "中性", "被动托底", "主动出手"],
    ["紧缺加速", "紧平衡", "松动", "过剩"],
    ["主题驱动", "验证期", "去泡沫", "盈利重估"],
]


def load_report():
    html = PAGE.read_text(encoding="utf-8")
    match = REPORT_RE.search(html)
    if match is None:
        raise AssertionError("page-template.html has no report JSON block")
    return html, json.loads(match.group(1))


class PageTemplateTest(unittest.TestCase):
    def setUp(self):
        self.html, self.report = load_report()

    def test_top_level_fields(self):
        for key in ["title", "asof", "finding", "confidence", "kpis", "layers", "order", "vol",
                    "chain", "landing", "watch", "falsify", "gaps", "sources", "footer"]:
            self.assertIn(key, self.report)

    def test_six_layers_use_the_framework_stages(self):
        items = self.report["layers"]["items"]
        self.assertEqual(len(items), 6)
        for item, stages in zip(items, FRAMEWORK_STAGES):
            self.assertEqual(item["stages"], stages)
            self.assertIn(item["current"], range(4))
            self.assertTrue(item["evidence"])

    def test_chain_has_four_to_seven_links_and_one_weakest(self):
        links = self.report["chain"]["links"]
        self.assertTrue(4 <= len(links) <= 7)
        self.assertEqual(sum(1 for link in links if link.get("weak")), 1)
        for link in links:
            self.assertTrue(link["ko"], "every link needs a falsifier")
        for row in self.report["chain"]["analogy"]:
            self.assertEqual(len(row), 2, "an analogy row needs both similarities and differences")

    def test_drawdowns_are_positive_numbers(self):
        for asset in self.report["order"]["assets"]:
            self.assertGreaterEqual(asset["trough"], asset["current"])
            self.assertGreaterEqual(asset["current"], 0)
            self.assertIn(asset["tag"], ["D", "E", "R", "I", "S"])

    def test_volatility_tables_line_up(self):
        vol = self.report["vol"]
        for row in vol["table"]:
            self.assertEqual(len(row), 4)
        for row in vol["base"]:
            self.assertEqual(len(row), 4)
        self.assertIn(vol["base_current"], range(len(vol["base"])))

    def test_watch_rows_have_four_columns(self):
        for row in self.report["watch"]["rows"]:
            self.assertEqual(len(row), 4)

    def test_position_keeps_its_disclaimer(self):
        position = self.report.get("position")
        if position is not None:
            self.assertIn("不是投资建议", position["note"])
            for row in position["rows"]:
                self.assertEqual(len(row), 2)

    def test_sources_are_https(self):
        self.assertTrue(self.report["sources"])
        for source in self.report["sources"]:
            self.assertTrue(source["url"].startswith("https://"), source["url"])
            self.assertIn(source["tag"], ["D", "E", "R", "I", "S"])

    def test_page_renders_text_not_markup(self):
        self.assertIn("const esc=", self.html)
        for value in json.dumps(self.report, ensure_ascii=False).split('"'):
            self.assertNotRegex(value, r"<[a-zA-Z/]", "JSON values must be plain text")

    def test_page_loads_nothing_but_google_fonts(self):
        for url in re.findall(r'(?:src|href)="(https?://[^"]+)"', self.html):
            self.assertRegex(url, r"^https://fonts\.(googleapis|gstatic)\.com(/|$)")

    def test_templates_doc_describes_every_field_group(self):
        doc = TEMPLATES.read_text(encoding="utf-8")
        self.assertIn("模板 E", doc)
        for field in ["layers.items", "order.assets", "chain.links", "watch.rows", "position"]:
            self.assertIn(field, doc)


if __name__ == "__main__":
    unittest.main()
