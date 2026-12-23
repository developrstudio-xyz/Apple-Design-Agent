"""Check that a checkout is usable without private setup or generated files."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/apple-ui-design"


class Package(unittest.TestCase):
    def test_plugin_and_skill_paths(self):
        config = ROOT / ".claude-plugin"
        plugin = json.loads((config / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((config / "marketplace.json").read_text(encoding="utf-8"))
        entry = next(p for p in market["plugins"] if p["name"] == plugin["name"])
        self.assertEqual((ROOT / entry["source"]).resolve(), ROOT)
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        name = re.search(r"^name: (.+)$", skill, flags=re.M).group(1)
        self.assertEqual(SKILL.name, name)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("/" + plugin["name"] + ":" + name, readme)
        self.assertIn(plugin["name"] + "@" + market["name"], readme)
        self.assertIn("$" + name, (SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))

    def test_relative_links(self):
        for doc in ROOT.rglob("*.md"):
            text = doc.read_text(encoding="utf-8")
            for target in re.findall(r'(?:\]\(|(?:href|src)=")([^")]+)', text):
                if target.startswith(("https://", "#")):
                    continue
                path = (doc.parent / target.split("#")[0]).resolve()
                self.assertTrue(path.is_relative_to(ROOT) and path.exists(), f"{doc.name}: {target}")

    def test_portable_guide(self):
        generated = subprocess.check_output(
            [sys.executable, "-B", str(SKILL / "scripts/portable.py")], cwd=ROOT)
        guide = (ROOT / "docs/portable.md").read_text(encoding="utf-8")
        self.assertEqual(guide, generated.decode("utf-8"))
        for ref in (SKILL / "references").glob("*.md"):
            heading = ref.read_text(encoding="utf-8").splitlines()[0]
            self.assertIn("#" + heading + "\n", guide, ref.name)

    def test_accessibility_review_routes(self):
        chapter = SKILL / "references/accessibility.md"
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("(references/accessibility.md)", entry)
        for name in ("shared", "preflight", "report"):
            ref = chapter.with_name(name + ".md").read_text(encoding="utf-8")
            self.assertIn("(accessibility.md)", ref, name)
        portable = (ROOT / "docs/portable.md").read_text(encoding="utf-8")
        for check in ("Largest Dynamic Type sizes", "VoiceOver labels"):
            self.assertIn(check, entry)
            self.assertIn("### " + check + "\n", portable)
        for size in range(1, 6):
            self.assertIn("AX" + str(size), chapter.read_text(encoding="utf-8"))

    def test_readme_copy(self):
        # Commands, file names, URLs and Markdown tables require their punctuation.
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        text = re.sub(r"`[^`]+`|<[^>]+>|\]\([^)]+\)|^\|[ |:-]+\|$", "", text, flags=re.M)
        self.assertNotRegex(text, "[-—]")


if __name__ == "__main__":
    unittest.main()
