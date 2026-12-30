# Agent instructions

## Agent-first UX

The most important UX of this project is, and always will be, the agent's: how
easily and how well an agent can interface with the system. People use the
browser UI to see things, upload files and track progress, but it comes second.

- Design the agent interface first, then build the UI on top of it.
- Anything a user can do or see in the browser, an agent must be able to do or
  read without a browser.
- When agent ergonomics and UI polish conflict, choose agent ergonomics.

## Styling

- Read `DESIGN.md` before writing HTML or CSS. All design values live in
  `static/tokens.css`; never write raw colours, sizes or fonts anywhere else.
- Reuse the classes in `static/components.css`. Examples: `static/design.html`.
- Before calling styling work done, run `python3 scripts/check_design.py`.

## Working with Blood

- Load the `blood` skill before touching `.blood` files, and don't guess syntax
  from Rust. The two look alike, but Blood has no `let mut` or `as` casts, and
  puts `needs` and `fails` after the return type. If the skill is missing, enter
  the devenv shell: it links the skill to `.agents/skills/blood`.
- Run Blood through devenv: `devenv shell -- blood ...`. Never use `blood update`
  or the install script. To change the version, edit `nix/blood.nix`.
- Before calling work done, run `blood check`, `blood lint` and `blood test`.
- Search with `blood pkg search` and `blood map --sig` before writing a helper.
