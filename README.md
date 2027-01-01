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
| `visidata/` | VisiData config and plugins (gruvbox themes, HTML unescape); see below |
| `ripgrep/` | Ripgrep config |
| `bin/` | Utility scripts (archive extractor, color test, password generator) |
| `gitconfig` | Git config (delta pager, HTTPS fetch and SSH push for GitHub, ff-only) |
| `gitconfig-macos` | macOS keychain credential helper |
| `gpg.conf` | GPG agent settings |
| `.githooks/` | Pre-commit leak guard |
| `archive/` | Legacy configs (ranger, i3, xfce4, fontconfig, old scripts) |

## Install

```sh
git clone https://github.com/tankmek/dotfiles.git ~/dotfiles
python3 ~/dotfiles/link.py            # dry run: shows what would be linked
python3 ~/dotfiles/link.py --apply    # create the links, turn on the leak guard
ya pkg install                           # optional: yazi plugins from package.toml
```

A config is linked only when its program is installed on that machine, so a server
without Ghostty, yazi or VisiData gets none of their files; they show as `skipped`.
Install the program later and run `link.py --apply` again. `--prune` removes this
repository's links for programs that are no longer installed, and `--all` links
everything regardless.

`link.py` never replaces a file that differs from the copy here; it reports it as
`BLOCKED` so you can move it aside. Check the result by running it again: every line
should read `ok` or `skipped`.

## Work overlay

Work files are kept in a second repository, `~/dotfiles-work`, hosted only where work
material is allowed and cloned only on the work machine. It installs its own files. This
repository never links them; it only reads these optional files when they exist:

| File | Read by | When |
|---|---|---|
| `~/.zshenv.work` | `zshenv` | Every shell, last |
| `~/.zprofile.work` | `zprofile` | Once per login, last |
| `~/.zshrc.work.pre` | `zshrc` | Before Oh My Zsh loads (plugins, fpath, zstyle) |
| `~/.zshrc.work` | `zshrc` | Last |
| `$ZSH_CUSTOM/m_*.zsh` | Oh My Zsh | With the other custom files, after `aliases.zsh` |
| `~/.gitconfig.work` | `gitconfig` | Last, so it can override `[user]` and URLs |
| `~/.tmux.work.conf` | `tmux.conf` | Before TPM starts (plugin options) |
| `~/.tmux.work.post.conf` | `tmux.conf` | After TPM |
| `~/.visidata/plugins/m_*.py` | `visidatarc` | With the shared plugins; every `*.py` there is loaded |
| `~/.visidatarc.work` | `visidatarc` | Last, for options |

VisiData needs no import lines: `visidatarc` loads every `*.py` file in
`~/.visidata/plugins`, which is a real folder holding links from both repositories. To add
a work plugin, link an `m_*.py` file into it. A plugin that fails to load shows a warning
and the rest still load. Themes are plain files in this repository, not a submodule.

Nothing breaks when a file is missing, which is the normal state on a personal machine.

## The work machine only pulls

Shared files are changed on a personal machine and pulled at work, never the other way.
To hold that line, make the work clone refuse commits:

```sh
cd ~/dotfiles
python3 link.py --apply              # links, and turns the hook on
git config dotfiles.readonly true    # every commit here now fails with a reminder
```

Updating at work is then `git pull`. A change that is only for work goes in
`~/dotfiles-work`. A change that should be shared is made on a personal machine.

## Leak guard

`link.py --apply` points the clone at `.githooks/`. The pre-commit hook refuses:

- every commit, in a clone where `dotfiles.readonly` is `true`
- files named `m_*`, `*.work`, `*.work.*` or `*.local` (also listed in `.gitignore`)
- added lines that match a pattern in `.leak-patterns`, an untracked file in the
  repository root with one extended regular expression per line

Create `.leak-patterns` on each machine that commits here, for example with internal host
names or project names. The patterns are never committed.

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
