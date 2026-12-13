import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "yaran-ferdowsi"


class ReleaseChecks(unittest.TestCase):
    def test_skill_frontmatter(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(match)
        fields = dict(line.split(": ", 1) for line in match.group(1).splitlines())
        self.assertEqual(fields["name"], SKILL.name)
        self.assertRegex(fields["name"], r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
        self.assertTrue(0 < len(fields["description"]) <= 1024)

    def test_plugin_marketplace_and_required_files(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())
        self.assertEqual(plugin["name"], "yaran-ferdowsi")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertRegex(plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(market["plugins"][0]["version"], plugin["version"])
        self.assertEqual(market["plugins"][0]["source"], "./")
        self.assertEqual(market["plugins"][0]["license"], plugin["license"])
        for name in ("LICENSE", "NOTICE"):
            self.assertEqual((ROOT / name).read_bytes(), (SKILL / name).read_bytes())
        self.assertIn(plugin["license"], (ROOT / "LICENSE").read_text())
        for path in ("SKILL.md", "LICENSE", "NOTICE", "scripts/persian_lint.py"):
            self.assertTrue((SKILL / path).is_file(), path)

    def test_workshop_routes(self):
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())
        skill = (SKILL / "SKILL.md").read_text()
        description = skill.split("---", 2)[1]
        general = {"yaran", "ferdowsi", "yf"}
        individual = ["obeyd", "kasravi", "miremad", "jamalzadeh", "dehkhoda",
                      "najafi", "nima", "saadi", "shafiei", "neyrizi"]
        self.assertEqual(set(plugin["commands"]), general.union(individual))
        for alias, command in plugin["commands"].items():
            if alias == "miremad":
                self.assertIn("yf design", command["content"])
                self.assertIn("yf design", description)
            elif alias in general:
                self.assertRegex(description, rf"\b{alias}\b")
            self.assertIn(f'{plugin["name"]}:{SKILL.name}', command["content"])
            self.assertIn("$ARGUMENTS", command["content"])
        roster = skill.split("| یار |", 1)[1].split("\n\n", 1)[0]
        roles = re.findall(r"^\| ([^|]+?) \| [^|]+ \| `references/([^`]+)` \|$", roster, re.M)
        self.assertEqual(len(set(name for name, _ in roles)), 10)
        self.assertEqual({f for _, f in roles}, {p.name for p in (SKILL / "references").glob("*.md")})
        self.assertEqual(len(roles), len(individual))
        for alias, (name, path) in zip(individual, roles):
            self.assertIn(name, plugin["commands"][alias]["content"])
            self.assertIn(name, (SKILL / "references" / path).read_text())

    def test_bidi_guidance(self):
        text = (SKILL / "references/dev-rtl-ui.md").read_text()
        self.assertIn('<bdi dir="ltr">', text)
        self.assertIn('dir="auto"', text)
        self.assertNotIn("Persian never starts a line", text)

    def test_sensitive_patterns_ignored(self):
        text = (ROOT / ".gitignore").read_text().splitlines()
        for rule in (".env", ".env.*", ".firecrawl/", "sandbox/"):
            self.assertIn(rule, text)


if __name__ == "__main__":
    unittest.main()
