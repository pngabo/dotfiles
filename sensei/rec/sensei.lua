-- Neovim Sensei — recording overlay (loaded only while recording demos)
--   * keycast: shows the keys being pressed as chips, top-right
--   * :Cap <text>  shows a caption banner at the bottom ( :Cap  alone hides it)
-- Typing a :Cap command is never shown in the keycast.

local api = vim.api
local ns = api.nvim_create_namespace "sensei"

-- Rose Pine Dawn palette (matches the user's NvChad theme)
local c = {
  base = "#faf4ed", surface = "#fffaf3", overlay = "#f2e9e1", text = "#575279",
  love = "#b4637a", gold = "#ea9d34", rose = "#d7827e", pine = "#286983",
  foam = "#56949f", iris = "#907aa9",
}
api.nvim_set_hl(0, "SenseiKey", { fg = c.base, bg = c.iris, bold = true })
api.nvim_set_hl(0, "SenseiKeyNew", { fg = c.base, bg = c.love, bold = true })
api.nvim_set_hl(0, "SenseiKeyText", { fg = c.base, bg = c.pine, bold = true })
api.nvim_set_hl(0, "SenseiKeyWin", { bg = "NONE" })
api.nvim_set_hl(0, "SenseiCap", { fg = c.base, bg = c.pine, bold = true })
api.nvim_set_hl(0, "SenseiCapBorder", { fg = c.pine, bg = "NONE" })

------------------------------------------------------------------------
-- keycast
------------------------------------------------------------------------
local chips = {} ---@type {text:string, kind:string}[]
local kbuf = api.nvim_create_buf(false, true)
local kwin
local fade = vim.uv.new_timer()

local named = {
  Space = "SPC", CR = "⏎", Esc = "esc", BS = "⌫", Tab = "tab", Up = "↑", Down = "↓",
  Left = "←", Right = "→", lt = "<", Del = "⌦",
}
local mods = { C = "⌃", M = "⌥", A = "⌥", S = "⇧", D = "⌘" }

-- "<C-S-w>" -> "⌃⇧W", "<M-i>" -> "⌥I", "<S-Tab>" -> "⇧tab", "<Esc>" -> "esc"
local function mac(k)
  local inner = k:match "^<(.+)>$"
  if not inner then return k end
  local prefix, key = "", inner
  while true do
    local m, rest = key:match "^([CMASD])%-(.+)$"
    if not m then break end
    prefix, key = prefix .. mods[m], rest
  end
  key = named[key] or key
  if prefix ~= "" and #key == 1 then key = key:upper() end
  return prefix .. key
end

local function render()
  if #chips == 0 then
    if kwin and api.nvim_win_is_valid(kwin) then api.nvim_win_close(kwin, true) end
    kwin = nil
    return
  end
  local parts, hls, col = {}, {}, 0
  for i, chip in ipairs(chips) do
    local t = " " .. chip.text .. " "
    parts[#parts + 1] = t
    local group = chip.kind == "text" and "SenseiKeyText" or (i == #chips and "SenseiKeyNew" or "SenseiKey")
    hls[#hls + 1] = { col, col + #t, group }
    col = col + #t + 1
  end
  local line = table.concat(parts, " ")
  api.nvim_buf_set_lines(kbuf, 0, -1, false, { line })
  api.nvim_buf_clear_namespace(kbuf, ns, 0, -1)
  for _, h in ipairs(hls) do
    api.nvim_buf_set_extmark(kbuf, ns, 0, h[1], { end_col = h[2], hl_group = h[3] })
  end
  local width = vim.fn.strdisplaywidth(line)
  local cfg = {
    relative = "editor", row = 1, col = vim.o.columns - width - 2, width = width, height = 1,
    style = "minimal", focusable = false, zindex = 250, noautocmd = true,
  }
  if kwin and api.nvim_win_is_valid(kwin) then
    api.nvim_win_set_config(kwin, cfg)
  else
    kwin = api.nvim_open_win(kbuf, false, cfg)
    vim.wo[kwin].winhighlight = "Normal:SenseiKeyWin"
    vim.wo[kwin].winblend = 0
  end
end

local function push(text, kind)
  local last = chips[#chips]
  if kind == "text" and last and last.kind == "text" then
    last.text = (last.text .. text):sub(-24)
  else
    chips[#chips + 1] = { text = text, kind = kind or "key" }
    while #chips > 6 do table.remove(chips, 1) end
  end
  vim.schedule(render)
  fade:stop()
  fade:start(2600, 0, vim.schedule_wrap(function()
    chips = {}
    render()
  end))
end

local function tokens(str)
  local out, i = {}, 1
  while i <= #str do
    local special = str:match("^<[^<>]+>", i)
    if special then
      out[#out + 1] = special
      i = i + #special
    else
      local ch = vim.fn.strcharpart(str:sub(i), 0, 1)
      out[#out + 1] = ch
      i = i + #ch
    end
  end
  return out
end

local cmd_typed = false -- was the current cmdline opened by a key the user typed?

vim.on_key(function(_, typed)
  -- only keys physically typed by the user (not what mappings expand to)
  if not typed or typed == "" then return end
  if vim.fn.keytrans(typed) == "<C-G>" then return end -- shown as Alt-i by the mapping
  local mode = api.nvim_get_mode().mode:sub(1, 1)
  if mode == "c" then return end -- cmdline shown as one chip on leave
  for _, k in ipairs(tokens(vim.fn.keytrans(typed))) do
    if (mode == "n" or mode == "v" or mode == "V" or mode == "\22") and (k == ":" or k == ";" or k == "/" or k == "?") then
      cmd_typed = true -- shown as a whole command on CmdlineLeave
    elseif (mode == "i" or mode == "t" or mode == "R") and (vim.fn.strchars(k) == 1 or k == "<Space>") then
      push(k == "<Space>" and " " or k, "text")
    else
      push(mac(k), "key")
    end
  end
end, ns)

api.nvim_create_autocmd("CmdlineLeave", {
  callback = function()
    local was_typed = cmd_typed
    cmd_typed = false
    if not was_typed or vim.v.event.abort then return end -- mapping-driven cmdlines stay hidden
    local line, kind = vim.fn.getcmdline(), vim.fn.getcmdtype()
    local bare = line:gsub("^'<,'>", "")
    if bare:match "^Cap" or bare:match "^Press" or bare:match "^lua Sensei" then return end
    if kind == ":" or kind == "/" or kind == "?" then
      push(kind .. line, "key")
    end
  end,
})

------------------------------------------------------------------------
-- captions
------------------------------------------------------------------------
local cbuf = api.nvim_create_buf(false, true)
local cwin

local function caption(text)
  if cwin and api.nvim_win_is_valid(cwin) then api.nvim_win_close(cwin, true) end
  cwin = nil
  if not text or text == "" then return end
  local line = "   " .. text .. "   "
  local width = vim.fn.strdisplaywidth(line)
  api.nvim_buf_set_lines(cbuf, 0, -1, false, { "", line, "" })
  cwin = api.nvim_open_win(cbuf, false, {
    relative = "editor", row = vim.o.lines - 7, col = math.floor((vim.o.columns - width) / 2),
    width = width, height = 3, style = "minimal", focusable = false, zindex = 240,
    noautocmd = true,
  })
  vim.wo[cwin].winhighlight = "Normal:SenseiCap"
end

api.nvim_create_user_command("Cap", function(o)
  caption(o.args)
  vim.schedule(function() api.nvim_echo({ { "" } }, false, {}) vim.cmd "redraw" end)
end, { nargs = "*" })
-- :Press <A-i>  — send a key the recorder can't type (shown in the keycast)
api.nvim_create_user_command("Press", function(o)
  local lhs = o.args
  vim.schedule(function()
    api.nvim_echo({ { "" } }, false, {})
    push(mac(lhs), "key")
    api.nvim_feedkeys(api.nvim_replace_termcodes(lhs, true, false, true), "m", false)
  end)
end, { nargs = 1 })

-- ⌃G = "press ⌥I" (the recorder can't send Alt reliably); works in every mode
vim.keymap.set({ "n", "i", "t" }, "<C-g>", function()
  push("⌥I", "key")
  api.nvim_feedkeys(api.nvim_replace_termcodes("<A-i>", true, false, true), "m", false)
end)

-- recording only: group Trouble by file name instead of long absolute dirs
vim.schedule(function()
  pcall(function()
    require("trouble").setup {
      modes = { diagnostics = { groups = { { "filename", format = "{file_icon} {basename:Title} {count}" } } } },
    }
  end)
end)

_G.Sensei = { caption = caption }
