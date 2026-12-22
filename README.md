# Michael's Dotfiles

Shared configuration files for macOS and Debian/Ubuntu systems. This repository is public
and holds only what is safe on every machine. Work and machine-specific files live in a
separate private overlay repository (see [Work overlay](#work-overlay)).

## Directory Structure

| Directory / File | Description |
|---|---|
| `link.py` | Creates the symlinks into the home directory; dry run by default |
| `zsh/` | Zsh config (Oh My Zsh): `zshenv`, `zprofile`, `zshrc`, and `custom/` |
| `bash/` | Bash shell config and aliases |
| `vim/` | Vim config with vim-plug and gruvbox |
| `tmux/` | Tmux config with TPM and powerkit |
| `ghostty/` | Ghostty terminal config |
| `yazi/` | Yazi file manager config (plugins are installed from `package.toml`) |
| `visidata/` | VisiData config and plugins (DFIR helpers, gruvbox themes) |
| `ripgrep/` | Ripgrep config |
| `bin/` | Utility scripts (archive extractor, color test, password generator) |
| `gitconfig` | Git config (delta pager, HTTPS fetch and SSH push for GitHub, ff-only) |
| `gitconfig-macos`, `gitconfig-linux` | Per-OS credential helpers |
| `gpg.conf` | GPG agent settings |
| `Brewfile` | Homebrew packages |
| `.githooks/` | Pre-commit leak guard |
| `archive/` | Legacy configs (ranger, i3, xfce4, fontconfig, old scripts) |

## Install

```sh
git clone https://github.com/tankmek/dotfiles.git ~/dotfiles
python3 ~/dotfiles/link.py            # dry run: shows what would be linked
python3 ~/dotfiles/link.py --apply    # create the links, turn on the leak guard
brew bundle --file ~/dotfiles/Brewfile   # optional
ya pkg install                           # optional: yazi plugins from package.toml
```

`link.py` never replaces a file that differs from the copy here; it reports it as
`BLOCKED` so you can move it aside. Check the result by running it again: every line
should read `ok`.

## Work overlay

Work files are kept in a second repository, `~/dotfiles-work`, hosted only where work
material is allowed and cloned only on the work machine. It has no remote on this
repository's host, so a stray `git push` cannot publish it.

Layout that `link.py` understands:

| In `~/dotfiles-work` | Linked to | Used for |
|---|---|---|
| `zsh/custom/m_*.zsh` | `$ZSH_CUSTOM/` | Work aliases and functions |
| `gitconfig.local` | `~/.gitconfig.local` | Work git identity and settings |
| `zshenv.local` | `~/.zshenv.local` | Work environment variables |

How the pieces meet:

- Oh My Zsh sources every `$ZSH_CUSTOM/*.zsh` in alphabetical order, so `aliases.zsh`
  from this repository loads first and `m_aliases.zsh` can override it. The `m_` prefix
  keeps the names from colliding; `link.py` stops if both repositories claim one name.
- `gitconfig` ends with an include of `~/.gitconfig.local`, so the overlay can override
  `[user]`. Git skips the include when the file is missing.
- `zshenv` sources `~/.zshenv.local` when it exists.

Set up on the work machine:

```sh
mkdir -p ~/dotfiles-work/zsh/custom && cd ~/dotfiles-work && git init -b main
mv ~/.oh-my-zsh/custom/m_*.zsh zsh/custom/
printf '[user]\n    email = WORK_ADDRESS\n' > gitconfig.local
git add -A && git commit -m "Start work overlay"
python3 ~/dotfiles/link.py --apply
```

Check: `ls -l ~/.oh-my-zsh/custom/m_*.zsh` shows links into `~/dotfiles-work`, and
`git config user.email` prints the work address.

## Leak guard

`link.py --apply` points the clone at `.githooks/`. The pre-commit hook refuses:

- files named `m_*` or `*.local` (also listed in `.gitignore`)
- added lines that match a pattern in `.leak-patterns`, an untracked file in the
  repository root with one extended regular expression per line

Create `.leak-patterns` on each machine that commits here, for example with internal host
names or project names. The patterns are never committed.

## Changing shared files from the work machine

The work machine clones over HTTPS and needs no GitHub credentials to pull. Opening a
pull request does need a GitHub login, so to send a change back without one, commit it
locally and export it as a patch:

```sh
git format-patch origin/main --stdout > ~/dotfiles-change.patch
```

Apply it on a personal machine with `git am < dotfiles-change.patch`, then push from there.

## Key Tools

eza, bat, fzf, zoxide, ripgrep, delta, yazi, visidata

```
_________________________
< dotfiles >
-------------------------
      \   ^__^
       \  (oo)\_______
          (__)\       )\/\
              ||----w |
              ||     ||
```
