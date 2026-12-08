require "nvchad.options"

-- add yours here!

-- local o = vim.o
-- o.cursorlineopt ='both' -- to enable cursorline!

-- Relative line numbers (current line shows its absolute number) → 5j, 12k, d3j
vim.o.number = true
vim.o.relativenumber = true

-- ============================================================
-- Save pipeline (single, ordered, synchronous)
--   1. organize imports  (ts_ls, TS/TSX only)
--   2. eslint --fix      (only if the eslint LSP is attached)
--   3. format            (conform: prettierd / stylua / sql-formatter ...)
-- Each step finishes before the next starts, and all finish before the
-- file is written, so the buffer is never left "modified" after :w.
-- ============================================================

local ts_fts = { typescript = true, typescriptreact = true, javascript = true, javascriptreact = true }

--- Organize imports (sort + remove unused) synchronously.
--- Works with ts_ls (TS <= 6) and tsc (native TS 7 server).
---@param bufnr integer
---@return boolean ok
local function organize_imports(bufnr)
  bufnr = bufnr == 0 and vim.api.nvim_get_current_buf() or bufnr

  -- ts_ls: dedicated command. request_sync pumps the event loop while
  -- waiting, so the workspace/applyEdit the server sends back is applied
  -- before we return.
  local ts_ls = vim.lsp.get_clients({ bufnr = bufnr, name = "ts_ls" })[1]
  if ts_ls then
    ts_ls:request_sync("workspace/executeCommand", {
      command = "_typescript.organizeImports",
      arguments = { vim.api.nvim_buf_get_name(bufnr) },
    }, 1500, bufnr)
    return true
  end

  -- tsc (TS 7): standard "source.organizeImports" code action
  local tsc = vim.lsp.get_clients({ bufnr = bufnr, name = "tsc" })[1]
  if tsc then
    local params = vim.lsp.util.make_range_params(0, tsc.offset_encoding)
    params.range = { start = { line = 0, character = 0 }, ["end"] = { line = vim.api.nvim_buf_line_count(bufnr), character = 0 } }
    params.context = { only = { "source.organizeImports" }, diagnostics = {} }
    local res = tsc:request_sync("textDocument/codeAction", params, 1500, bufnr)
    for _, action in ipairs(res and res.result or {}) do
      if not action.edit and tsc:supports_method "codeAction/resolve" then
        local r = tsc:request_sync("codeAction/resolve", action, 1500, bufnr)
        action = r and r.result or action
      end
      if action.edit then
        vim.lsp.util.apply_workspace_edit(action.edit, tsc.offset_encoding)
      end
    end
    return true
  end

  return false
end
_G.OrganizeImports = organize_imports -- used by <leader>oi in mappings.lua

vim.api.nvim_create_autocmd("BufWritePre", {
  group = vim.api.nvim_create_augroup("SavePipeline", { clear = true }),
  callback = function(args)
    local bufnr = args.buf
    local ft = vim.bo[bufnr].filetype

    if ts_fts[ft] then
      organize_imports(bufnr)
      if #vim.lsp.get_clients { bufnr = bufnr, name = "eslint" } > 0 then
        pcall(vim.cmd, "LspEslintFixAll") -- synchronous in nvim-lspconfig
      end
    end

    require("conform").format { bufnr = bufnr, timeout_ms = 2000, lsp_format = "fallback" }
  end,
})

vim.filetype.add {
  filename = { [".env"] = "sh" },
  pattern = { ["%.env%.[%w_.-]+"] = "sh" },
}
