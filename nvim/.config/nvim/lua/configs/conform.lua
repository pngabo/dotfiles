-- Formatting is triggered by the ordered save pipeline in options.lua
-- (organize imports -> eslint fix -> conform), so conform's own
-- format_on_save is intentionally NOT set here.
-- Manual format: <leader>fm (NvChad default)

-- prettierd (daemon, fast) first, prettier as fallback
local prettier = { "prettierd", "prettier", stop_after_first = true }

local options = {
  formatters_by_ft = {
    lua = { "stylua" },
    go = { "goimports", "gofumpt" },

    javascript = prettier,
    javascriptreact = prettier,
    typescript = prettier,
    typescriptreact = prettier,
    json = prettier,
    jsonc = prettier,
    css = prettier,
    scss = prettier,
    html = prettier,
    yaml = prettier,
    graphql = prettier,
    markdown = prettier,

    sql = { "sql_formatter" },
  },

  formatters = {
    sql_formatter = {
      prepend_args = { "--language", "postgresql" },
    },
  },
}

return options
