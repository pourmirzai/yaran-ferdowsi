"""Review UTF-8 Persian prose, preserving literal and formatted spans."""
import argparse
import json
from pathlib import Path
import re
import sys


ZWNJ = "\u200c"
LETTER = r"[ء-غف-يپچژکگۀی]"
WEST = "0123456789"
EAST = "۰۱۲۳۴۵۶۷۸۹"
ARABIC = "٠١٢٣٤٥٦٧٨٩"
NUMBERS = {
    "persian": str.maketrans(WEST + ARABIC, EAST * 2),
    "latin": str.maketrans(EAST + ARABIC, WEST * 2),
    "keep": {},
}
LETTERS = str.maketrans("يك", "یک")
PUNCT = str.maketrans(",;?", "،؛؟")

# Match formatting before interpreting digits or percent as human-readable text.
LITERAL = re.compile(
    r"""(?mx)
    ^[ ]{0,3}(?P<fence>`{3,}|~{3,})[^\n]*(?:\n(?s:.*?)(?:^[ ]{0,3}(?P=fence)[ \t]*\r?$|\Z)|\Z)
    | `+[^`\n]+`+
    | <!--(?s:.*?)--> | </?[A-Za-z](?:[^<>"']|"[^"]*"|'[^']*')*>
    | &(?:[a-zA-Z]+|\#x[0-9a-fA-F]+|\#[0-9]+);
    | (?:https?://|www\.)[^\s<>]+ | [\w.+-]+@[\w.-]+\.\w+
    | % (?: % | (?:\d+\$|\([^)]+\))? (?:[-+0\#\x20]|'.)*
        (?:\*(?:\d+\$)?|\d+)? (?:\.(?:\*(?:\d+\$)?|\d+))?
        (?:hh|ll|[hlLztj])? [bcdiuoxXfFeEgGaAsSpnrH] )
    | \$?\{(?:[^{}\n]|\{[^{}\n]*\})*\} | \$\d+
    | ^[ \t]*[0-9]+[.)](?=\s)
    | (?<!\w)[0-9]+(?:\.[0-9]+){2,}(?!\w)
    | \b[A-Za-z][A-Za-z.+/-]*[ \t]+[0-9]+(?:\.[0-9]+)*\b
    | \b[A-Za-z][A-Za-z_.:/+-]*[0-9][A-Za-z0-9_.:/+-]*
    | \b[0-9]+[A-Za-z][A-Za-z0-9_.:/+-]*
    """
)
INDENTED = re.compile(LITERAL.pattern + r"| ^(?:[ ]{4}|\t)[^\n]*")


def pieces(text, indent=True):
    """Yield original spans without inserting sentinel characters into the input."""
    start = 0
    for match in (INDENTED if indent else LITERAL).finditer(text):
        yield False, text[start:match.start()]
        yield True, match.group()
        start = match.end()
    yield False, text[start:]


def mostly_fa(s):
    return len(re.findall(LETTER, s)) > len(re.findall("[a-zA-Z]", s))


def edit_prose(s, digits, persian):
    s = s.translate(LETTERS)
    s = re.sub(r"(?<=\S) +ـ+ +(?=\S)", " – ", s)
    s = re.sub(fr"(?<={LETTER})ـ+(?={LETTER})", "", s)
    s = re.sub(fr"(?<![\w‌])(ن?می) +(?={LETTER}+(?:م|ی|د|یم|ید|ند)\b)", rf"\1{ZWNJ}", s)
    s = re.sub(fr"(?<={LETTER}) +(ها(?:ی(?:م|ت|ش|مان|تان|شان)?)?|ترین)(?![\w‌])",
               ZWNJ + r"\1", s)
    s = re.sub(fr"({LETTER}{{2,}}ه) +(ام|ای|ایم|اید|اند)(?![\w‌])",
               r"\1" + ZWNJ + r"\2", s)
    s = re.sub(fr"(?<={LETTER})\.{{3}}(?!\.)", "…", s)
    s = re.sub(r'“([^”\n]+)”|"([^"\n]+)"',
               lambda m: "«" + m[m.lastindex].strip() + "»"
               if persian or mostly_fa(m[m.lastindex]) else m[0], s)
    s = re.sub(r"« +", "«", s)
    s = re.sub(r" +»", "»", s)
    s = re.sub(fr"(?<={LETTER}|[۰-۹»]) +(?=[.،؛؟!,:;?])", "", s)
    if persian:
        s = re.sub(r"(?<=\d) +(?=[.،؛؟!,:;?])", "", s)
    s = re.sub(fr"(?<={LETTER}|»)[,;?]",
               lambda m: m[0].translate(PUNCT) if persian or
               re.match(fr" *{LETTER}", s[m.end():]) else m[0], s)
    s = re.sub(fr"(?<={LETTER})([،؛؟!])(?={LETTER})", r"\1 ", s)
    if persian:
        s = s.translate(NUMBERS[digits])
        if digits == "persian":
            s = re.sub(r"(?<=[۰-۹])%", "٪", s)
    return s


