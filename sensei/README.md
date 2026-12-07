# Neovim Sensei — recording kit

Source of the [Neovim Sensei](https://pngabo.github.io/dotfiles/) site (`../docs/`): 19 lessons,
35 real recordings of this Neovim config.

| File | Purpose |
| --- | --- |
| `rec/lessons.py` | Lesson text: keys, tips, drills, workflows |
| `rec/gen.py` | Scripted keystrokes + captions for every clip → `rec/tapes/*.tape` |
| `rec/sensei.lua` | On-screen keycast + caption overlay, loaded only while recording |
| `rec/build.py` | Builds the HTML page |
| `rec/tmux.conf` | Your tmux bindings without plugins (recordings never touch real sessions) |
| `demo.bundle` | The practice project (tiny Next.js-style shop with git history), unpacked by `setup.sh` |

## Edit a lesson's text

```sh
$EDITOR rec/lessons.py
./build-site.sh            # → ../docs/index.html
```

## Re-record animations

Needs `brew install vhs ffmpeg ttyd`, a Nerd Font, and Postgres for lesson 11.

```sh
./setup.sh                               # once: unpack demo/ + npm install
createdb acme && psql acme -f rec/seed.sql   # lesson 11 only — then edit the DATABASE_URL Env line in rec/gen.py
python3 rec/gen.py                       # writes rec/tapes/*.tape
vhs rec/tapes/04-lsp.tape                # → out/04-lsp.mp4 / .png
./build-site.sh                          # copies new clips into ../docs/animations
```
