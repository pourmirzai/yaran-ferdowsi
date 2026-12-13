import json
from pathlib import Path
import shutil
import sys


root = Path(__file__).resolve().parents[1]
manifest = Path(".claude-plugin/plugin.json")
market = Path(".claude-plugin/marketplace.json")
plugin = json.loads((root / manifest).read_text())
entry = json.loads((root / market).read_text())["plugins"][0]
if any(plugin[key] != entry[key] for key in ("name", "version")):
    sys.exit("Plugin and marketplace name/version must match.")

target = Path(sys.argv[1]).expanduser().resolve()
if target.is_relative_to(root):
    sys.exit("Choose an empty destination outside this checkout.")
target.mkdir(parents=True, exist_ok=False)
skill = Path("skills/yaran-ferdowsi")
files = [manifest, market, Path("LICENSE"), Path("NOTICE")]
files.extend(skill / name for name in (
    "SKILL.md", "LICENSE", "NOTICE", "scripts/lookup.py", "scripts/persian_lint.py",
    "scripts/data/glossary.tsv", "scripts/data/idioms.tsv",
))
files.extend(path.relative_to(root) for path in (root / skill / "references").glob("[a-z]*.md"))
for file in files:
    if (root / file).resolve() != root / file:
        sys.exit(f"Unexpected symlink: {file}")
    (target / file).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / file, target / file)
print(plugin["name"], plugin["version"], target)
