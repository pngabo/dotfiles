-- Custom keymaps, loaded on top of NvChad's defaults.
-- Leader key is <Space> (NvChad default).

require "nvchad.mappings"

local map = vim.keymap.set

-- ============================================================
-- General
-- ============================================================

-- Enter command mode with ; instead of Shift-:
map("n", ";", ":", { desc = "Enter command mode" })

-- Exit insert mode by typing jk (faster than reaching for Esc)
map("i", "jk", "<ESC>", { desc = "Exit insert mode" })

-- Disable Q (Ex mode) - easy to hit by accident, rarely wanted
map("n", "Q", "<nop>")

-- Save from any mode with Ctrl-s
map({ "n", "i", "v" }, "<C-s>", "<cmd> w <cr>", { desc = "Save file" })

-- ============================================================
-- Editing
-- ============================================================

-- Move the selected lines up/down; reindents and keeps the selection
map("v", "J", ":m '>+1<CR>gv=gv", { desc = "Move selection down" })
map("v", "K", ":m '<-2<CR>gv=gv", { desc = "Move selection up" })

-- Join line below (J) without the cursor jumping to the join point:
-- set mark z, join, jump back to mark
map("n", "J", "mzJ`z", { desc = "Join line, keep cursor position" })

-- Paste over a selection without overwriting the yank register
-- ("_d deletes into the black hole register, then P pastes what you had)
map("x", "<leader>p", [["_dP]], { desc = "Paste without losing register" })

-- Yank to the macOS system clipboard (the + register) so you can
-- Cmd-V the text in other apps
map({ "n", "v" }, "<leader>y", [["+y]], { desc = "Yank to system clipboard" })
map("n", "<leader>Y", [["+Y]], { desc = "Yank line to system clipboard" })

-- Search & replace the word under the cursor across the whole file;
-- leaves the command line open with the cursor positioned to type
-- the replacement (case-sensitive, whole-word match).
-- (<leader>rw, not <leader>s: that prefix is taken by the split keys below)
map("n", "<leader>rw", [[:%s/\<<C-r><C-w>\>/<C-r><C-w>/gI<Left><Left><Left>]],
  { desc = "Replace word under cursor" })

-- Make the current file executable (chmod +x) without leaving vim.
-- (<leader>cx, not <leader>x: NvChad uses <leader>x to close the buffer)
map("n", "<leader>cx", "<cmd>!chmod +x %<CR>", { silent = true, desc = "Make file executable" })

-- ============================================================
-- Scrolling & search: keep the cursor line centered
-- ============================================================

-- Half-page jumps recenter the screen (zz) so your eyes never move
map("n", "<C-d>", "<C-d>zz", { desc = "Half page down, centered" })
map("n", "<C-u>", "<C-u>zz", { desc = "Half page up, centered" })

-- Next/previous search hit stays centered and unfolds if needed (zv)
map("n", "n", "nzzzv", { desc = "Next match, centered" })
map("n", "N", "Nzzzv", { desc = "Previous match, centered" })

-- ============================================================
-- Quickfix & location list
-- ============================================================

-- Cycle quickfix entries (e.g. grep results, compiler errors), centered
map("n", "]q", "<cmd>cnext<CR>zz", { desc = "Next quickfix item" })
map("n", "[q", "<cmd>cprev<CR>zz", { desc = "Previous quickfix item" })

-- Cycle location-list entries (window-local quickfix), centered
map("n", "<leader>k", "<cmd>lnext<CR>zz", { desc = "Next location-list item" })
map("n", "<leader>j", "<cmd>lprev<CR>zz", { desc = "Previous location-list item" })

-- ============================================================
-- Windows, splits & tabs
-- ============================================================
-- Ctrl-h/j/k/l: move between nvim splits AND tmux panes seamlessly.
-- NvChad's default mappings (loaded above) override vim-tmux-navigator
-- with plain <C-w>h etc., which can't leave nvim, so re-claim them here.
map("n", "<C-h>", "<cmd>TmuxNavigateLeft<CR>", { desc = "Navigate left (nvim/tmux)" })
map("n", "<C-j>", "<cmd>TmuxNavigateDown<CR>", { desc = "Navigate down (nvim/tmux)" })
map("n", "<C-k>", "<cmd>TmuxNavigateUp<CR>", { desc = "Navigate up (nvim/tmux)" })
map("n", "<C-l>", "<cmd>TmuxNavigateRight<CR>", { desc = "Navigate right (nvim/tmux)" })

map("n", "<leader>sv", "<C-w>v", { desc = "Split window vertically" })
map("n", "<leader>sh", "<C-w>s", { desc = "Split window horizontally" })
map("n", "<leader>se", "<C-w>=", { desc = "Equalize split sizes" })
map("n", "<leader>sx", ":close<CR>", { desc = "Close current split" })

map("n", "<leader>to", ":tabnew<CR>", { desc = "Open new tab" })
map("n", "<leader>tx", ":tabclose<CR>", { desc = "Close current tab" })
map("n", "<leader>tn", ":tabn<CR>", { desc = "Next tab" })
map("n", "<leader>tp", ":tabp<CR>", { desc = "Previous tab" })

-- ============================================================
-- tmux
-- ============================================================

-- Open tmux-sessionizer in a new tmux window: fuzzy-pick a project
-- directory and jump to (or create) a tmux session for it.
-- Requires the tmux-sessionizer script somewhere in PATH.
map("n", "<C-f>", "<cmd>silent !tmux neww tmux-sessionizer<CR>", { desc = "tmux sessionizer" })

-- ============================================================
-- LSP
-- ============================================================

-- Format: use <leader>fm (NvChad default, runs conform/prettier).
-- `==` is left as Vim's native "reindent line".

-- Show available code actions (auto-imports, quick fixes, refactors)
map("n", "<leader>co", vim.lsp.buf.code_action, { desc = "LSP code action" })

-- ============================================================
-- Plugins
-- ============================================================

-- vim-maximizer: temporarily maximize the current split, toggle back
-- to restore the original layout. Requires 'szw/vim-maximizer'.
map("n", "<leader>sm", ":MaximizerToggle<CR>", { desc = "Toggle maximize split" })

-- Telescope pickers
map("n", "<leader>fg", "<cmd>Telescope live_grep<CR>", { desc = "Live grep in project" })
map("n", "<leader>ff", "<cmd>Telescope find_files<cr>", { desc = "Find files" })
map(
  "n",
  "<leader>fp",
  "<cmd>Telescope find_files follow=true no_ignore=true hidden=true<CR>",
  { desc = "Find ALL files (hidden + ignored)" }
)

-- Git keymaps (hunks, blame, fugitive, diffview, lazygit) live with
-- their plugins in lua/plugins/init.lua, all under <leader>g / ]h [h.

-- Organize TS imports (sort + remove unused) on demand
-- (OrganizeImports is defined in options.lua; it also runs on save)
map("n", "<leader>oi", function()
  _G.OrganizeImports(0)
end, { desc = "Organize TS imports" })
