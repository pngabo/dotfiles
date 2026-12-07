# dotfiles

My macOS setup for TypeScript / React / Next.js, Go, Postgres, Markdown and Git work —
Neovim (NvChad), tmux, Ghostty, zsh.

**🥋 [Neovim Sensei](https://pngabo.github.io/dotfiles/)** — a lesson-by-lesson guide to this Neovim
config with real recordings of every shortcut: motions, selection & clipboard, editing one or many
files, macros, tmux, git, debugging. Mac keys throughout (⌃ ⌥ ⇧).

## What's inside

| Package | Links to | What |
| --- | --- | --- |
| `nvim` | `~/.config/nvim` | NvChad v2.5 · LSP for TS/JS (ts_ls or `tsc --lsp` for TS 7), ESLint, Tailwind, Go, JSON/YAML (SchemaStore), Markdown · save = organize imports → ESLint fix → Prettier · nvim-dap (Next.js server/browser, Node, Vitest, Jest, Go) · gitsigns, fugitive, diffview, lazygit, git-conflict · dadbod-ui (Postgres via `$DATABASE_URL`) |
| `tmux` | `~/.tmux.conf` | prefix ⌃A · vi copy mode → clipboard · `\|` `-` splits · ⌃H/J/K/L across Neovim and tmux panes · resurrect + continuum |
| `ghostty` | `~/.config/ghostty/config.ghostty` | Rose Pine · left ⌥ acts as Alt (needed for ⌥ shortcuts) |
| `zsh` | `~/.zshrc` | oh-my-zsh, git/pnpm/docker aliases, fnm, autosuggestions |
| `git` | `~/.gitconfig` | defaults; your name/email live in `~/.gitconfig.local` (not tracked) |
| `sessionizer` | `~/.local/bin/tmux-sessionizer` | ⌃F in Neovim: fuzzy-pick a project → its own tmux session. Folders in `~/.config/tmux-sessionizer/dirs` |

## Install

```sh
git clone git@github.com:pngabo/dotfiles.git ~/dotfiles
cd ~/dotfiles
brew bundle            # tools from Brewfile (neovim, tmux, fzf, ripgrep, stow, ghostty, nerd font…)
./install.sh           # or pick some:  ./install.sh nvim tmux
```

`install.sh` moves anything already in the way to `~/.dotfiles-backup/<timestamp>/`, then
symlinks with [GNU Stow](https://www.gnu.org/software/stow/). Edit files in place as usual —
`~/.config/nvim` *is* `~/dotfiles/nvim/.config/nvim`, so changes show up in `git status` here.

Then:
- **oh-my-zsh** (for `zsh`): `sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --keep-zshrc`
- **tmux plugins**: `git clone https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm`, start tmux, press ⌃A I
- **Neovim**: open `nvim` — plugins, LSP servers, formatters and debug adapters install themselves (Mason)
- **Ghostty**: ⌘⇧, to reload the config
- Machine-only settings / secrets → `~/.zshrc.local` (sourced if present, not tracked)

Uninstall a package: `stow -D -t ~ tmux` (backups stay in `~/.dotfiles-backup`).

## Neovim Sensei

The site lives in [`docs/`](docs) (GitHub Pages). The lessons and the recording kit that made the
animations are in [`sensei/`](sensei) — re-record after changing the config so the guide stays true.
