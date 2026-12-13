"""Find candidate readings in the workshop's bilingual notebooks."""
import argparse
import csv
import json
from pathlib import Path
import re
import sys
import unicodedata


def load(name):
    with (Path(__file__).with_name("data") / name).open(encoding="utf-8") as stream:
        return [tuple(record) for record in csv.reader(stream, delimiter="\t") if record]


def key(value):
    value = unicodedata.normalize("NFC", value.casefold())
    return " ".join(value.translate(str.maketrans("يك‌", "یک ")).split())


def matches(entries, text, column):
    source = key(text)
    found = []
    for row in entries:
        term = key(row[column])
        suffix = "" if column or len(term) < 3 or term.endswith("s") else "(?:es|s)?"
        hit = re.search(r"(?<!\w)" + re.escape(term) + suffix + r"(?!\w)", source)
        if hit:
            found.append((hit.start(), row))
    return [row for _, row in sorted(found)]


def find_en(rows, text):
    return matches(rows, text, 0)


def find_fa(rows, text):
    return matches(rows, text, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-")
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--json", action="store_true")
    options = parser.parse_args()
    text = sys.stdin.read() if options.file == "-" else Path(options.file).read_text(encoding="utf-8")
    result = {}
    for book in ("glossary", "idioms"):
        rows = matches(load(book + ".tsv"), text, int(options.reverse))
        result[book] = [dict(en=en, fa=fa, note=note) for en, fa, note in rows]
    if options.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        for entries in result.values():
            for item in entries:
                print("{en}\t{fa}\t{note}".format(**item))


if __name__ == "__main__":
    main()
