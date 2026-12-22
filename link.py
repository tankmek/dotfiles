#!/usr/bin/env python3
"""Link these dotfiles, and an optional private overlay, into the home directory.

Run with no arguments to see what would happen. Run with --apply to create the links.

    link.py                      # dry run
    link.py --apply              # create links, turn on the pre-commit leak guard
    link.py --overlay ~/dotfiles-work --apply

The overlay is a second repository that holds machine-specific or work files and is never
pushed to this repository's remote. It is linked only when its folder exists. Layout:

    zsh/custom/*.zsh   -> $ZSH_CUSTOM/        (for example m_aliases.zsh)
    gitconfig.local    -> ~/.gitconfig.local
    zshenv.local       -> ~/.zshenv.local

An existing file that differs from the repository's copy is never replaced; it is reported
as blocked so the owner can decide what to do with it. A regular file whose content is
identical to the repository's copy is replaced by a link, because nothing is lost.
"""

import argparse
import filecmp
import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = HOME / ".config"
ZSH_CUSTOM = Path(os.environ.get("ZSH_CUSTOM", HOME / ".oh-my-zsh" / "custom"))
DEFAULT_OVERLAY = HOME / "dotfiles-work"

# Repository path -> link location. Folders listed here are linked whole.
LINKS = {
    "zsh/zshenv": HOME / ".zshenv",
    "zsh/zprofile": HOME / ".zprofile",
    "zsh/zshrc": HOME / ".zshrc",
    "gitconfig": HOME / ".gitconfig",
    "tmux/tmux.conf": HOME / ".tmux.conf",
    "vim/vimrc": HOME / ".vimrc",
    "ghostty/config": CONFIG / "ghostty" / "config",
    "ripgrep/config": CONFIG / "ripgrep" / "config",
    "visidata/visidatarc": HOME / ".visidatarc",
    "visidata": HOME / ".visidata",
    "yazi/init.lua": CONFIG / "yazi" / "init.lua",
    "yazi/keymap.toml": CONFIG / "yazi" / "keymap.toml",
    "yazi/package.toml": CONFIG / "yazi" / "package.toml",
    "yazi/yazi.toml": CONFIG / "yazi" / "yazi.toml",
}
OS_LINKS = {
    "darwin": {"gitconfig-macos": HOME / ".gitconfig-macos"},
    "linux": {"gitconfig-linux": HOME / ".gitconfig-linux"},
}
OVERLAY_LINKS = {
    "gitconfig.local": HOME / ".gitconfig.local",
    "zshenv.local": HOME / ".zshenv.local",
}


def planned_links(overlay: Path) -> list[tuple[Path, Path]]:
    """Return (link, target) pairs for this repository and, if present, the overlay."""
    wanted = dict(LINKS)
    wanted.update(OS_LINKS.get(sys.platform, {}))
    pairs = [(link, REPO / source) for source, link in wanted.items()]
    pairs += custom_zsh_links(REPO)
    if overlay.is_dir():
        pairs += [(link, overlay / source) for source, link in OVERLAY_LINKS.items()]
        pairs += custom_zsh_links(overlay)
    return [(link, target) for link, target in pairs if target.exists()]


def custom_zsh_links(root: Path) -> list[tuple[Path, Path]]:
    """Return pairs linking every zsh/custom/*.zsh under root into $ZSH_CUSTOM."""
    return [(ZSH_CUSTOM / target.name, target) for target in sorted(root.glob("zsh/custom/*.zsh"))]


def link_state(link: Path, target: Path) -> str:
    """Classify a link as 'ok', 'missing', 'identical' or 'blocked'."""
    if link.is_symlink():
        return "ok" if link.resolve() == target.resolve() else "blocked"
    if not link.exists():
        return "missing"
    if link.is_file() and target.is_file() and filecmp.cmp(link, target, shallow=False):
        return "identical"
    return "blocked"


def find_collisions(pairs: list[tuple[Path, Path]]) -> list[Path]:
    """Return link locations claimed by more than one target."""
    seen: dict[Path, Path] = {}
    clashes = []
    for link, target in pairs:
        if link in seen and seen[link] != target:
            clashes.append(link)
        seen[link] = target
    return clashes


def enable_hooks(apply: bool) -> None:
    """Point this clone at the tracked hooks so the pre-commit leak guard runs."""
    current = subprocess.run(
        ["git", "-C", str(REPO), "config", "--local", "core.hooksPath"],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    if current == ".githooks":
        print("ok       leak guard (core.hooksPath = .githooks)")
    elif apply:
        subprocess.run(
            ["git", "-C", str(REPO), "config", "--local", "core.hooksPath", ".githooks"],
            check=True,
        )
        print("enabled  leak guard (core.hooksPath = .githooks)")
    else:
        print("would enable leak guard (core.hooksPath = .githooks)")


def main() -> int:
    """Report or create the links; return 1 if anything is blocked."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--apply", action="store_true", help="create the links")
    parser.add_argument(
        "--overlay",
        type=Path,
        default=DEFAULT_OVERLAY,
        help=f"private overlay repository (default: {DEFAULT_OVERLAY})",
    )
    args = parser.parse_args()
    overlay = args.overlay.expanduser()

    pairs = planned_links(overlay)
    print(f"overlay: {overlay} ({'found' if overlay.is_dir() else 'not present, skipped'})")
    clashes = find_collisions(pairs)
    for link in clashes:
        print(f"COLLISION {link} is claimed by both this repository and the overlay")
    if clashes:
        return 1

    blocked = 0
    for link, target in pairs:
        state = link_state(link, target)
        if state == "blocked":
            blocked += 1
            print(f"BLOCKED  {link} exists and differs; move it aside, then run again")
        elif state == "ok":
            print(f"ok       {link}")
        elif args.apply:
            link.parent.mkdir(parents=True, exist_ok=True)
            if state == "identical":
                link.unlink()
            link.symlink_to(target)
            print(f"linked   {link} -> {target}")
        else:
            note = " (replaces an identical file)" if state == "identical" else ""
            print(f"would link {link} -> {target}{note}")
    enable_hooks(args.apply)
    if not args.apply:
        print("Dry run. Add --apply to make these changes.")
    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
