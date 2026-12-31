"""Check dashboard samples, sensor names, translations and release metadata."""
import ast
import json
import re
import unittest
from pathlib import Path

import yaml

from build import COMPONENT, DOMAIN, ROOT


def read_json(path):
    return json.loads(path.read_bytes())


def structure(data):
    if isinstance(data, dict):
        return {key: structure(value) for key, value in data.items()}
    return re.findall(r"\{[^{}]+\}", data)


class PackagingTest(unittest.TestCase):
    def test_manifest(self):
        config = read_json(COMPONENT / "manifest.json")
        self.assertEqual(config["domain"], DOMAIN)
        self.assertTrue(config["config_flow"])
        self.assertEqual(config["version"], "2.1.0")
        self.assertIn("pangweili123/ha-csg-power-grid", config["documentation"])
        self.assertEqual(read_json(ROOT / "hacs.json")["homeassistant"], "2026.2.3")

    def test_language_files(self):
        keys = structure(read_json(COMPONENT / "strings.json"))
        for language in ("en", "zh-Hans"):
            translated = read_json(COMPONENT / "translations" / (language + ".json"))
            self.assertEqual(structure(translated), keys)
        self.assertTrue(read_json(COMPONENT / "translations/en.json")["config"]["step"]["user"]["title"].isascii())

    def test_cards_and_guides(self):
        readings = set(re.findall(r'^SUFFIX_\w+ = "(\w+)"',
                                  (COMPONENT / "const.py").read_text("utf8"), re.M))
        tree = ast.parse((COMPONENT / "sensor.py").read_text("utf8"))
        diagnostics = next(ast.literal_eval(node.value) for node in tree.body
                           if isinstance(node, ast.Assign) and
                           getattr(node.targets[0], "id", None) == "DIAGNOSTICS")
        self.assertEqual((len(readings), len(diagnostics)), (16, 5))
        expected = readings.union(diagnostics)
        for language in ("en", "zh-Hans"):
            example = ROOT / "examples" / f"dashboard.{language}.yaml"
            card = yaml.safe_load(example.read_text("utf8"))
            self.assertEqual(card["type"], "vertical-stack")
            ids = {row["entity"] for group in card["cards"] for row in group["entities"]}
            self.assertEqual(ids, {"sensor.csg_example_" + key for key in expected})
            guide = (ROOT / "docs" / f"usage.{language}.md").read_text("utf8")
            for name in expected:
                self.assertIn(name, guide)

    def test_local_links(self):
        for directory in [ROOT, ROOT / "docs", COMPONENT]:
            for doc in directory.glob("*.md"):
                for link in re.findall(r"\]\(([^)]+)\)", doc.read_text("utf8")):
                    if not link.startswith(("https://", "#")):
                        target = (doc.parent / link.split("#")[0]).resolve()
                        self.assertTrue(target.is_relative_to(ROOT) and target.is_file(), link)
