#!/usr/bin/env python3
"""Generate one VHS tape per lesson.

Each lesson is a list of steps. Step helpers:
  C(text)      caption banner (typed while recording is hidden)
  K(keys)      type keys literally (leader = a leading space)
  E/X/T        Enter / Escape / Tab
  CT(k)        Ctrl+k        AL(k) Alt+k
  S(ms)        sleep
  SHOT         screenshot used as the PDF still for this lesson
  SH(cmd)      hidden shell command run inside nvim via :silent !
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "rec")
WORK = os.path.join(ROOT, "work")
OUT = os.path.join(ROOT, "out")


def q(s):
    if "`" not in s:
        return f"`{s}`"
    if '"' not in s:
        return f'"{s}"'
    raise ValueError(s)


def C(t): return [("hide",), ("type", f":Cap {t}"), ("key", "Enter"), ("show",), ("sleep", 700)]
def K(s, ms=450): return [("type", s), ("sleep", ms)]
def E(ms=450): return [("key", "Enter"), ("sleep", ms)]
def X(ms=350): return [("key", "Escape"), ("sleep", ms)]
def T(ms=350): return [("key", "Tab"), ("sleep", ms)]
def CT(k, ms=500): return [("key", f"Ctrl+{k.upper()}"), ("sleep", ms)]
def AL(k, ms=500): return [("key", f"Alt+{k}"), ("sleep", ms)]
def S(ms): return [("sleep", ms)]
def UNCAP(): return [("hide",), ("type", ":Cap"), ("key", "Enter"), ("show",)]
SHOT = [("shot",)]
def CMD(s): return [("hide",), ("type", s), ("key", "Enter"), ("show",), ("sleep", 300)]


GIT = "git -c user.name=Sensei -c user.email=sensei@example.com"


# --- tmux helpers: captions/keys live in the tmux status bar, set off-camera via the command prompt
def TC(cap, keys=""):
    return [("hide",), ("key", "Ctrl+A"), ("type", f":set -g @cap '{cap}'"), ("key", "Enter"),
            ("key", "Ctrl+A"), ("type", f":set -g @keys '{keys}'"), ("key", "Enter"), ("show",), ("sleep", 700)]
def TK(k, ms=900):  # prefix (⌃A) + key
    return [("key", "Ctrl+A"), ("sleep", 150), ("key", "Space") if k == "space" else ("type", k), ("sleep", ms)]

LESSONS = {}

# ---------------------------------------------------------------------------
LESSONS["01-survival"] = dict(file="app/page.tsx", steps=[
    *C("Space is your LEADER key — pause, and which-key shows what comes next"),
    *K(" ", 2200), *K("f", 2400), *SHOT, *X(600),
    *C("Move: j/k lines · w/b words · } next block · G bottom · gg top"),
    *K("4j", 600), *K("w", 400), *K("w", 400), *K("w", 600), *K("}", 700), *K("G", 700), *K("gg", 900),
    *C("o opens a new line in INSERT mode · type · jk returns to NORMAL"),
    *K("4G", 400), *K("o", 500), *K('const title = "Pro members";', 400), *K("jk", 900),
    *C("⌃S saves from any mode"),
    *CT("s", 1500),
    *C("u undoes · ⌃R redoes"),
    *K("u", 1000), *CT("r", 1000), *K("u", 900),
    *C("; opens the command line (no ⇧ needed)"),
    *K(";", 300), *K("echo 'hello, sensei'", 300), *E(1600),
    *C("SPC c h opens NvChad's searchable cheatsheet of every mapping"),
    *K(" ch", 3200), *K(" ch", 600),
    *UNCAP(), *S(600),
])

# ---------------------------------------------------------------------------
LESSONS["02-find"] = dict(file="app/page.tsx", steps=[
    *C("⌃N toggles the file tree · return opens · a add · r rename · d delete"),
    *CT("n", 1500), *K("j", 300), *K("j", 300), *K("j", 900), *CT("n", 700),
    *C("SPC f f — fuzzy-find any file by name"),
    *K(" ff", 900), *K("frmt", 1300), *E(1100),
    *C("SPC f g — live grep the whole project"),
    *K(" fg", 800), *K("proUsers", 1400), *SHOT, *E(1100),
    *C("SPC f b — pick an open buffer · tab / ⇧tab cycle through them"),
    *K(" fb", 1500), *X(600), *T(800), *T(800),
    *C("SPC s v splits vertically · ⌃H / ⌃L hop between splits (and tmux panes)"),
    *K(" sv", 900), *CT("h", 700), *CT("l", 700), *CT("h", 700),
    *C("SPC s m maximises a split — press again to restore · SPC s x closes it"),
    *K(" sm", 1300), *K(" sm", 1100), *K(" sx", 900),
    *C("SPC f o — recently opened files"),
    *K(" fo", 1600), *X(500),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["03-editing"] = dict(file="lib/users.ts", steps=[
    *C("ciw — change the inner word under the cursor"),
    *K("/Ada", 300), *E(600), *K("ciw", 600), *K("Augusta", 300), *X(900),
    *C('ci" — change everything inside the quotes'),
    *K('ci"', 600), *K("Ada Lovelace", 300), *X(900),
    *C("cs\"' changes the surrounding quotes · ds' deletes them · ysiw\" adds them back"),
    *K('/"pro', 300), *E(600), *K("cs\"'", 1100), *K("ds'", 1100), *K('ysiw"', 1200),
    *C("V selects lines · J / K move the selection down / up"),
    *K("18G", 400), *K("V", 300), *K("2j", 600), *K("K", 500), *K("K", 500), *K("K", 500), *K("K", 900), *SHOT, *X(400),
    *C("SPC / toggles comments (works on a selection too)"),
    *K(" /", 900), *K(" /", 900),
    *C("SPC r w — replace the word under the cursor everywhere in the file"),
    *K("/users", 300), *E(600), *K(" rw", 900), *CT("w", 400), *K("accounts", 600), *E(1800),
    *C(". repeats your last change · u undoes"),
    *K("u", 800),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["04-lsp"] = dict(file="app/page.tsx", steps=[
    *C("K — hover docs & types for the symbol under the cursor"),
    *K("/proUsers(", 300), *E(700), *K("K", 2600), *K("l", 300), *K("h", 400),
    *C("gd jumps to the definition (even across files) · ⌃O jumps back"),
    *K("gd", 2000), *CT("o", 1400),
    *C("SPC r a — rename a symbol across the whole project"),
    *K("/members =", 300), *E(600), *K(" ra", 1100), *CT("w", 400), *K("proMembers", 500), *E(1800),
    *C("Completion appears as you type · tab / ⇧tab to move · return to accept"),
    *K("5G", 300), *K("o", 300), *K("const first = proMembers[0].", 1600), *T(600), *T(700), *E(500), *K(";", 300), *X(800),
    *C("Missing import? SPC c o shows code actions — pick 'Add import'"),
    *K("/displayName(user", 300), *E(500), *K("ciw", 300), *K("initials", 300), *X(1400), *K(" co", 1800), *SHOT,
    *K("1", 300), *E(1600),
    *C("Just save: imports organised, ESLint fixed, Prettier formatted — in that order"),
    *K("gg", 300), *K("O", 300), *K('import {getUser} from "../lib/users"', 300), *X(1200),
    *CT("s", 2600),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["05-diagnostics"] = dict(
    file="lib/format.ts",
    setup=["sed -i '' 's/user.name}/user.nmae}/; s/.join(\"\");/.join(\"\").length;/' lib/format.ts"],
    steps=[
        *C("Errors show inline. ]d / [d jump between diagnostics"),
        *S(1800), *K("gg", 400), *K("]d", 1300), *K("]d", 1300), *K("[d", 1100),
        *C("SPC d t — every problem in the project, in Trouble"),
        *K(" dt", 1800), *SHOT, *K("j", 500), *E(1100),
        *C("SPC c o on an error offers quick fixes"),
        *K("[d", 700), *K(" co", 1800), *X(500),
        *C("SPC d t again closes the list"),
        *K(" dt", 900),
        *UNCAP(), *S(500),
    ])

# ---------------------------------------------------------------------------
LESSONS["06-hunks"] = dict(
    file="lib/users.ts",
    setup=[
        "sed -i '' 's/plan: \"free\" | \"pro\";/plan: \"free\" | \"pro\" | \"team\";/' lib/users.ts",
        "perl -pi -e 'print \"  { id: 4, name: \\\"Linus Torvalds\\\", email: \\\"linus\\@acme.dev\\\", plan: \\\"team\\\" },\\n\" if /^\\];/' lib/users.ts",
        "sed -i '' 's/return users.filter((u) => u.plan === \"pro\");/return users.filter((u) => u.plan !== \"free\");/' lib/users.ts",
    ],
    steps=[
        *C("The gutter shows changes: ┃ added / changed lines, ▁ deletions"),
        *S(2000),
        *C("]h / [h jump between changed hunks"),
        *K("gg", 300), *K("]h", 900), *K("]h", 900), *K("]h", 900), *K("[h", 900),
        *C("SPC g p previews the hunk — what did I change here?"),
        *K(" gp", 1200), *SHOT, *S(1400), *K("j", 300), *K("k", 400),
        *C("SPC g s stages just this hunk · SPC g r throws it away"),
        *K(" gs", 1500),
        *C("SPC g b — who wrote this line, and in which commit?"),
        *K("gg", 300), *K(" gb", 2400), *K("j", 600),
        *C("SPC g B toggles inline blame on every line you visit"),
        *K(" gB", 900), *K("8j", 900), *K("j", 900), *K(" gB", 600),
        *UNCAP(), *S(500),
    ])

# ---------------------------------------------------------------------------
LESSONS["07-commit"] = dict(
    file="lib/format.ts",
    setup=[
        "printf '\\nexport function shout(text: string): string {\\n  return text.toUpperCase();\\n}\\n' >> lib/format.ts",
        "sed -i '' 's/Pro members/Our pro members/' app/page.tsx",
    ],
    steps=[
        *C("SPC g g — git status (fugitive). Everything happens from this window"),
        *K(" gg", 1800),
        *C("Move to a file · = shows its diff inline · s stages it · u unstages"),
        *K("/format", 300), *E(500), *K("=", 1500), *SHOT, *K("=", 500), *K("s", 1000), *K("/page", 300), *E(500), *K("s", 1100),
        *C("cc writes the commit message · :wq commits it"),
        *K("cc", 1300), *X(200), *K("i", 300), *K("feat: add shout helper and new heading", 500), *X(400), *K(";wq", 300), *E(1500),
        *C("SPC g l — the commit graph"),
        *K(" gl", 2200), *K(";q", 300), *E(500), *K(";q", 300), *E(500),
        *UNCAP(), *S(500),
    ])

# ---------------------------------------------------------------------------
LESSONS["08-review"] = dict(
    file="lib/format.ts",
    setup=[
        "sed -i '' 's/(part) => part\\[0\\]/(part) => part[0].toUpperCase()/' lib/format.ts",
        "sed -i '' 's/p-8/p-10/' app/page.tsx",
    ],
    steps=[
        *C("SPC g h — the full history of the current file"),
        *K(" gh", 2600), *K("j", 900), *K("j", 1100), *K(" gq", 900),
        *C("SPC g v — review every change side by side · tab = next file"),
        *K(" gv", 2400), *SHOT, *T(1600), *K(" gq", 900),
        *C("SPC l g — lazygit in a floating window · q quits"),
        *K(" lg", 2600), *K("j", 600), *K("k", 900), *K("q", 1200),
        *UNCAP(), *S(500),
    ])

# ---------------------------------------------------------------------------
LESSONS["09-conflicts"] = dict(
    file="lib/format.ts",
    setup=[
        "git checkout -q -b feature",
        "sed -i '' 's/(${user.email})/- ${user.email}/; s/.join(\"\");/.join(\".\");/' lib/format.ts",
        f"{GIT} commit -qam 'feat: dash style'",
        "git checkout -q main",
        "sed -i '' 's/(${user.email})/[${user.email}]/; s/.join(\"\");/.join(\"\").toUpperCase();/' lib/format.ts",
        f"{GIT} commit -qam 'feat: bracket style'",
        "git merge feature >/dev/null 2>&1; true",
    ],
    steps=[
        *C("A merge conflict: current (ours) vs incoming (theirs), colour-coded"),
        *S(2200), *SHOT,
        *C("]x / [x jump between conflicts"),
        *K("gg", 300), *K("]x", 1000), *K("]x", 1000), *K("[x", 1000),
        *C("ct takes theirs · co ours · cb both · c0 none"),
        *K("ct", 1600), *K("]x", 900), *K("co", 1600),
        *C("Save, then stage & commit as usual (SPC g g, then s, then cc)"),
        *CT("s", 1400),
        *UNCAP(), *S(500),
    ])

# ---------------------------------------------------------------------------
LESSONS["10-debug"] = dict(file="scripts/seed.ts", steps=[
    *C("SPC d p sets a breakpoint (the ● in the gutter)"),
    *K("/total +=", 300), *E(500), *K(" dp", 1100),
    *C("SPC d c (or fn F5) starts — choose 'Run current file (tsx)'"),
    *K(" dc", 1600), *K("5", 300), *E(6500), *SHOT,
    *C("Paused! Variables, watches, call stack & console open automatically"),
    *S(2500),
    *C("SPC d o steps over a line · SPC d i steps into · SPC d O steps out"),
    *K(" do", 1300), *K(" do", 1300),
    *C("SPC d c continues to the next hit — watch the values change"),
    *K(" dc", 1800), *K(" dc", 1800),
    *C("SPC d x stops the session"),
    *K(" dx", 1600),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["11-database"] = dict(file="app/page.tsx", steps=[
    *C("SPC d b opens the database UI — it connects via $DATABASE_URL"),
    *K(" db", 1400), *K("/acme", 300), *E(500), *E(1000),
    *C("return expands: Schemas › public › customers › List"),
    *K("/Schemas", 300), *E(400), *E(900), *K("/public", 300), *E(400), *E(900),
    *K("/customers", 300), *E(400), *E(900), *K("j", 400), *E(2800), *SHOT,
    *C("Write any SQL — tables & columns autocomplete · SPC S runs it"),
    *K("ggdG", 400), *K("i", 300),
    *K("select c.name, sum(o.total) as spend from customers c join orders o on o.customer_id = c.id group by 1 order by 2 desc;", 400),
    *X(500), *K(" S", 3000),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["12-markdown"] = dict(file="README.md", steps=[
    *C("Markdown renders right in the editor — headings, tables, checkboxes, code"),
    *S(2600), *SHOT,
    *C("The cursor line shows raw markdown so you can edit it"),
    *K("/Install", 300), *E(900), *K("j", 700), *K("j", 900),
    *C("SPC m r toggles rendering on and off"),
    *K(" mr", 1700), *K(" mr", 1300),
    *UNCAP(), *S(500),
])

# ---------------------------------------------------------------------------
LESSONS["13-terminal"] = dict(file="app/page.tsx", steps=[
    *C("⌥I — a floating terminal (press again to hide, it keeps running)"),
    *CT("g", 1300), *K("npm run seed", 300), *E(4200), *SHOT,
    *CT("g", 1000),
    *C("SPC h / SPC v — terminals in a split · ⌃X leaves terminal mode"),
    *K(" h", 1300), *K("git log --oneline", 300), *E(1500), *CT("x", 600), *K(";q", 300), *E(800),
    *C("⌃F — tmux-sessionizer: jump to any project (inside tmux)"),
    *S(2200),
    *UNCAP(), *S(500),
])


# ===========================================================================
# PART II — mouse-free mastery (several short clips per lesson)
# ===========================================================================

# ---- 14 Motion -------------------------------------------------------------
LESSONS["14a-counts"] = dict(file="lib/catalog.ts", steps=[
    *C("SPC r n — relative numbers: every line shows how far away it is"),
    *K(" rn", 1600),
    *C("A count repeats a motion: 5j = down 5 · 3k = up 3"),
    *K("5j", 900), *K("5j", 900), *K("3k", 1000), *SHOT,
    *C("42G line 42 · gg top · G bottom · 50% half way down"),
    *K("42G", 1000), *K("gg", 900), *K("G", 900), *K("50%", 1100),
    *C("⌃D / ⌃U — half a page down / up, cursor stays centred"),
    *K("gg", 400), *CT("d", 1000), *CT("d", 1000), *CT("u", 1000),
    *C("H / M / L — top, middle, bottom of the screen"),
    *K("H", 900), *K("M", 900), *K("L", 1000),
    *C("zt / zz / zb — scroll so this line sits at the top / centre / bottom"),
    *K("zt", 1100), *K("zz", 1100), *K("zb", 1100),
    *UNCAP(), *S(400),
])

LESSONS["14b-words"] = dict(file="lib/users.ts", steps=[
    *C("w / b / e — next word · back a word · end of word"),
    *K("9G", 400), *K("0", 300), *K("w", 500), *K("w", 500), *K("w", 500), *K("e", 600), *K("b", 600), *K("b", 700),
    *C("W / B — whole WORDS: jump over punctuation in one go"),
    *K("0", 300), *K("W", 700), *K("W", 700), *K("W", 700), *K("B", 800),
    *C("0 / ^ / $ — line start · first character · line end"),
    *K("0", 800), *K("^", 800), *K("$", 900),
    *C("f x — jump onto the next x · t x — stop just before it · F / T go backwards"),
    *K("0", 300), *K('f"', 800), *K('f"', 800), *K("t,", 900), *K("F{", 900), *SHOT,
    *C("% — jump between matching ( ) [ ] { }"),
    *K("14G", 400), *K("$", 500), *K("%", 1100), *K("%", 1100),
    *C("Motions combine with verbs: d$ · ct, · yf) · dw · c2w"),
    *K("9G", 300), *K("0", 200), *K('f"', 400), *K("ct,", 500), *K('"Ada L."', 400), *X(1100), *K("u", 700),
    *UNCAP(), *S(400),
])

LESSONS["14c-search"] = dict(file="lib/catalog.ts", steps=[
    *C("/text then return — search forward · n next · N previous"),
    *K("/Notebook", 400), *E(900), *K("n", 900), *K("n", 900), *K("N", 900),
    *C("?text — search backwards"),
    *K("?Desk", 400), *E(900), *K("n", 900),
    *C("* — search for the word under the cursor · # — same, backwards"),
    *K("/catalog", 300), *E(600), *K("*", 1000), *K("n", 900), *SHOT, *K("#", 1000),
    *C("esc clears the highlight"),
    *X(900),
    *C("A search is a motion too: d/price deletes up to the next 'price'"),
    *K("12G", 300), *K("0", 200), *K("w", 300), *K("d/price", 500), *E(1200), *K("u", 800),
    *UNCAP(), *S(400),
])

LESSONS["14d-marks"] = dict(file="lib/catalog.ts", steps=[
    *C("ma — drop mark a here · 'a — jump back to it from anywhere"),
    *K("20G", 500), *K("ma", 800), *K("G", 900), *K("'a", 1200), *SHOT,
    *C("⌃O — walk back through every place you jumped from"),
    *K("gg", 700), *K("50G", 700), *K("G", 700), *CT("o", 900), *CT("o", 900), *CT("o", 900),
    *C("`` — bounce between your last two positions"),
    *K("12G", 400), *K("45G", 600), *K("``", 1000), *K("``", 1000),
    *C("`. — jump to your last edit · gi — keep typing where you stopped"),
    *K("30G", 400), *K("A", 300), *K(" // check stock", 400), *X(500), *K("gg", 800), *K("`.", 1100),
    *K("gg", 700), *K("gi", 600), *K("!", 400), *X(900),
    *UNCAP(), *S(400),
])

# ---- 15 Selection & clipboard ----------------------------------------------
LESSONS["15a-all"] = dict(file="lib/users.ts", steps=[
    *C("ggVG — select the whole file, top to bottom"),
    *K("gg", 400), *K("V", 500), *K("G", 1500), *SHOT,
    *C("y — copies it straight to the macOS clipboard: ⌘V in your browser works"),
    *K("y", 1300),
    *C("Proof: open a terminal (⌥I) and print the clipboard"),
    *CT("g", 1200), *K("pbpaste | head -4", 300), *E(1800), *CT("g", 900),
    *C(":%y — copy the whole file without selecting anything"),
    *K(";%y", 300), *E(1300),
    *C("ggdG — delete everything · u — bring it back"),
    *K("ggdG", 1200), *K("u", 1000),
    *UNCAP(), *S(400),
])

LESSONS["15b-edges"] = dict(file="lib/catalog.ts", steps=[
    *C("vG — select from the cursor DOWN to the end of the file"),
    *K("30G", 500), *K("v", 400), *K("G", 1400), *X(500),
    *C("vgg — select from the cursor UP to the top"),
    *K("30G", 500), *K("v", 400), *K("gg", 1400), *X(500),
    *C("VG / Vgg — the same, but whole lines"),
    *K("30G", 400), *K("V", 400), *K("G", 1300), *X(500),
    *C("V} / V{ — to the end / start of the current block"),
    *K("51G", 400), *K("V", 300), *K("}", 1300), *X(400),
    *C("V5j / V5k — this line plus 5 below / above"),
    *K("20G", 400), *K("V5j", 1200), *SHOT, *X(400), *K("V5k", 1200), *X(400),
    *C("No selection needed: yG copies to the end · dgg deletes to the top"),
    *K("30G", 300), *K("yG", 1600),
    *UNCAP(), *S(400),
])

LESSONS["15c-objects"] = dict(file="app/page.tsx", steps=[
    *C('vi" — inside the quotes · va" — including the quotes'),
    *K("/className", 300), *E(500), *K('vi"', 1100), *X(400), *K('va"', 1100), *X(400),
    *C("vi( / vi{ — inside parentheses / braces"),
    *K("/displayName(", 300), *E(500), *K("vi(", 1100), *X(400), *K("vi{", 1100), *X(400),
    *C("vit — inside a JSX tag · vat — the whole element"),
    *K("/<h1", 300), *E(500), *K("vit", 1100), *X(400), *K("vat", 1100), *SHOT, *X(400),
    *C("vip — the whole block · o — hop to the other end of the selection"),
    *K("vip", 1100), *K("o", 900), *K("o", 900), *X(400),
    *C("gv — re-select whatever you selected last"),
    *K("gv", 1200), *X(400),
    *C("Skip the selecting: ci( · dat · yi{ act on the object directly"),
    *K("/<h1", 300), *E(400), *K("dat", 1200), *K("u", 900),
    *UNCAP(), *S(400),
])

LESSONS["15d-block"] = dict(file="lib/config.ts", steps=[
    *C("⌃V selects a column · I + text + esc types it on every line at once"),
    *K("8G", 400), *K("f/", 400), *CT("v", 500), *K("4j", 1200),
    *K("I", 400), *K("/app", 500), *X(1500), *SHOT,
    *C("$ then A — append to the end of every line, whatever their length"),
    *K("8G", 400), *CT("v", 400), *K("4j", 500), *K("$", 500), *K("A", 400), *K(" // page", 400), *X(1400),
    *C("r — replace every selected character (here every 0 becomes 9)"),
    *K("16G", 400), *K("f0", 300), *CT("v", 400), *K("4j", 700), *K("r9", 1400),
    *UNCAP(), *S(400),
])

# ---- 16 Change in one file -------------------------------------------------
LESSONS["16a-substitute"] = dict(file="lib/users.ts", steps=[
    *C(":%s/old/new/g — replace everywhere in the file (live preview as you type)"),
    *K(";%s/users/accounts/g", 1300), *E(1500), *SHOT, *K("u", 900),
    *C("Add c to confirm each one: y yes · n no · a all · q quit"),
    *K(';%s/"pro"/"premium"/gc', 700), *E(1000), *K("y", 900), *K("n", 900), *K("y", 900), *K("y", 1100),
    *C("Select lines first — then :s changes only those"),
    *K("9G", 400), *K("V", 300), *K("2j", 500), *K(":s/acme.dev/acme.io/", 900), *E(1600),
    *UNCAP(), *S(400),
])

LESSONS["16b-cgn"] = dict(file="lib/users.ts", steps=[
    *C("* on a word, then cgn — change the next match"),
    *K("/users:", 300), *E(500), *K("*", 900), *K("cgn", 500), *K("accounts", 400), *X(1000),
    *C(". — do the same change on the next match"),
    *K(".", 1000), *K(".", 1100), *SHOT,
    *C("n moves on without changing — you decide match by match"),
    *S(1500),
    *UNCAP(), *S(400),
])

LESSONS["16c-global"] = dict(file="lib/legacy.js", steps=[
    *C(":g/pattern/norm A; — run Normal-mode keys on every matching line"),
    *K(";g/require/norm A;", 900), *E(1500),
    *C("Visual + :norm — the same for selected lines (here: comment them out)"),
    *K("gg", 300), *K("V", 300), *K("2j", 500), *K(":norm I// ", 700), *E(1500), *SHOT,
    *C(":g/pattern/d — delete every matching line"),
    *K(";g/crypto/d", 800), *E(1300), *K("u", 900),
    *C(":v/pattern/d — keep ONLY the matching lines"),
    *K(";v/http/d", 800), *E(1300), *K("u", 900),
    *UNCAP(), *S(400),
])

LESSONS["16d-numbers"] = dict(file="lib/config.ts", steps=[
    *C("⌃A / ⌃X — add / subtract 1 from the next number on the line"),
    *K("2G", 400), *CT("a", 700), *CT("a", 700), *CT("x", 1000),
    *C("Counts work: 100⌃A adds 100"),
    *K("3G", 400), *K("100", 300), *CT("a", 1200),
    *C("⌃V a column of numbers, then g⌃A — they become 1, 2, 3, 4, 5"),
    *K("16G", 400), *K("0", 200), *K("f0", 400), *CT("v", 400), *K("4j", 600), *K("g", 300), *CT("a", 1600), *SHOT,
    *C("In tmux press ⌃A twice — the first ⌃A is your tmux prefix"),
    *S(1600),
    *C("gUiw — UPPERCASE a word · guiw — lowercase · ~ — flip one letter"),
    *K("9G", 300), *K("f/", 300), *K("l", 200), *K("gUiw", 1000), *K("guiw", 900), *K("~", 900),
    *UNCAP(), *S(400),
])

# ---- 17 Change across files ------------------------------------------------
LESSONS["17a-cdo"] = dict(file="app/page.tsx", steps=[
    *C("SPC f g finds every use · ⌃Q sends all the results to the quickfix list"),
    *K(" fg", 800), *K("displayName", 1600),
    *CT("q", 1600), *SHOT,
    *C(":cdo s/old/new/g — change every result · then :wa saves every file"),
    *K(";cdo s/displayName/formatUser/g", 800), *E(1500), *K(";wa", 400), *E(1700),
    *C("]q / [q — walk the list: every match now says formatUser"),
    *K("]q", 900), *K("]q", 900), *K("[q", 900),
    *C("SPC f g again to double-check"),
    *K(" fg", 700), *K("formatUser", 1600), *X(500),
    *UNCAP(), *S(400),
])

LESSONS["17b-grep"] = dict(file="app/page.tsx", steps=[
    *C(":grep runs ripgrep — results go straight into the quickfix list"),
    *K(";silent grep proUsers | copen", 800), *E(1700),
    *C(":cfdo — once per FILE: %s replaces in the whole file, update saves it"),
    *K(";cfdo %s/proUsers/paidUsers/ge | update", 800), *E(1900), *SHOT,
    *C("SPC g g — git shows exactly which files changed"),
    *K(" gg", 2200),
    *C("Code symbols? Prefer SPC r a (LSP rename). :cdo / :cfdo work on any text"),
    *S(1700),
    *UNCAP(), *S(400),
])

# ---- 18 Macros -------------------------------------------------------------
LESSONS["18a-record"] = dict(file="data/team.txt", steps=[
    *C("qa — start recording a macro into register a"),
    *K("gg", 300), *K("qa", 900),
    *C("Do the edit once: turn 'Ada Lovelace' into 'Lovelace, Ada'"),
    *K("0", 300), *K("dW", 600), *K("A", 300), *K(", ", 300), *X(400), *K("p", 600), *K("x", 500), *K("j", 600),
    *C("q — stop recording"),
    *K("q", 900),
    *C("@a — replay it on the next line"),
    *K("@a", 1300),
    *C("@@ — repeat the last macro"),
    *K("@@", 1300),
    *C("3@a — run it three more times"),
    *K("3@a", 1600), *SHOT,
    *C("Do it once, replay forever — that's the whole trick"),
    *S(1500),
    *UNCAP(), *S(400),
])

LESSONS["18b-norm"] = dict(file="lib/legacy.js", steps=[
    *C("Record once on line 1: turn require(...) into import ... from"),
    *K("qa", 600), *K("0", 300), *K("ciw", 300), *K("import", 300), *X(400), *K("f=", 400), *K("cf(", 400),
    *K("from ", 400), *X(400), *K("$x", 600), *K("q", 1000),
    *C("Select the other lines · :norm @a replays the macro on each one"),
    *K("j", 300), *K("V", 300), *K("G", 600), *K(":norm @a", 800), *E(1600), *SHOT,
    *C("Six lines in one go — it works the same for 600"),
    *S(1600),
    *UNCAP(), *S(400),
])

LESSONS["18c-search"] = dict(file="lib/catalog.ts", steps=[
    *C("Start a macro with a search and it finds its own next target"),
    *K("gg", 400),
    *C("qa · /true · ciw false · esc · q"),
    *K("qa", 500), *K("/true", 300), *E(600), *K("ciw", 300), *K("false", 300), *X(400), *K("q", 900),
    *C("100@a — runs until the search finds nothing more, then stops by itself"),
    *K("100@a", 1900), *SHOT,
    *C("Check: /true — no drafts left"),
    *K("/true", 300), *E(1600),
    *UNCAP(), *S(400),
])

LESSONS["18d-registers"] = dict(file="data/team.txt", steps=[
    *C("Record a tiny macro: qa A , esc j q — adds a comma"),
    *K("qa", 400), *K("A", 300), *K(",", 300), *X(300), *K("j", 300), *K("q", 1000),
    *C(":reg a — see exactly what a macro contains"),
    *K(";reg a", 400), *E(2200), *E(500),
    *C('Edit it as text: "ap pastes it · change it · 0"ay$ saves it back'),
    *K("G", 300), *K("o", 300), *X(300), *K('"ap', 1200), *K("0", 300), *K("f,", 400), *K("r;", 900), *K("0", 300), *K('"ay$', 900), *K("dd", 800),
    *C("@a now runs the edited version: ; instead of ,"),
    *K("3G", 300), *K("@a", 1100), *K("@@", 1100), *SHOT,
    *C("Registers a–z = 26 macro slots, and they survive restarts"),
    *S(1500),
    *UNCAP(), *S(400),
])

# ---- 19 tmux ---------------------------------------------------------------
LESSONS["19a-sessions"] = dict(tmux=True, steps=[
    *TC("You are in a tmux session called web — its name is bottom-left"), *S(1400),
    *TC("Make another session in the background", "tmux new -s api -d"),
    *K("tmux new -s api -d", 400), *E(1000),
    *TC("Session switcher: j / k to move, return to open", "⌃A s"),
    *TK("s", 1500), *K("j", 800), *E(1300),
    *TC("Previous / next session", "⌃A (   ⌃A )"),
    *TK("(", 1200), *TK(")", 1200),
    *TC("Rename the current session", "⌃A $"),
    *TK("$", 700), *CT("u", 300), *K("frontend", 400), *E(1100),
    *TC("List every session", "tmux ls"),
    *K("tmux ls", 300), *E(1500), *SHOT,
    *TC("Detach: everything keeps running · tmux a -t name brings it back", "⌃A d   then   tmux a -t frontend"),
    *TK("d", 1500), *K("tmux ls", 300), *E(1300), *K("tmux a -t frontend", 300), *E(1600),
])

LESSONS["19b-windows"] = dict(tmux=True, steps=[
    *TC("New window — like a browser tab", "⌃A c"),
    *TK("c", 1000), *K("git log --oneline", 300), *E(1300),
    *TC("Rename it", "⌃A ,"),
    *TK(",", 700), *CT("u", 300), *K("git", 400), *E(1100),
    *TC("Another window, then next / previous", "⌃A c   ⌃A n   ⌃A p"),
    *TK("c", 800), *K("ls", 200), *E(800), *TK("n", 1000), *TK("p", 1000),
    *TC("Jump straight to a window by number", "⌃A 1   ⌃A 2"),
    *TK("1", 1000), *TK("2", 1000),
    *TC("Every session and window as a tree, with live previews — q closes", "⌃A w"),
    *TK("w", 2300), *SHOT, *K("q", 700),
    *TC("Close the window (y to confirm)", "⌃A &"),
    *TK("&", 700), *K("y", 1000),
])

LESSONS["19c-panes"] = dict(tmux=True, steps=[
    *TC("Split side by side (your binding)", "⌃A |"), *TK("|", 1000),
    *TC("Split top / bottom", "⌃A -"), *TK("-", 1000),
    *TC("Move between panes", "⌃A h   ⌃A l   ⌃A k"), *TK("h", 800), *TK("l", 800), *TK("k", 900),
    *TC("Zoom a pane to full screen — again to restore", "⌃A z"), *TK("z", 1400), *TK("z", 1000),
    *TC("Resize — keep tapping the letter to repeat", "⌃A H  H  H"), *TK("H", 250), *K("H", 250), *K("H", 900), *SHOT,
    *TC("Cycle through preset layouts", "⌃A space"), *TK("space", 1100), *TK("space", 1100),
    *TC("Turn a pane into its own window", "⌃A !"), *TK("!", 1200),
    *TC("Close a pane (y to confirm)", "⌃A x"), *TK("x", 600), *K("y", 1000),
])

LESSONS["19d-nvim-copy"] = dict(tmux=True, steps=[
    *TC("Split, open nvim on the right, split nvim too", "⌃A |   ·   SPC s v"),
    *TK("|", 900), *K("nvim app/page.tsx", 300), *E(2800), *K(" sv", 1000),
    *TC("Same keys cross nvim splits AND tmux panes", "⌃H  ⌃H  ⌃L  ⌃L"),
    *CT("h", 1000), *CT("h", 1200), *CT("l", 1200), *CT("l", 1000),
    *TC("Copy mode: scroll and search a pane's output with vim keys", "⌃A ["),
    *CT("h", 700), *CT("h", 700), *K("git log --oneline", 300), *E(900), *TK("[", 800), *K("k", 400), *K("k", 400), *K("k", 600),
    *TC("v selects · y copies it to the macOS clipboard", "v   $   y"),
    *K("0", 300), *K("v", 400), *K("$", 700), *K("y", 900),
    *TC("Paste it anywhere: ⌘V in any app — or pbpaste here", "pbpaste"),
    *K("pbpaste", 300), *E(1400), *SHOT,
])


import re
HEADER = re.sub(r'Set MarginFill ".*"', f'Set MarginFill "{REC}/bg.png"', open(os.path.join(REC, "header.tape")).read())


def render_step(name, st):
    k = st[0]
    if k == "hide": return "Hide"
    if k == "show": return "Show"
    if k == "type": return f"Type {q(st[1])}"
    if k == "key": return st[1]
    if k == "sleep": return f"Sleep {st[1]}ms"
    if k == "shot": return f'Screenshot "{OUT}/{name}.png"'
    raise ValueError(st)


def tape(name, lesson):
    w = f"{WORK}/{name}/acme-shop"
    lines = [f'Output "{OUT}/{name}.gif"', f'Output "{OUT}/{name}.mp4"', HEADER,
             f'Env DATABASE_URL "postgres://sensei@localhost:5499/acme"',
             f'Env LG_CONFIG_FILE "{REC}/lazygit/config.yml"',
             "Hide",
             f"Type `rm -rf {WORK}/{name} && mkdir -p {WORK}/{name} && cp -R {ROOT}/demo {w} && cd {w} && git reset -q --hard v1 && export PS1='$ ' && clear`",
             "Enter", "Sleep 2s"]
    for cmd in lesson.get("setup", []):
        lines += [f"Type {q(cmd)}", "Enter", "Sleep 300ms"]
    if lesson.get("tmux"):
        sock = f"{WORK}/{name}/sock"
        lines += [f"Type `mkdir -p {sock} && unset TMUX TMUX_PANE && export TMUX_TMPDIR={sock} PATH={REC}/bin:$PATH && export PS1='\\W ❯ ' && clear && tmux -f {REC}/tmux.conf new -s web`",
                  "Enter", "Sleep 2200ms", "Show"]
        for st in lesson["steps"]:
            lines.append(render_step(name, st))
        lines += ["Sleep 900ms", "Hide", "Ctrl+A", "Type `:kill-server`", "Enter", "Sleep 400ms"]
        return "\n".join(l for l in lines if l) + "\n"
    lines += ["Type `unset TMUX TMUX_PANE`", "Enter"]
    lines += [f"Type `clear && nvim -i NONE -c 'luafile {REC}/sensei.lua' {lesson['file']}`", "Enter", "Sleep 4500ms",
              # warm up lazy-loaded which-key so the first on-camera SPC shows its popup
              'Type " "', "Sleep 900ms", "Escape", "Sleep 400ms",
              'Type " "', "Sleep 900ms", "Escape", "Sleep 400ms", "Show"]
    for st in lesson["steps"]:
        lines.append(render_step(name, st))
    lines.append("Sleep 800ms")
    return "\n".join(lines) + "\n"


def write_wrapper():
    """bin/nvim: launches nvim with a throwaway ShaDa + the overlay (used inside tmux clips)."""
    os.makedirs(os.path.join(REC, "bin"), exist_ok=True)
    path = os.path.join(REC, "bin", "nvim")
    with open(path, "w") as f:
        f.write("#!/bin/sh\n"
                "# recording wrapper: throwaway ShaDa + keycast/caption overlay\n"
                f'PATH=$(printf %s "$PATH" | sed "s#{REC}/bin:##")\n'
                f'exec nvim -i NONE -c "luafile {REC}/sensei.lua" "$@"\n')
    os.chmod(path, 0o755)


if __name__ == "__main__":
    write_wrapper()
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.join(REC, "tapes"), exist_ok=True)
    only = sys.argv[1:]
    for name, lesson in LESSONS.items():
        if only and name not in only:
            continue
        with open(os.path.join(REC, "tapes", f"{name}.tape"), "w") as f:
            f.write(tape(name, lesson))
    print("wrote", len(only) or len(LESSONS), "tapes")
