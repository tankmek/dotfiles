#!/usr/bin/env python3
"""Link these dotfiles into the home directory.

Run with no arguments to see what would happen. Run with --apply to create the links.

    link.py            # dry run
    link.py --apply    # create links, turn on the pre-commit leak guard

Only files from this repository are linked. Work files come from a separate private
repository that installs itself; this repository only reads the optional files it
provides (~/.zshrc.work, ~/.gitconfig.work and so on, listed in the README).

VisiData plugins are linked one by one into ~/.visidata/plugins, which stays a real
folder so that plugins from the work repository can sit next to them.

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

# Repository path -> link location.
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
    "yazi/init.lua": CONFIG / "yazi" / "init.lua",
    "yazi/keymap.toml": CONFIG / "yazi" / "keymap.toml",
    "yazi/package.toml": CONFIG / "yazi" / "package.toml",
    "yazi/yazi.toml": CONFIG / "yazi" / "yazi.toml",
}
OS_LINKS = {
    "darwin": {"gitconfig-macos": HOME / ".gitconfig-macos"},
    "linux": {"gitconfig-linux": HOME / ".gitconfig-linux"},
}


def planned_links() -> list[tuple[Path, Path]]:
    """Return (link, target) pairs for every file this repository provides."""
    wanted = dict(LINKS)
    wanted.update(OS_LINKS.get(sys.platform, {}))
    pairs = [(link, REPO / source) for source, link in wanted.items()]
    pairs += [(ZSH_CUSTOM / t.name, t) for t in sorted(REPO.glob("zsh/custom/*.zsh"))]
    pairs += [
        (HOME / ".visidata" / "plugins" / t.name, t)
        for t in sorted(REPO.glob("visidata/plugins/*.py"))
    ]
    return [(link, target) for link, target in pairs if target.exists()]


def link_state(link: Path, target: Path) -> str:
    """Classify a link as 'ok', 'missing', 'identical' or 'blocked'."""
    if link.resolve() == target.resolve():
        # Also true when a parent folder is itself a link into this repository.
        return "ok"
    if link.is_symlink():
        return "blocked"
    if not link.exists():
        return "missing"
    if link.is_file() and target.is_file() and filecmp.cmp(link, target, shallow=False):
        return "identical"
    return "blocked"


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
    args = parser.parse_args()

    blocked = 0
    for link, target in planned_links():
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
