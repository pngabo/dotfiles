require("nvchad.configs.lspconfig").defaults()

-- JSON: validate package.json, tsconfig.json, .eslintrc, etc. via SchemaStore
vim.lsp.config("jsonls", {
  settings = {
    json = {
      schemas = require("schemastore").json.schemas(),
      validate = { enable = true },
    },
  },
})

-- YAML: GitHub workflows, docker-compose, etc. via SchemaStore
vim.lsp.config("yamlls", {
  settings = {
    yaml = {
      schemaStore = { enable = false, url = "" }, -- use SchemaStore.nvim instead
      schemas = require("schemastore").yaml.schemas(),
    },
  },
})

-- TypeScript: pick the server by the project's TypeScript version.
--   TS <= 6 -> ts_ls (typescript-language-server, wraps tsserver)
--   TS >= 7 -> tsc   (native Go compiler's built-in `tsc --lsp`; TS 7 no
--                     longer ships tsserver, so ts_ls cannot start there)
-- lspconfig's `tsc` config already refuses to attach below TS 7; here we
-- make ts_ls step aside for TS 7 projects so the two never double up.
---@return integer|nil major, string|nil node_modules_dir
local function project_ts(bufnr)
  local dir = vim.fs.dirname(vim.api.nvim_buf_get_name(bufnr))
  for parent in vim.fs.parents(dir .. "/x") do
    local pkg = parent .. "/node_modules/typescript/package.json"
    if vim.uv.fs_stat(pkg) then
      local ok, data = pcall(vim.json.decode, table.concat(vim.fn.readfile(pkg), "\n"))
      return ok and tonumber((data.version or ""):match "^(%d+)") or nil, parent .. "/node_modules"
    end
  end
end

local ts_ls_root_dir = vim.lsp.config.ts_ls.root_dir
vim.lsp.config("ts_ls", {
  root_dir = function(bufnr, on_dir)
    local major = project_ts(bufnr)
    if major and major >= 7 then
      return -- handled by `tsc`
    end
    ts_ls_root_dir(bufnr, on_dir)
  end,
})

-- TS 7 projects: run the project's own `tsc --lsp`.
-- (cmd is set here because lspconfig's tsc binary lookup cache doesn't
-- survive overriding root_dir)
local tsc_bin = {} ---@type table<string, string>
local tsc_root_dir = vim.lsp.config.tsc.root_dir
vim.lsp.config("tsc", {
  root_dir = function(bufnr, on_dir)
    local major, node_modules = project_ts(bufnr)
    if not major or major < 7 then
      return -- handled by ts_ls (avoids a "no --lsp binary" warning per file)
    end
    tsc_root_dir(bufnr, function(root)
      tsc_bin[root] = node_modules .. "/.bin/tsc"
      on_dir(root)
    end)
  end,
  cmd = function(dispatchers, config)
    local bin = tsc_bin[(config or {}).root_dir] or "tsc"
    return vim.lsp.rpc.start({ bin, "--lsp", "--stdio" }, dispatchers)
  end,
})

local servers = {
  "html",
  "cssls",
  "ts_ls",
  "tsc",
  "eslint",
  "tailwindcss", -- only attaches in projects with a tailwind config / dependency
  "jsonls",
  "yamlls",
  "marksman", -- markdown: links, headings, references
  "bashls",
  "gopls",
}
vim.lsp.enable(servers)

-- read :h vim.lsp.config for changing options of lsp servers
