"""Exercise the installed tools' public command lines on Persian text."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/yaran-ferdowsi/scripts"


def run(script, text, *args, status=0):
    result = subprocess.run([sys.executable, "-B", SCRIPTS / script, *args],
                            input=text, capture_output=True, encoding="utf-8")
    if result.returncode != status:
        raise AssertionError((result.returncode, result.stderr, result.stdout))
    return result.stdout


def fix(text, *args):
    return run("persian_lint.py", text, "--fix", *args)


class WorkshopTools(unittest.TestCase):
    def test_template_roundtrip(self):
        tokens = "%1$s %2$05d %3$.2f %d %% %s %(name)s {name} {0:02d} {{ count }} ${id}"
        for policy, number in (("keep", "12"), ("persian", "۱۲"), ("latin", "12")):
            with self.subTest(policy=policy):
                self.assertEqual(fix(f"نتيجه {tokens} برای 12 كتاب ها", "--digits", policy),
                                 f"نتیجه {tokens} برای {number} کتاب‌ها")

    def test_prose_roundtrip(self):
        cases = [
            ("مي روم و نمی دانم چرا?", "می‌روم و نمی‌دانم چرا؟"),
            ("مبلغ ١٢٣ تومان, تخفیف 20%", "مبلغ ۱۲۳ تومان، تخفیف ۲۰٪"),
            ('گفت "خانه ام" ; سال 1400 .', "گفت «خانه‌ام»؛ سال ۱۴۰۰."),
            ("می ناب و خاک تر", "می ناب و خاک تر"),
            ("موسى و فاطمة", "موسى و فاطمة"),
            ("1. نوشته هایش را خواندم...", "1. نوشته‌هایش را خواندم…"),
            ("Hello, book 3?\nسال 2026", "Hello, book 3?\nسال ۲۰۲۶"),
            ("پروژه روی Python 3 و v2.7.1", "پروژه روی Python 3 و v2.7.1"),
            ("نام `v1` و user@example.org و https://x.test/a?x=12",)*2,
            ('<p title="من 12">كجا?</p>', '<p title="من 12">کجا؟</p>'),
            ("```txt\nمي رود 123\n```\nمي روم", "```txt\nمي رود 123\n```\nمی‌روم"),
            ("    12 كلمه\nدو كتاب", "    12 كلمه\nدو کتاب"),
        ]
        for original, expected in cases:
            with self.subTest(original=original):
                self.assertEqual(fix(original), expected)
                self.assertEqual(fix(expected), expected)

    def test_check_ignores_protected_values(self):
        report = json.loads(run("persian_lint.py", "سلام %1$s", "--json"))
        self.assertEqual(report["changes"], [])
        text = "کارت‌ها\nكره و تایید و کرالر و می‌باشد"
        report = json.loads(run("persian_lint.py", text, "--check", "--json",
                                "--style", "--ban", "کرالر", status=1))
        self.assertEqual(report["changes"][0]["line"], 2)
        self.assertEqual({entry["type"] for entry in report["suggestions"]},
                         {"style", "banned_term", "maybe_hamza"})

    def test_file_safety(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "page.php"
            raw = "كتاب ها %2$s\r\n".encode()
            path.write_bytes(raw)
            run("persian_lint.py", "", "--fix", "--in-place", path, status=2)
            self.assertEqual(path.read_bytes(), raw)
            path = path.rename(path.with_suffix(".txt"))
            run("persian_lint.py", "", "--fix", path)
            self.assertEqual(path.read_bytes(), raw)
            run("persian_lint.py", "", "--fix", "--in-place", path)
            self.assertEqual(path.read_bytes(), "کتاب‌ها %2$s\r\n".encode())

    def test_bilingual_matching(self):
        data = json.loads(run("lookup.py", "Aid, crawlers and a close call.", "--json"))
        self.assertEqual([item["en"] for item in data["glossary"]], ["crawler"])
        self.assertEqual(data["idioms"][0]["fa"], "به خیر گذشت")
        reverse = run("lookup.py", "شماره پست و كد و شمارهٔ پيگيري", "--reverse")
        self.assertIn("tracking number", reverse)
        for notebook in (SCRIPTS / "data").glob("*.tsv"):
            for line in notebook.read_text().splitlines():
                self.assertEqual(len(line.split("\t")), 3, line)


if __name__ == "__main__":
    unittest.main()
