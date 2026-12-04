return {
  -- ============================================================
  -- Formatting / LSP / completion
  -- ============================================================
  {
    "stevearc/conform.nvim",
    -- loaded on demand by the save pipeline in options.lua (require "conform")
    cmd = "ConformInfo",
    opts = require "configs.conform",
  },

  {
    "neovim/nvim-lspconfig",
    dependencies = { "b0o/SchemaStore.nvim" }, -- JSON/YAML schemas (package.json, tsconfig, GH workflows...)
    config = function()
      require "configs.lspconfig"
    end,
  },

  -- blink.cmp (NvChad beta spec)
  { import = "nvchad.blink.lazyspec" },

  -- add the dadbod completion source to blink for SQL buffers
  {
    "saghen/blink.cmp",
    opts = function(_, opts)
      opts.sources = opts.sources or {}
      opts.sources.per_filetype = {
        sql = { "dadbod", "snippets", "buffer" },
        mysql = { "dadbod", "snippets", "buffer" },
        plsql = { "dadbod", "snippets", "buffer" },
      }
      opts.sources.providers = vim.tbl_extend("force", opts.sources.providers or {}, {
        dadbod = { name = "Dadbod", module = "vim_dadbod_completion.blink" },
      })
      return opts
    end,
  },

  -- Installs every LSP / formatter / linter below via Mason, so a fresh
  -- machine gets the full toolchain automatically (:MasonToolsInstall)
  {
    "WhoIsSethDaniel/mason-tool-installer.nvim",
    dependencies = { "mason-org/mason.nvim" },
    event = "VeryLazy",
    opts = {
      ensure_installed = {
        -- LSP
        "lua-language-server",
        "typescript-language-server",
        "eslint-lsp",
        "tailwindcss-language-server",
        "json-lsp",
        "yaml-language-server",
        "html-lsp",
        "css-lsp",
        "marksman",
        "bash-language-server",
        "gopls",
        -- formatters
        "stylua",
        "prettierd",
        "prettier",
        "sql-formatter",
        "goimports",
        "gofumpt",
        -- debuggers
        "js-debug-adapter",
        "delve", -- Go
      },
    },
  },

  -- ============================================================
  -- Treesitter
  -- ============================================================
  -- NOTE: nvim-treesitter is on the `main` branch, which ignores
  -- `ensure_installed`; parsers are installed via .install() instead.
  -- Highlighting is started by NvChad's FileType autocmd.
  {
    "nvim-treesitter/nvim-treesitter",
    build = ":TSUpdate",
    config = function()
      require("nvim-treesitter").install {
        -- core
        "vim", "lua", "luadoc", "vimdoc", "printf", "query", "regex", "bash",
        -- web / TS / React / Next
        "html", "css", "javascript", "typescript", "tsx", "jsdoc",
        "json", "yaml", "toml", "graphql",
        -- databases
        "sql",
        -- markdown
        "markdown", "markdown_inline",
        -- git
        "gitcommit", "git_rebase", "git_config", "gitattributes", "gitignore", "diff",
        -- misc
        "dockerfile", "go",
      }
    end,
  },

  -- auto-close + auto-rename JSX/HTML tags
  {
    "windwp/nvim-ts-autotag",
    ft = { "html", "javascriptreact", "typescriptreact", "markdown" },
    opts = {},
  },

  -- ============================================================
  -- Git
  -- ============================================================
  {
    "lewis6991/gitsigns.nvim",
    opts = function(_, opts)
      opts.on_attach = function(bufnr)
        local gs = require "gitsigns"
        local function map(mode, lhs, rhs, desc)
          vim.keymap.set(mode, lhs, rhs, { buffer = bufnr, desc = "Git " .. desc })
        end

        -- navigate hunks (falls back to native ]c/[c inside diff mode)
        map("n", "]h", function()
          if vim.wo.diff then return vim.cmd.normal { "]c", bang = true } end
          gs.nav_hunk "next"
        end, "next hunk")
        map("n", "[h", function()
          if vim.wo.diff then return vim.cmd.normal { "[c", bang = true } end
          gs.nav_hunk "prev"
        end, "prev hunk")

        map("n", "<leader>gs", gs.stage_hunk, "stage/unstage hunk")
        map("n", "<leader>gr", gs.reset_hunk, "reset hunk")
        map("v", "<leader>gs", function()
          gs.stage_hunk { vim.fn.line ".", vim.fn.line "v" }
        end, "stage selected lines")
        map("v", "<leader>gr", function()
          gs.reset_hunk { vim.fn.line ".", vim.fn.line "v" }
        end, "reset selected lines")
        map("n", "<leader>gS", gs.stage_buffer, "stage buffer")
        map("n", "<leader>gR", gs.reset_buffer, "reset buffer")
        map("n", "<leader>gp", gs.preview_hunk, "preview hunk")
        map("n", "<leader>gb", function() gs.blame_line { full = true } end, "blame line")
        map("n", "<leader>gB", gs.toggle_current_line_blame, "toggle inline blame")
        map("n", "<leader>gD", gs.diffthis, "diff file vs index")

        -- `ih` text object: dih / vih / yih operate on the hunk
        map({ "o", "x" }, "ih", gs.select_hunk, "select hunk")
      end
      return opts
    end,
  },

  -- :Git (status/commit/rebase/blame/log) — the classic git porcelain
  {
    "tpope/vim-fugitive",
    cmd = { "Git", "G", "Gdiffsplit", "Gvdiffsplit", "Gread", "Gwrite", "Ggrep", "GMove", "GDelete", "GBrowse" },
    keys = {
      { "<leader>gg", "<cmd>Git<cr>", desc = "Git status (fugitive)" },
      { "<leader>gc", "<cmd>Git commit<cr>", desc = "Git commit" },
      { "<leader>gl", "<cmd>Git log --oneline --graph --decorate<cr>", desc = "Git log graph" },
      { "<leader>gA", "<cmd>Git blame<cr>", desc = "Git blame (whole file)" },
    },
  },

  -- review branch / PR diffs and file history
  {
    "sindrets/diffview.nvim",
    cmd = { "DiffviewOpen", "DiffviewClose", "DiffviewFileHistory", "DiffviewToggleFiles" },
    keys = {
      { "<leader>gv", "<cmd>DiffviewOpen<cr>", desc = "Diffview: working tree changes" },
      { "<leader>gm", "<cmd>DiffviewOpen origin/HEAD...HEAD<cr>", desc = "Diffview: branch vs main (PR view)" },
      { "<leader>gh", "<cmd>DiffviewFileHistory %<cr>", desc = "Diffview: current file history" },
      { "<leader>gH", "<cmd>DiffviewFileHistory<cr>", desc = "Diffview: repo history" },
      { "<leader>gq", "<cmd>DiffviewClose<cr>", desc = "Diffview: close" },
    },
    opts = {},
  },

  -- lazygit in a floating window (needs `brew install lazygit`)
  {
    "kdheepak/lazygit.nvim",
    cmd = { "LazyGit", "LazyGitCurrentFile", "LazyGitFilter" },
    dependencies = { "nvim-lua/plenary.nvim" },
    keys = { { "<leader>lg", "<cmd>LazyGit<cr>", desc = "LazyGit" } },
  },

  {
    "akinsho/git-conflict.nvim",
    version = "*",
    event = "BufReadPre", -- load when opening files so conflicts are detected
    opts = {},
  },

  -- ============================================================
  -- Database (Postgres)
  -- ============================================================
  -- :DBUI to open. Add connections from the UI, or via env var, e.g.
  --   export DATABASE_URL=postgres://user:pass@localhost:5432/mydb
  -- (dadbod-ui is pointed at $DATABASE_URL below — the Next.js/Prisma/
  --  Drizzle convention. DB_UI_<NAME>=... lines in a project .env also work)
  {
    "kristijanhusak/vim-dadbod-ui",
    dependencies = {
      { "tpope/vim-dadbod", lazy = true },
      { "kristijanhusak/vim-dadbod-completion", ft = { "sql", "mysql", "plsql" }, lazy = true },
    },
    cmd = { "DBUI", "DBUIToggle", "DBUIAddConnection", "DBUIFindBuffer" },
    keys = { { "<leader>db", "<cmd>DBUIToggle<cr>", desc = "Toggle database UI" } },
    init = function()
      vim.g.db_ui_use_nerd_fonts = 1
      vim.g.db_ui_show_database_icon = 1
      vim.g.db_ui_save_location = vim.fn.stdpath "data" .. "/db_ui"
      vim.g.db_ui_env_variable_url = "DATABASE_URL"
    end,
  },

  -- ============================================================
  -- Markdown
  -- ============================================================
  {
    "MeanderingProgrammer/render-markdown.nvim",
    ft = { "markdown" },
    dependencies = { "nvim-treesitter/nvim-treesitter", "nvim-tree/nvim-web-devicons" },
    keys = { { "<leader>mr", "<cmd>RenderMarkdown toggle<cr>", desc = "Toggle markdown render" } },
    opts = {},
  },

  -- ============================================================
  -- Editing / UI
  -- ============================================================
  {
    "nvim-tree/nvim-tree.lua",
    lazy = false,
    opts = {
      disable_netrw = true,
      hijack_netrw = true,
      hijack_directories = { enable = true, auto_open = true },
    },
  },

  { "christoomey/vim-tmux-navigator", lazy = false },
  { "szw/vim-maximizer", cmd = "MaximizerToggle" },
  { "kylechui/nvim-surround", event = "VeryLazy", opts = {} },

  {
    "folke/trouble.nvim",
    cmd = "Trouble",
    opts = {},
    keys = {
      { "<leader>dt", "<cmd>Trouble diagnostics toggle<cr>", desc = "Trouble: workspace diagnostics" },
      { "<leader>dT", "<cmd>Trouble diagnostics toggle filter.buf=0<cr>", desc = "Trouble: buffer diagnostics" },
      { "<leader>dq", "<cmd>Trouble qflist toggle<cr>", desc = "Trouble: quickfix list" },
    },
  },

  {
    "folke/todo-comments.nvim",
    event = { "BufReadPost", "BufNewFile" },
    dependencies = { "nvim-lua/plenary.nvim" },
    opts = {},
    keys = {
      { "<leader>ft", "<cmd>TodoTelescope<cr>", desc = "Find TODO/FIXME comments" },
    },
  },

  -- ============================================================
  -- Debugger (Node / TypeScript / Next.js / Vitest / Jest)
  -- ============================================================
  -- Config: lua/configs/dap.lua. Adapter: js-debug-adapter (Mason).
  -- F-keys for stepping, <leader>d… for everything else.
  {
    "mfussenegger/nvim-dap",
    dependencies = {
      { "rcarriga/nvim-dap-ui", dependencies = { "nvim-neotest/nvim-nio" } },
      "theHamsta/nvim-dap-virtual-text",
      "leoluz/nvim-dap-go", -- Go via delve (setup in configs/dap.lua)
    },
    config = function()
      require "configs.dap"
    end,
    keys = {
      { "<F5>", function() require("dap").continue() end, desc = "Debug: start / continue" },
      { "<F10>", function() require("dap").step_over() end, desc = "Debug: step over" },
      { "<F11>", function() require("dap").step_into() end, desc = "Debug: step into" },
      { "<F12>", function() require("dap").step_out() end, desc = "Debug: step out" },

      { "<leader>dc", function() require("dap").continue() end, desc = "Debug: start / continue" },
      { "<leader>dp", function() require("dap").toggle_breakpoint() end, desc = "Debug: toggle breakpoint" },
      {
        "<leader>dP",
        function() require("dap").set_breakpoint(vim.fn.input "Condition: ") end,
        desc = "Debug: conditional breakpoint",
      },
      {
        "<leader>dl",
        function() require("dap").set_breakpoint(nil, nil, vim.fn.input "Log message ({expr} ok): ") end,
        desc = "Debug: log point",
      },
      { "<leader>dC", function() require("dap").clear_breakpoints() end, desc = "Debug: clear all breakpoints" },
      { "<leader>do", function() require("dap").step_over() end, desc = "Debug: step over" },
      { "<leader>di", function() require("dap").step_into() end, desc = "Debug: step into" },
      { "<leader>dO", function() require("dap").step_out() end, desc = "Debug: step out" },
      { "<leader>dg", function() require("dap").run_to_cursor() end, desc = "Debug: run to cursor" },
      { "<leader>dr", function() require("dap").run_last() end, desc = "Debug: re-run last config" },
      { "<leader>dx", function() require("dap").terminate() end, desc = "Debug: stop" },
      { "<leader>du", function() require("dapui").toggle() end, desc = "Debug: toggle UI" },
      { "<leader>de", function() require("dapui").eval() end, mode = { "n", "v" }, desc = "Debug: eval expression" },
      { "<leader>dR", function() require("dap").repl.toggle() end, desc = "Debug: toggle REPL" },
      -- Go tests (put the cursor inside a TestXxx func)
      { "<leader>dn", function() require("dap-go").debug_test() end, ft = "go", desc = "Debug: nearest Go test" },
      { "<leader>dN", function() require("dap-go").debug_last_test() end, ft = "go", desc = "Debug: last Go test" },
    },
  },
}
