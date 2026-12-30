"""Run with: python3 scripts/test_check_design.py"""
import pathlib
import tempfile
import unittest

from check_design import check

TOKENS = """:root {
  --palette-bone: #f3e4cf;
  --palette-night: #38060d;
  --color-text: var(--palette-bone);
  --color-bg: var(--palette-night);
  --space-4: 1rem;
  /* @contrast --color-text on --color-bg 4.5 */
}"""


class CheckDesign(unittest.TestCase):
    def run_check(self, content, name="static/a.css", tokens=TOKENS):
        with tempfile.TemporaryDirectory() as folder:
            root = pathlib.Path(folder)
            for file, text in {"static/tokens.css": tokens, name: content}.items():
                (root / file).parent.mkdir(parents=True, exist_ok=True)
                (root / file).write_text(text)
            return check(root)

    def assert_finding(self, expected, *args, **kwargs):
        found = self.run_check(*args, **kwargs)
        self.assertEqual(len(found), 1, found)
        self.assertIn(expected, found[0])

    def test_clean(self):
        self.assertEqual(self.run_check("#add { color: var(--color-text); margin: 0 auto; padding: var(--space-4); }"), [])

    def test_raw_colours(self):
        for value in ("#fff", "#38060d", "rgb(1 2 3)", "oklch(0.5 0.1 20)", "white"):
            with self.subTest(value):
                self.assert_finding("raw colour", f"a {{ color: {value}; }}")

    def test_unknown_token_suggests_a_name(self):
        self.assert_finding("did you mean --color-text?", "a { color: var(--color-txt); }")

    def test_palette_is_private(self):
        self.assert_finding("raw palette colour", "a { color: var(--palette-bone); }")

    def test_raw_spacing_and_type(self):
        for rule in ("padding: 13px", "margin-top: 1rem", "font-size: 14px", "font-weight: 700", "transition: color 200ms"):
            with self.subTest(rule):
                self.assert_finding("raw value", f"a {{ {rule}; }}")

    def test_component_token_may_be_local(self):
        self.assertEqual(self.run_check(".a { --tilt: 3deg; rotate: var(--tilt); }"), [])

    def test_html_styles_and_line_numbers(self):
        self.assert_finding("a.html:2:", '<p>#fff is fine in text</p>\n<p style="color: #fff">x</p>', name="static/a.html")
        self.assert_finding("a.html:2:", "<style>\na { color: #fff; }</style>", name="static/a.html")

    def test_blood_source(self):
        self.assert_finding("raw colour", 'let c = Css.Value.hex("#fff")', name="src/a.blood")
        self.assert_finding("not a design token", 'let s = "var(--color-nope)"', name="src/a.blood")

    def test_low_contrast(self):
        self.assert_finding("contrast 1.00", "", tokens=TOKENS.replace("#38060d", "#f3e4cf"))

    def test_guide_names_real_tokens(self):
        self.assert_finding("DESIGN.md:1", "Use `--color-nope`.", name="DESIGN.md")


if __name__ == "__main__":
    unittest.main()
