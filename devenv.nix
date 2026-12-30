{ pkgs, ... }:
let
  blood = pkgs.callPackage ./nix/blood.nix { };
in
{
  packages = [ blood ];

  # Blood's own agent skill, from the same release as the compiler.
  files.".agents/skills/blood".source = "${blood}/libexec/blood/share/skill";

  enterTest = ''
    blood --version
    test -f .agents/skills/blood/SKILL.md
  '';
}