def normalize(text, digits="persian", protect_indent=True):
    output = []
    count = 0
    spans = list(pieces(text, protect_indent))
    visible = "".join("\n" * value.count("\n") if protected else value
                      for protected, value in spans)
    default = mostly_fa(visible)
    directions = [mostly_fa(line) if re.search(fr"{LETTER}|[A-Za-z]", line) else default
                  for line in visible.split("\n")]
    row = 0
    for protected, value in spans:
        if protected:
            count += 1
            output.append(value)
            row += value.count("\n")
            continue
        for n, fragment in enumerate(value.split("\n")):
            if n:
                output.append("\n")
                row += 1
            output.append(edit_prose(fragment, digits, directions[row]))
    result = "".join(output)
    return result, {"protected_spans": count, "changed_lines": sum(
        a != b for a, b in zip(text.split("\n"), result.split("\n")))}


def suggestions(text, style=False, banned=()):
    rules = [
        ("language", "[ةى]", "پیش از تغییر، زبان واژه و املای نام را بررسی کنید."),
        ("maybe_glued_mi", r"\bن?می(?:رود|خواهم|شود|کنیم|بینم|دانم)\b", "مرز پیشوند فعل را ببینید."),
        ("maybe_comparative_tar", r" تر\b", "اگر صفت مقایسه‌ای است، نیم‌فاصله را بسنجید."),
        ("maybe_hamza", r"\bتایید\b", "صورت پیشنهادی: تأیید"),
        ("maybe_spaced_compound", r"\bروش شناسی\b", "صورت پیشنهادی: روش‌شناسی"),
        ("em_dash", "\u2014", "مکث را با لحن و شیوه‌نامهٔ متن بسنجید."),
    ]
    if style:
        for word in ("می‌باشد", "دارای", "توسط", "گردید", "ارتقا یافت", "بدین‌وسیله"):
            rules.append(("style", rf"\b{word}\b", f"«{word}» را در زبان مخاطب هم امتحان کنید."))
    for term in banned:
        if term.strip():
            rules.append(("banned_term", re.escape(term.strip()), "واژه را با قرارداد محصول بسنجید."))
    findings = []
    number = 1
    for protected, span in pieces(text):
        if not protected:
            for i, line in enumerate(span.split("\n")):
                for kind, pattern, hint in rules:
                    for hit in re.finditer(pattern, line):
                        findings.append(dict(line=number+i, type=kind, hint=hint,
                                             context=line[max(0, hit.start()-18):hit.end()+18]))
        number += span.count("\n")
    return findings


def _is_source_file(name):
    return Path(name).suffix.lower() not in ("", ".txt", ".md", ".rst", ".markdown")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", nargs="?", default="-")
    group = cli.add_mutually_exclusive_group()
    for flag in ("check", "fix"):
        group.add_argument("--" + flag, action="store_true")
    for flag in ("style", "json", "in-place", "force", "no-indent-protect"):
        cli.add_argument("--" + flag, action="store_true")
    cli.add_argument("--digits", choices=NUMBERS, default="persian")
    cli.add_argument("--ban", default="")
    opt = cli.parse_args()
    path = None if opt.file == "-" else Path(opt.file)
    if path and _is_source_file(path) and not opt.force:
        cli.error("Extract plain text first. Use --force only for a known prose file.")
    if opt.in_place and (not path or not opt.fix):
        cli.error("--in-place requires --fix and a file")
    if opt.json and opt.fix:
        cli.error("--json reports proposed edits; use without --fix")
    original = path.read_bytes().decode("utf-8") if path else sys.stdin.read()
    edited, stats = normalize(original, opt.digits, not opt.no_indent_protect)
    if opt.fix:
        if opt.in_place:
            path.write_bytes(edited.encode("utf-8"))
        else:
            sys.stdout.write(edited)
        return 0
    changes = [dict(line=n, before=a, after=b) for n, (a, b) in enumerate(
        zip(original.split("\n"), edited.split("\n")), 1) if a != b]
    notes = suggestions(original, opt.style, opt.ban.split(","))
    if opt.json:
        print(json.dumps(dict(changes=changes, suggestions=notes, stats=stats), ensure_ascii=False))
    else:
        for item in changes:
            print("{line}: {before} → {after}".format(**item))
        for item in notes:
            print("{line}: {context} ({hint})".format(**item))
    return int(bool(changes or notes))


if __name__ == "__main__":
    sys.exit(main())
