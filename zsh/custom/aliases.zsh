# Shared aliases — symlinked into $ZSH_CUSTOM
if command -v eza >/dev/null 2>&1; then
  alias ls='eza --icons --group-directories-first'
  alias ll='eza -la --icons --group-directories-first --git'
  alias la='eza -a --icons --group-directories-first'
  alias lt='eza --tree --icons --group-directories-first --level=2'
fi

# Only where bat is really installed. $commands is used because zshrc aliases
# bat to itself, which `command -v` would report as found.
if [[ -n "$_bat" ]] && (( $+commands[$_bat] )); then
  alias cat="$_bat --style=plain --paging=never"
fi
