-- Debugger: nvim-dap
--   JS/TS: vscode-js-debug (the same engine VS Code uses) — Node,
--          TypeScript, Next.js (server + browser), Vitest/Jest
--   Go:    delve via nvim-dap-go
--
-- Picking a config: <leader>dc (or F5) shows every config below, plus
-- any from the project's .vscode/launch.json (loaded automatically).

local dap = require "dap"
local dapui = require "dapui"

pcall(dofile, vim.g.base46_cache .. "dap")

-- ------------------------------------------------------------
-- Adapter: js-debug-adapter (installed by Mason)
-- ------------------------------------------------------------
local js_debug = vim.fn.stdpath "data" .. "/mason/bin/js-debug-adapter"

for _, type in ipairs { "pwa-node", "pwa-chrome", "pwa-msedge" } do
  dap.adapters[type] = {
    type = "server",
    host = "localhost",
    port = "${port}",
    executable = { command = js_debug, args = { "${port}" } },
  }
end

-- .vscode/launch.json usually says "node" / "chrome"; route them to js-debug
for alias, target in pairs { node = "pwa-node", chrome = "pwa-chrome" } do
  dap.adapters[alias] = function(cb, config)
    config.type = target
    local adapter = dap.adapters[target]
    cb(type(adapter) == "function" and adapter(cb, config) or adapter)
  end
end

-- ------------------------------------------------------------
-- Configurations
-- ------------------------------------------------------------
local skip = { "<node_internals>/**", "${workspaceFolder}/node_modules/**" }

local configs = {
  -- ---- Next.js ----
  {
    name = "Next.js: debug server (runs `npm run dev`)",
    type = "pwa-node",
    request = "launch",
    runtimeExecutable = "npm",
    runtimeArgs = { "run", "dev" },
    cwd = "${workspaceFolder}",
    sourceMaps = true,
    autoAttachChildProcesses = true, -- Next spawns the real server as a child
    skipFiles = skip,
    console = "integratedTerminal",
  },
  {
    name = "Next.js: debug browser (Chrome → localhost:3000)",
    type = "pwa-chrome",
    request = "launch",
    url = function()
      local url = vim.fn.input("URL: ", "http://localhost:3000")
      return url ~= "" and url or "http://localhost:3000"
    end,
    webRoot = "${workspaceFolder}",
    sourceMaps = true,
  },
  {
    name = "Attach: running Node/Next (--inspect, port 9229)",
    type = "pwa-node",
    request = "attach",
    port = function()
      return tonumber(vim.fn.input("Inspector port: ", "9229")) or 9229
    end,
    cwd = "${workspaceFolder}",
    sourceMaps = true,
    skipFiles = skip,
  },
  {
    name = "Attach: pick a Node process",
    type = "pwa-node",
    request = "attach",
    processId = function()
      return require("dap.utils").pick_process { filter = "node" }
    end,
    cwd = "${workspaceFolder}",
    sourceMaps = true,
    skipFiles = skip,
  },

  -- ---- Single files ----
  {
    name = "Run current file (tsx — TS/JS)",
    type = "pwa-node",
    request = "launch",
    runtimeExecutable = "npx",
    runtimeArgs = { "--yes", "tsx" },
    program = "${file}",
    cwd = "${workspaceFolder}",
    sourceMaps = true,
    skipFiles = skip,
    console = "integratedTerminal",
  },
  {
    name = "Run current file (plain node — JS)",
    type = "pwa-node",
    request = "launch",
    program = "${file}",
    cwd = "${workspaceFolder}",
    skipFiles = skip,
  },

  -- ---- Tests ----
  {
    name = "Debug current test file (Vitest)",
    type = "pwa-node",
    request = "launch",
    program = "${workspaceFolder}/node_modules/vitest/vitest.mjs",
    args = { "run", "${file}", "--no-file-parallelism" },
    cwd = "${workspaceFolder}",
    autoAttachChildProcesses = true,
    smartStep = true,
    sourceMaps = true,
    skipFiles = skip,
    console = "integratedTerminal",
  },
  {
    name = "Debug current test file (Jest)",
    type = "pwa-node",
    request = "launch",
    program = "${workspaceFolder}/node_modules/jest/bin/jest.js",
    args = { "--runInBand", "--watchAll=false", "${file}" },
    cwd = "${workspaceFolder}",
    sourceMaps = true,
    skipFiles = skip,
    console = "integratedTerminal",
  },
}

for _, ft in ipairs { "typescript", "typescriptreact", "javascript", "javascriptreact" } do
  dap.configurations[ft] = configs
end

-- ------------------------------------------------------------
-- Go: delve (installed by Mason). Adds configs for: debug current
-- file/package, debug test (nearest / file), attach to process,
-- and prompts for args. Also reads .vscode/launch.json "go" configs.
-- ------------------------------------------------------------
require("dap-go").setup {
  delve = {
    path = vim.fn.stdpath "data" .. "/mason/bin/dlv",
    detached = vim.fn.has "win32" == 0,
  },
}

-- ------------------------------------------------------------
-- UI: open dap-ui when a session starts, close it when it ends
-- ------------------------------------------------------------
dapui.setup()
require("nvim-dap-virtual-text").setup { virt_text_pos = "eol" } -- inline variable values

dap.listeners.after.event_initialized.dapui = function()
  dapui.open()
end
dap.listeners.before.event_terminated.dapui = function()
  dapui.close()
end
dap.listeners.before.event_exited.dapui = function()
  dapui.close()
end

-- gutter signs
local sign = vim.fn.sign_define
sign("DapBreakpoint", { text = "●", texthl = "DapBreakpoint" })
sign("DapBreakpointCondition", { text = "◆", texthl = "DapBreakpointCondition" })
sign("DapLogPoint", { text = "◉", texthl = "DapLogPoint" })
sign("DapBreakpointRejected", { text = "○", texthl = "DapBreakpointRejected" })
sign("DapStopped", { text = "→", texthl = "DapStopped", linehl = "Visual" })
