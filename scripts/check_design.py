#!/usr/bin/env python3
"""Fails when styling bypasses the design tokens.

Usage: python3 scripts/check_design.py [repo root]
Prints one `file:line: problem` per finding. Exit 0 when clean, 1 when not.
"""
import difflib
import pathlib
import re
import sys

TOKENS = "static/tokens.css"
SKIP = {"notes", "node_modules", "target", "scripts"}  # plus every dot-directory
SUFFIXES = {".css", ".html", ".blood"}

COMMENT = re.compile(r"/\*.*?\*/", re.S)
DECLARED = re.compile(r"(?<![\w-])(--[\w-]+)\s*:\s*([^;}]+)")
USED = re.compile(r"var\(\s*(--[\w-]+)")
RAW_COLOUR = re.compile(r"(?<![\w&])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b(?!-)|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\(")
BLOOD_COLOUR = re.compile(r"\bValue\.(?:hex|rgb|oklch)\(|\"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6})\"")
DECLARATION = re.compile(r"(?<![\w-])([a-z-]+)\s*:\s*([^;{}]+)")
MUST_USE_TOKEN = re.compile(
    r"^(?:font-size|font-family|font-weight|line-height|border-radius|gap|row-gap|column-gap"
    r"|(?:margin|padding)(?:-[a-z-]+)?|transition(?:-duration)?|animation(?:-duration)?)$"
)
COLOUR_PROPERTY = re.compile(r"^(?:color|background|background-color|fill|stroke|outline|border|border-[a-z-]*color|accent-color)$")
NAMED_COLOUR = re.compile(r"\b(?:white|black|red|darkred|crimson|maroon|grey|gray|orange|yellow|gold|green|blue|pink|purple|brown)\b")
RAW_LENGTH = re.compile(r"(?<![\w.-])-?(?:\d*\.)?\d+(?:px|rem|em|ms|s|vw|vh|pt)\b")
CONTRAST = re.compile(r"@contrast (--[\w-]+) on (--[\w-]+) ([\d.]+)")


def blank(match):
    """Removes text but keeps line numbers."""
    return re.sub(r"[^\n]", " ", match[0])


def line_of(text, position):
    return text.count("\n", 0, position) + 1


def css_parts(path, text):
    """Returns the CSS in a file, with everything else blanked out."""
    if path.suffix == ".css":
        return COMMENT.sub(blank, text)
    if path.suffix == ".html":
        keep = [m.span(1) for m in re.finditer(r"<style[^>]*>(.*?)</style>|\Z", text, re.S) if m[1]]
        keep += [m.span(1) for m in re.finditer(r'\sstyle="([^"]*)"', text)]
        out = list(re.sub(r"[^\n]", " ", text))
        for start, end in keep:
            out[start:end] = text[start:end]
            if end < len(out) and out[end] != "\n":
                out[end] = ";"
        return COMMENT.sub(blank, "".join(out))
    return ""


def resolve(name, tokens, seen=()):
    if name in seen or name not in tokens:
        return None
    value = tokens[name].strip()
    alias = re.fullmatch(r"var\((--[\w-]+)\)", value)
    return resolve(alias[1], tokens, (*seen, name)) if alias else value


def luminance(colour):
    channels = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    light, dark = sorted((luminance(a), luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def check(root):
    root = pathlib.Path(root)
    source = (root / TOKENS).read_text()
    tokens = dict(DECLARED.findall(COMMENT.sub(blank, source)))
    found = []

    def unknown(where, name):
        close = difflib.get_close_matches(name, [t for t in tokens if not t.startswith("--palette-")], 1)
        hint = f", did you mean {close[0]}?" if close else f", see {TOKENS}"
        found.append(f"{where}: {name} is not a design token{hint}")

    for match in USED.finditer(COMMENT.sub(blank, source)):
        if match[1] not in tokens:
            unknown(f"{TOKENS}:{line_of(source, match.start())}", match[1])
    for match in CONTRAST.finditer(source):
        where = f"{TOKENS}:{line_of(source, match.start())}"
        front, back, minimum = match[1], match[2], float(match[3])
        colours = [resolve(name, tokens) for name in (front, back)]
        if not all(c and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in colours):
            found.append(f"{where}: {front} on {back} must both resolve to #rrggbb colours")
        elif (ratio := contrast(*colours)) < minimum:
            found.append(f"{where}: {front} on {back} has contrast {ratio:.2f}, needs {minimum:g}")

    for path in sorted(p for p in root.rglob("*") if p.suffix in SUFFIXES and p.is_file()):
        relative = path.relative_to(root)
        if str(relative) == TOKENS or any(p in SKIP or p.startswith(".") for p in relative.parts[:-1]):
            continue
        text = path.read_text()
        css = css_parts(path, text)
        local = {name for name, _ in DECLARED.findall(css)}
        where = lambda position: f"{relative}:{line_of(text, position)}"
        for match in USED.finditer(COMMENT.sub(blank, text)):
            if match[1].startswith("--palette-"):
                found.append(f"{where(match.start())}: {match[1]} is a raw palette colour, use a --color-* token")
            elif match[1] not in tokens and match[1] not in local:
                unknown(where(match.start()), match[1])
        colours = BLOOD_COLOUR.finditer(text) if path.suffix == ".blood" else ()
        for match in colours:
            found.append(f"{where(match.start())}: raw colour {match[0]}, use a --color-* token")
        for match in DECLARATION.finditer(css):
            name, value = match[1], re.sub(r"\burl\([^)]*\)", "", match[2])
            spot = where(match.start())
            if raw := RAW_COLOUR.search(value):
                found.append(f"{spot}: raw colour {raw[0]} in {name}, use a --color-* token")
            elif COLOUR_PROPERTY.match(name) and (raw := NAMED_COLOUR.search(re.sub(r"--[\w-]+", "", value))):
                found.append(f"{spot}: raw colour {raw[0]} in {name}, use a --color-* token")
            in_font_face = "@font-face" in css[max(0, css.rfind("}", 0, match.start())) : match.start()]
            if MUST_USE_TOKEN.match(name) and not in_font_face:
                raw = RAW_LENGTH.search(value)
                literal = name in {"font-family", "font-weight", "line-height"} and "var(" not in value and value.strip() != "inherit"
                if raw or literal:
                    found.append(f"{spot}: raw value {raw[0] if raw else value.strip()} in {name}, use a token")

    guide = root / "DESIGN.md"
    if guide.exists():
        text = guide.read_text()
        for match in re.finditer(r"`(--[\w-]+)`", text):
            if match[1] not in tokens:
                unknown(f"DESIGN.md:{line_of(text, match.start())}", match[1])
    return found


if __name__ == "__main__":
    problems = check(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent)
    print("\n".join(problems) or "design check passed")
    sys.exit(bool(problems))
