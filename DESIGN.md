# Design: Nocturne

A red night over a row of houses, with one window lit. Gothic, warm and calm.
The drama belongs to the page header and headings. Data stays plain and easy to
scan.

This file says when to use each token. The values are only in
[`static/tokens.css`](static/tokens.css).

## Files

| File | Holds |
|---|---|
| `static/tokens.css` | Every design value. The only file with raw colours or sizes |
| `static/base.css` | Fonts and plain HTML elements |
| `static/components.css` | Reusable classes |
| `static/design.html` | Every component and token, live. Copy markup from here |

Load the three stylesheets in that order. To view the reference page:
`python3 -m http.server 8000 -d static`, then open
<http://localhost:8000/design.html>.

## Rules

1. Use tokens by purpose. Never use `--palette-*` or a raw value outside
   `tokens.css`.
2. Look in `components.css` before writing a new class.
3. If no token fits, add one to `tokens.css`, named by purpose, and explain it
   here if its use isn't obvious. Don't bend an existing one.
4. Run `python3 scripts/check_design.py` after any styling change.

## Colour

The theme is dark only. There is no light mode.

- **Red is the brand, so red never means "error".** Warnings use
  `--color-text-warning` and always say what is wrong in words.
- `--color-text-attention` marks what needs doing soon. Use it sparingly, like
  the one lit window.
- `--color-progress` is for progress: the timeline, sliders and meters.
- `--color-action` fills the main button. Use one per view, and
  `.button-quiet` for the rest.
- `--color-bg-raised` sets a notice apart. `--color-bg-sunken` is for form
  fields and full-width bands.
- `--color-line` is decorative. Edges people must see, such as form fields, use
  `--color-line-control`.
- When you put text on a new background, add an `@contrast` line for the pair in
  `tokens.css`.

## Type

- `--font-display` (blackletter) is for headings, house names and the current
  step. Never use it for sentences, labels, buttons, table cells or amounts, and
  never below `--text-xl` or in capitals.
- `--font-body` is for everything else. It runs small, so `--text-sm` is the
  smallest size allowed.
- Put `.num` on money, dates in columns and anything that updates, so digits
  line up.

## Layout

- One `.scene` header per page, on main pages only. Forms and detail pages
  start with a plain `h1`.
- One column, up to `--size-page`. Long text and logs stop at `--size-prose`.
- Separate things with space and thin lines, not boxes. No shadows or rounded
  cards.

## Motion

Only buttons move, on press. Never animate amounts or charts. Reduced motion is
handled in `base.css`.

## Words

Headings can be atmospheric ("Until the keys", "The debt"). Everything else is
plain: labels, buttons, warnings and amounts say exactly what they mean.
