{
  pkgs,
  lib,
  inputs,
  ...
}:
let
  blood = pkgs.callPackage ./nix/blood.nix { };

  # Emil Kowalski's design skills that suit a server-rendered site and load on their own.
  # To update: `devenv update emil-skills`.
  emilSkills = [
    "apple-design"
    "break-ui"
    "emil-design-eng"
    "fix-layout-shift"
    "improve-animations"
    "mobile-native"
    "ui-research"
  ];
in
{
  packages = [
    blood
    pkgs.python3 # scripts/check_design.py
  ];

  files = {
    # Blood's own agent skill, from the same release as the compiler.
    ".agents/skills/blood".source = "${blood}/libexec/blood/share/skill";
  }
  // lib.genAttrs' emilSkills (name: {
    name = ".agents/skills/emil/${name}";
    value.source = "${inputs.emil-skills}/skills/${name}";
  });

  enterTest = ''
    blood --version
    blood check
    blood lint
    blood test
    python3 scripts/test_check_design.py
    python3 scripts/check_design.py
    test -f .agents/skills/blood/SKILL.md
    for skill in ${toString emilSkills}; do
      test -f ".agents/skills/emil/$skill/SKILL.md"
    done
  '';
}
