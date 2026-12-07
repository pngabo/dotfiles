#!/usr/bin/env bash
# Link these dotfiles into $HOME with GNU Stow.
#   ./install.sh                 all packages
#   ./install.sh nvim tmux       only some
# Anything already in the way is moved to ~/.dotfiles-backup/<timestamp>/ first.
set -euo pipefail
cd "$(dirname "$0")"
command -v stow >/dev/null || { echo "Install stow first:  brew install stow  (or: brew bundle)"; exit 1; }

ALL=(nvim tmux zsh git ghostty sessionizer)
PKGS=("${@:-${ALL[@]}}")
BACKUP="$HOME/.dotfiles-backup/$(date +%Y%m%d-%H%M%S)"

targets() {
  case $1 in
    nvim)        echo "$HOME/.config/nvim" ;;
    tmux)        echo "$HOME/.tmux.conf" ;;
    zsh)         echo "$HOME/.zshrc" ;;
    git)         echo "$HOME/.gitconfig" ;;
    ghostty)     echo "$HOME/.config/ghostty"
                 echo "$HOME/Library/Application Support/com.mitchellh.ghostty/config.ghostty"
                 echo "$HOME/Library/Application Support/com.mitchellh.ghostty/config" ;;
    sessionizer) echo "$HOME/.local/bin/tmux-sessionizer"
                 echo "$HOME/.config/tmux-sessionizer" ;;
  esac
}

for p in "${PKGS[@]}"; do
  # keep your git identity out of the repo: move [user] into ~/.gitconfig.local
  if [[ $p == git && -f ~/.gitconfig && ! -L ~/.gitconfig && ! -f ~/.gitconfig.local ]]; then
    awk '/^\[user\]/{on=1;print;next} /^\[/{on=0} on' ~/.gitconfig > ~/.gitconfig.local
    [[ -s ~/.gitconfig.local ]] && echo "git identity → ~/.gitconfig.local" || rm ~/.gitconfig.local
  fi
  while IFS= read -r t; do
    if [[ -e $t && ! -L $t ]]; then
      mkdir -p "$BACKUP$(dirname "${t#$HOME}")"
      mv "$t" "$BACKUP${t#$HOME}"
      echo "backed up ${t/#$HOME/~}"
    fi
  done < <(targets "$p")
done

mkdir -p ~/.config ~/.local/bin
stow -v -t "$HOME" "${PKGS[@]}"
echo "done. Backups (if any): ${BACKUP/#$HOME/~}"
[[ -f ~/.gitconfig.local ]] || echo "tip: set your git identity in ~/.gitconfig.local  ([user] name = … / email = …)"
