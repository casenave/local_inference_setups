"""Regression tests for the checked-in benchmark dataset and report generator."""
import csv
import shutil
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import render_benchmarks as report


class ReportTests(unittest.TestCase):
    def test_registered_configurations(self):
        configs, rows, historical = report.load_data()
        self.assertTrue(rows)
        self.assertTrue(historical)
        self.assertTrue(all(r["config_id"] in configs for r in rows))

    def test_svg_outputs_are_valid_xml(self):
        for path, content in report.outputs().items():
            if path.suffix == ".svg":
                with self.subTest(path=path):
                    xml = ET.fromstring(content)
                    self.assertTrue(xml.tag.endswith("svg"))
                    self.assertIn("viewBox", xml.attrib)

    def test_outputs_are_deterministic(self):
        self.assertEqual(report.outputs(), report.outputs())

    def test_inconsistent_cache_counts_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            shutil.copytree(report.DATA, path, dirs_exist_ok=True)
            file = path / "measurements.csv"
            with file.open(newline="", encoding="utf-8") as stream:
                reader = csv.DictReader(stream)
                rows = list(reader)
                fields = reader.fieldnames
            rows[0]["evaluated_prompt_tokens"] = "999999"
            with file.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.DictWriter(stream, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            with patch.object(report, "DATA", path):
                with self.assertRaisesRegex(ValueError, r"cached \+ evaluated"):
                    report.load_data()


if __name__ == "__main__":
    unittest.main()
