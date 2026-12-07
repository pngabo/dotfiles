#!/usr/bin/env python3
"""Build Neovim Sensei: print.html (-> PDF) and the interactive HTML companion."""
import html, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lessons import LESSONS, WORKFLOWS, MAC_KEYS, MAC_OPTION, MAC_NOTES  # noqa: E402

SEP = {"/", "or", "then", "…", "→", "+"}

BELTS = {
    "White belt": ("#f2e9e1", "#575279"), "Yellow belt": ("#f6c177", "#575279"),
    "Orange belt": ("#ea9d34", "#faf4ed"), "Green belt": ("#56949f", "#faf4ed"),
    "Blue belt": ("#286983", "#faf4ed"), "Brown belt": ("#9a6b55", "#faf4ed"),
    "Black belt": ("#2a273f", "#faf4ed"),
    "Mouse-free": ("#d7827e", "#faf4ed"),
}

e = html.escape


def keys_html(spec: str) -> str:
    if spec.startswith("~"):
        return f'<span class="lbl">{e(spec[1:])}</span>'
    out = []
    for token in spec.split("  "):
        token = token.strip()
        if not token:
            continue
        if token.startswith(":") or token.startswith("$") or token.startswith("tmux "):
            out.append(f'<code class="cmd">{e(token)}</code>')
            continue
        parts = []
        for p in token.split(" "):
            if p in SEP:
                parts.append(f'<span class="sep">{e(p)}</span>')
            elif p:
                parts.append(f"<kbd>{e(p)}</kbd>")
        out.append('<span class="combo">' + "".join(parts) + "</span>")
    return '<span class="alt">·</span>'.join(out)


def belt_chip(belt):
    bg, fg = BELTS[belt]
    return f'<span class="belt" style="--bg:{bg};--fg:{fg}"><i></i>{e(belt)}</span>'


def groups_html(groups):
    blocks = []
    for title, rows in groups:
        trs = "".join(f"<tr><td class='k'>{keys_html(k)}</td><td>{e(d)}</td></tr>" for k, d in rows)
        blocks.append(f"<section class='grp'><h4>{e(title)}</h4><table>{trs}</table></section>")
    return "".join(blocks)


CSS = r"""
:root{
  --base:#faf4ed; --surface:#fffaf3; --overlay:#f2e9e1; --muted:#9893a5; --subtle:#797593; --text:#575279;
  --love:#b4637a; --gold:#ea9d34; --rose:#d7827e; --pine:#286983; --foam:#56949f; --iris:#907aa9;
  --hl:#dfdad9;
  --serif:"Iowan Old Style","Palatino","Georgia",serif;
  --sans:"Avenir Next","Avenir","Helvetica Neue",sans-serif;
  --mono:"JetBrainsMono Nerd Font","JetBrains Mono",ui-monospace,monospace;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--base);color:var(--text);font-family:var(--sans);
  -webkit-print-color-adjust:exact;print-color-adjust:exact}
h1,h2,h3{font-family:var(--serif);font-weight:600;letter-spacing:-.01em;margin:0}
kbd{font-family:var(--mono);font-size:.78em;font-weight:700;color:var(--text);background:var(--surface);
  border:1px solid var(--hl);border-bottom-width:2.5px;border-radius:5px;padding:.08em .42em;margin:0 .12em;
  white-space:nowrap;display:inline-block;line-height:1.35}
code.cmd{font-family:var(--mono);font-size:.78em;color:var(--pine);background:#e8f0f1;border-radius:5px;padding:.1em .4em;white-space:nowrap}
.lbl{font-weight:700;color:var(--pine);font-size:.88em}
.sep{color:var(--muted);font-size:.8em;margin:0 .15em}
.alt{color:var(--muted);margin:0 .35em}
.combo{white-space:nowrap}
.belt{display:inline-flex;align-items:center;gap:.45em;font:700 .68rem var(--sans);letter-spacing:.12em;text-transform:uppercase;
  background:var(--bg);color:var(--fg);border-radius:99px;padding:.32em .8em .3em .55em}
.belt i{width:.9em;height:.32em;border-radius:2px;background:currentColor;opacity:.55}
table{border-collapse:collapse;width:100%}
td{padding:.28em .4em;vertical-align:top;font-size:.82rem;line-height:1.35;border-bottom:1px solid #efe6dc}
tr:last-child td{border-bottom:none}
td.k{width:46%}
.grp{background:var(--surface);border:1px solid #efe6dc;border-radius:12px;padding:.7em .8em .5em;break-inside:avoid}
.grp h4{margin:0 0 .35em;font:700 .66rem var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--love)}
.drill,.tip{border-radius:12px;padding:.8em 1em;font-size:.82rem;line-height:1.45;break-inside:avoid}
.drill{background:linear-gradient(135deg,#efe3f5,#e3eff1)}
.drill h4,.tip h4{margin:0 0 .3em;font:700 .66rem var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--iris)}
.drill ol{margin:.2em 0 0;padding-left:1.2em}
.drill li{margin:.15em 0}
.tip{background:#fbeee0;border-left:4px solid var(--gold)}
.tip h4{color:#b97a1d}
.frame{border-radius:14px;overflow:hidden;box-shadow:0 10px 30px rgba(87,82,121,.18),0 2px 6px rgba(87,82,121,.12);background:#000}
.frame img,.frame video{display:block;width:100%;height:auto}

/* ---------------- print ---------------- */
@page{size:A4;margin:14mm 15mm 15mm;background:#faf4ed;
  @bottom-left{content:"Neovim Sensei";font:600 7pt "Avenir Next",sans-serif;letter-spacing:.12em;color:#9893a5;text-transform:uppercase}
  @bottom-right{content:counter(page) " / " counter(pages);font:600 7pt "Avenir Next",sans-serif;color:#9893a5}}
@page cover{margin:0;@bottom-left{content:none}@bottom-right{content:none}}
.print .page{break-before:page}
.print .page:first-child{break-before:auto}
.print .foot{display:none}
.print .cover{page:cover;width:210mm;height:297mm;padding:15mm;overflow:hidden}
.cover{background:linear-gradient(135deg,#f4c2c2 0%,#c9b6e4 38%,#a8d8e0 70%,#f6d8ae 100%)!important;display:flex;flex-direction:column}
.cover .card{background:rgba(250,244,237,.86);border-radius:22px;padding:16mm 14mm;margin-top:auto;box-shadow:0 20px 50px rgba(87,82,121,.22)}
.cover .kicker{font:700 .72rem var(--sans);letter-spacing:.3em;text-transform:uppercase;color:var(--love)}
.cover h1{font-size:3.6rem;line-height:1;margin:.15em 0 .1em;color:#3e3a5e}
.cover h1 span{color:var(--pine)}
.cover p.sub{font-size:1.05rem;margin:.6em 0 1.2em;color:var(--subtle);max-width:30em;line-height:1.5}
.cover .belts{display:flex;flex-wrap:wrap;gap:6px}
.cover .shot{margin:0 0 9mm}
.cover .meta{margin-top:1.2em;font:.7rem var(--mono);color:var(--muted)}
.toc h2{font-size:1.9rem;margin-bottom:.2em}
.toc .lead{color:var(--subtle);font-size:.92rem;line-height:1.55;margin:.4em 0 1.1em}
.toc ol{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:7px 14px}
.toc li{display:flex;align-items:center;gap:10px;background:var(--surface);border:1px solid #efe6dc;border-radius:10px;padding:8px 10px}
.toc .num{font:700 1.05rem var(--serif);color:var(--iris);width:1.6em}
.toc .t{font-weight:600;font-size:.88rem}
.toc .g{font-size:.7rem;color:var(--muted)}
.legend{margin-top:12px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.legend div{background:var(--surface);border-radius:10px;padding:8px 10px;font-size:.76rem;border:1px solid #efe6dc}
.howto{margin-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.howto div{font-size:.8rem;line-height:1.5;background:var(--surface);border:1px solid #efe6dc;border-radius:12px;padding:10px 12px}
.howto b{color:var(--pine)}
.lesson .head{display:flex;align-items:flex-end;gap:12px;margin-bottom:4mm}
.lesson .num{font:700 3.2rem/0.85 var(--serif);color:transparent;-webkit-text-stroke:1.5px var(--iris)}
.lesson h2{font-size:1.9rem;line-height:1.05}
.lesson .goal{font-size:.9rem;color:var(--subtle);line-height:1.5;margin:0 0 4mm}
.lesson .watch{font:.66rem var(--mono);color:var(--muted);margin:2mm 0 4mm;text-align:right}
.print .lesson .grid{display:grid;grid-template-columns:1fr 1fr;gap:4mm;align-items:start}
.print .lesson .grp{break-inside:avoid}
.print .lesson .bottom{display:grid;grid-template-columns:1.4fr 1fr;gap:4mm;margin:0 0 4mm;break-inside:avoid}
.print .lesson .frame{break-inside:avoid}
.flows h2,.qr h2{font-size:1.9rem;margin-bottom:1mm}
.flows .lead,.qr .lead{color:var(--subtle);font-size:.88rem;margin:0 0 5mm}
.flows .cards{display:grid;grid-template-columns:1fr 1fr;gap:5mm}
.flow{background:var(--surface);border:1px solid #efe6dc;border-radius:14px;padding:5mm}
.flow h3{font-size:1.1rem;margin-bottom:3mm;color:var(--pine)}
.flow ol{margin:0;padding:0;list-style:none;counter-reset:s}
.flow li{counter-increment:s;position:relative;padding:1.6mm 0 1.6mm 9mm;font-size:.8rem;border-bottom:1px dashed #efe6dc}
.flow li:last-child{border:none}
.flow li::before{content:counter(s);position:absolute;left:0;top:1.4mm;width:6mm;height:6mm;border-radius:50%;background:var(--iris);color:#fff;
  font:700 .66rem/6mm var(--sans);text-align:center}
.print .qr .cols{columns:2;column-gap:5mm}
.qr .grp{margin-bottom:3mm;padding:.5em .6em .3em}
.qr td{font-size:.7rem;padding:.18em .3em}
.qr td.k{width:50%}
.qr .grp h4{font-size:.56rem}

/* ---------------- clips & parts ---------------- */
.toc li.part{grid-column:1/-1;background:none;border:none;padding:6px 2px 0;font:700 .7rem var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--love)}
.toc ol{gap:5px 12px}.toc li{padding:6px 10px}
.clipgrid{display:grid;grid-template-columns:1fr 1fr;gap:4mm;margin-bottom:5mm}
.clipcard{margin:0;break-inside:avoid}
.clipcard .frame{border-radius:10px}
.clipcard figcaption{font-size:.74rem;margin-top:1.6mm;line-height:1.35}
.clipcard figcaption b{color:var(--iris);font-family:var(--mono);margin-right:.3em}
.clipcard figcaption span{display:block;font:.6rem var(--mono);color:var(--muted)}
.web .clip{margin-bottom:22px}
.web .cliptitle{font:600 1.05rem var(--serif);margin:0 0 8px;color:var(--text)}
.web .cliptitle b{font-family:var(--mono);color:var(--iris);font-size:.85rem;margin-right:.4em}
.web nav .part{font:700 .62rem var(--sans);letter-spacing:.16em;text-transform:uppercase;color:var(--love);margin:14px 10px 2px}

/* ---------------- Mac setup ---------------- */
.mac h2{font-size:1.9rem;margin-bottom:1mm}
.mac .lead{color:var(--subtle);font-size:.9rem;margin:0 0 5mm}
.mackeys{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;margin-bottom:6mm}
.mackeys div{background:var(--surface);border:1px solid #efe6dc;border-radius:12px;padding:10px 6px;text-align:center;font-size:.72rem;color:var(--subtle)}
.mackeys kbd{display:block;margin:0 auto 6px;font-size:1.05rem;width:fit-content;padding:.15em .55em}
.optbox{background:linear-gradient(135deg,#efe3f5,#e3eff1);border-radius:16px;padding:6mm 6mm 4mm;margin-bottom:6mm}
.optbox h3{font-size:1.15rem;color:var(--pine);margin-bottom:2mm}
.optbox p{font-size:.84rem;line-height:1.5;margin:0 0 4mm}
table.opt td{font-size:.82rem;padding:.5em .5em;border-bottom:1px solid rgba(87,82,121,.12);background:rgba(255,250,243,.7)}
table.opt td.app{font-weight:700;width:22%}
table.opt td.where{color:var(--subtle);font-size:.74rem}
table.opt code.cmd{font-size:.8em}
.notes{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.note{background:var(--surface);border:1px solid #efe6dc;border-radius:12px;padding:4mm}
.note h4{margin:0 0 1.5mm;font:700 .72rem var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--love)}
.note p{margin:0;font-size:.8rem;line-height:1.5}
.web .mac{padding:34px 0;border-top:1px solid #efe6dc}

/* ---------------- web companion ---------------- */
.web{display:grid;grid-template-columns:270px 1fr;min-height:100vh}
.web nav{position:sticky;top:0;height:100vh;overflow:auto;padding:26px 18px;background:linear-gradient(180deg,#f4e3e5,#e7e1f2 45%,#dcecef)}
.web nav .brand{font:700 1.5rem var(--serif);color:#3e3a5e;margin-bottom:2px}
.web nav .brand span{color:var(--pine)}
.web nav small{color:var(--subtle);font-size:.75rem}
.web nav a{display:flex;gap:10px;align-items:center;padding:8px 10px;border-radius:10px;color:var(--text);text-decoration:none;font-size:.88rem;margin-top:3px}
.web nav a:hover,.web nav a.on{background:rgba(250,244,237,.8)}
.web nav a b{font:700 .9rem var(--serif);color:var(--iris);width:1.6em}
.web nav .dot{width:9px;height:9px;border-radius:50%;flex:none;margin-left:auto}
.web main{padding:40px 56px 80px;max-width:1180px}
.web .hero{border-radius:24px;padding:42px 44px;background:linear-gradient(135deg,#f4c2c2,#c9b6e4 40%,#a8d8e0 72%,#f6d8ae);margin-bottom:34px}
.web .hero .in{background:rgba(250,244,237,.85);border-radius:18px;padding:30px 34px}
.web .hero h1{font-size:3rem;color:#3e3a5e}.web .hero h1 span{color:var(--pine)}
.web .hero p{color:var(--subtle);font-size:1.05rem;line-height:1.6;max-width:44em}
.web .lesson{padding:34px 0;border-top:1px solid #efe6dc}
.web .lesson .grid{columns:2;column-gap:18px}
.web .lesson .grid .grp{margin-bottom:16px}
.web .lesson .bottom{display:grid;grid-template-columns:1.4fr 1fr;gap:18px;margin-top:6px}
.web .ctrl{display:flex;gap:8px;justify-content:flex-end;margin:10px 0 18px}
.web .ctrl button{font:600 .78rem var(--sans);border:1px solid var(--hl);background:var(--surface);color:var(--text);border-radius:99px;padding:6px 14px;cursor:pointer}
.web .ctrl button:hover{border-color:var(--iris);color:var(--iris)}
.web .flows,.web .qr{padding:34px 0;border-top:1px solid #efe6dc}
.web .qr .cols{columns:3;column-gap:16px}
.web .qr .grp{margin-bottom:12px}
@media (max-width:1000px){.web{grid-template-columns:1fr}.web nav{position:static;height:auto}.web main{padding:24px}
  .web .lesson .grid,.web .qr .cols{columns:1}.web .lesson .bottom,.flows .cards{grid-template-columns:1fr}}
"""


def lesson_block(i, L, media, keys_last=False):
    drill = "".join(f"<li>{e(d)}</li>" for d in L["drill"])
    bottom = f"""<div class="bottom">
      <div class="drill"><h4>Dojo drill</h4><ol>{drill}</ol></div>
      <div class="tip"><h4>Sensei says</h4>{e(L['tip'])}</div>
    </div>"""
    return f"""
    <div class="head"><div class="num">{i:02d}</div><div>{belt_chip(L['belt'])}<h2>{e(L['title'])}</h2></div></div>
    <p class="goal">{e(L['goal'])}</p>
    {media}
    {"" if not keys_last else bottom}
    <div class="grid">{groups_html(L['groups'])}</div>
    {bottom if not keys_last else ""}"""


def flows_html():
    cards = "".join(
        f"<div class='flow'><h3>{e(t)}</h3><ol>{''.join(f'<li>{keys_inline(s)}</li>' for s in steps)}</ol></div>"
        for t, steps in WORKFLOWS)
    return f"""<h2>Everyday workflows</h2><p class="lead">The lessons, combined into the loops you'll run every day.</p>
    <div class="cards">{cards}</div>"""


def keys_inline(s):
    # render things like "SPC g g → s → cc" with keycaps, prose stays prose
    words = s.split(" ")
    out = []
    for w in words:
        if w in {"SPC", "⌃S", "⌃F", "⌥I", "tab", "return", "s", "cc", ";wq", "]x", "co", "ct", "cb", "K", "gd", "g", "f", "p", "c", "t", "d", "m", "v", "e", "o", "b", "q", "S", "W", "x"} or w.startswith("SPC"):
            out.append(f"<kbd>{e(w)}</kbd>")
        elif w.startswith(":"):
            out.append(f"<code class='cmd'>{e(w)}</code>")
        else:
            out.append(e(w))
    return " ".join(out).replace("</code> <code class='cmd'>", " ")


def quickref_html():
    blocks = []
    for i, L in enumerate(LESSONS, 1):
        rows = []
        for _, grp in L["groups"]:
            rows += grp
        trs = "".join(f"<tr><td class='k'>{keys_html(k)}</td><td>{e(d)}</td></tr>" for k, d in rows)
        blocks.append(f"<section class='grp'><h4>{i:02d} · {e(L['title'])}</h4><table>{trs}</table></section>")
    return blocks


def n_clips():
    return sum(len(L["clips"]) if L.get("clips") else 1 for L in LESSONS)


def mac_html():
    keys = "".join(f"<div><kbd>{e(k)}</kbd><span>{e(v)}</span></div>" for k, v in MAC_KEYS)
    rows = "".join(f"<tr><td class='app'>{e(a)}</td><td><code class='cmd'>{e(c)}</code></td><td class='where'>{e(w)}</td></tr>"
                   for a, c, w in MAC_OPTION)
    notes = "".join(f"<div class='note'><h4>{keys_text(t)}</h4><p>{keys_text(d)}</p></div>" for t, d in MAC_NOTES)
    return f"""<h2>Set up your Mac</h2>
      <p class="lead">Five minutes, once. Everything in this guide uses MacBook keys.</p>
      <div class="mackeys">{keys}</div>
      <div class="optbox"><h3>Make ⌥ option work as Alt in your terminal</h3>
        <p>Neovim's <kbd>⌥</kbd> shortcuts (like <kbd>⌥I</kbd> for the floating terminal) only work if the terminal sends
        option as Alt/Meta. Out of the box, macOS turns <kbd>⌥I</kbd> into the character <b>ˆ</b> instead.</p>
        <table class="opt">{rows}</table></div>
      <div class="notes">{notes}</div>"""


def keys_text(t):
    return e(t)


def build_print(stills_dir):
    pages = []
    total = len(LESSONS)
    belts = "".join(belt_chip(b) for b in BELTS)
    pages.append(f"""<section class="page cover">
      <div class="shot frame"><img src="{stills_dir}/10-debug.png"></div>
      <div class="card">
        <div class="kicker">A dojo for your own config</div>
        <h1>Neovim <span>Sensei</span></h1>
        <p class="sub">{len(LESSONS)} lessons and {n_clips()} animations — from survival to mouse-free — written for <em>your</em> setup:
        TypeScript, React & Next.js, Postgres, Markdown, Git, macros and tmux.</p>
        <div class="belts">{belts}</div>
        <div class="meta">~/.config/nvim · NvChad v2.5 · Neovim 0.12 · every key verified against the live config</div>
      </div></section>""")

    def li(i, L):
        extra = f" · {len(L['clips'])} animations" if L.get("clips") else ""
        return (f"<li><span class='num'>{i:02d}</span><span><div class='t'>{e(L['title'])}</div>"
                f"<div class='g'>{e(L['belt'])}{extra}</div></span></li>")
    p1 = "".join(li(i, L) for i, L in enumerate(LESSONS, 1) if not L.get("clips"))
    p2 = "".join(li(i, L) for i, L in enumerate(LESSONS, 1) if L.get("clips"))
    toc = (f"<li class='part'>Part I — Your toolkit</li>{p1}"
           f"<li class='part'>Part II — Mouse-free mastery</li>{p2}")
    pages.append(f"""<section class="page toc">
      <h2>How to train</h2>
      <p class="lead">Do one lesson a day. Watch its animation, try every key once, then do the <b>Dojo drill</b> in a real project
      until you don't have to think. Don't move on until the drill feels boring — boredom means it's in your fingers.</p>
      <ol>{toc}</ol>
      <div class="legend">
        <div><kbd>SPC</kbd> is the <b>space bar</b> — your leader key. <kbd>SPC</kbd><kbd>f</kbd><kbd>f</kbd> means space, f, f in sequence.</div>
        <div><kbd>⌃S</kbd> = hold <b>control</b>, press s. <kbd>⌥I</kbd> = hold <b>option</b>, press i. <kbd>⇧</kbd> = shift. Mac keys throughout.</div>
        <div><code class="cmd">:Git push</code> is a command — type it after <kbd>;</kbd> (your shortcut for <kbd>:</kbd>) and press <kbd>return</kbd>.</div>
      </div>
      <div class="howto">
        <div><b>Animations.</b> Every lesson has a recording of your real Neovim in the <b>animations/</b> folder — or open
        <b>Neovim-Sensei.html</b> to watch them next to the keys. The pink chips in the top-right corner show each key as it's pressed.</div>
        <div><b>Lost?</b> Press <kbd>SPC</kbd> and wait: which-key lists what you can do next. <kbd>SPC</kbd><kbd>c</kbd><kbd>h</kbd> opens the
        full searchable cheatsheet. <kbd>esc</kbd> always gets you back to Normal mode.</div>
      </div>
      <div class="foot"><span>Neovim Sensei</span><span>2 / {total + 4}</span></div></section>""")

    pages.append(f"""<section class="page mac">{mac_html()}</section>""")

    for i, L in enumerate(LESSONS, 1):
        if L.get("clips"):
            cards = "".join(f"""<figure class="clipcard"><div class="frame"><img src="{stills_dir}/{cid}.png"></div>
                <figcaption><b>{e(cid[:3])}</b> {e(title)}<span>▶ animations/{e(cid)}.gif</span></figcaption></figure>"""
                            for cid, title in L["clips"])
            media = f'<div class="clipgrid">{cards}</div>'
        else:
            media = f"""<div class="frame"><img src="{stills_dir}/{L['id']}.png"></div>
        <div class="watch">▶ animations/{L['id']}.gif</div>"""
        pages.append(f"""<section class="page lesson">{lesson_block(i, L, media, keys_last=True)}
        <div class="foot"><span>{i:02d} · {e(L['title'])}</span><span>{i + 2} / {total + 4}</span></div></section>""")

    pages.append(f"""<section class="page flows">{flows_html()}
      <div class="foot"><span>Workflows</span><span>{total + 3} / {total + 4}</span></div></section>""")
    qr = quickref_html()
    pages.append(f"""<section class="page qr"><h2>Quick reference</h2><p class="lead">Every key from every lesson. Print this page and keep it next to your keyboard.</p>
      <div class="cols">{''.join(qr)}</div>
      <div class="foot"><span>Quick reference</span><span>{total + 4} / {total + 4}</span></div></section>""")
    return f"<!doctype html><html><head><meta charset='utf-8'><title>Neovim Sensei</title><style>{CSS}</style></head><body class='print'>{''.join(pages)}</body></html>"


def build_web(anim_dir):
    def a(i, L):
        return f"<a href='#{L['id']}'><b>{i:02d}</b>{e(L['title'])}<span class='dot' style='background:{BELTS[L['belt']][0]}'></span></a>"
    nav = ("<div class='part'>Part I — Your toolkit</div>" + "".join(a(i, L) for i, L in enumerate(LESSONS, 1) if not L.get("clips"))
           + "<div class='part'>Part II — Mouse-free</div>" + "".join(a(i, L) for i, L in enumerate(LESSONS, 1) if L.get("clips")))
    nav = "<a href='#mac'><b>⌘</b>Set up your Mac</a>" + nav
    nav += "<a href='#flows'><b>★</b>Workflows</a><a href='#quickref'><b>≡</b>Quick reference</a>"
    lessons = ""
    for i, L in enumerate(LESSONS, 1):
        def clip(cid, title=""):
            head = f'<h3 class="cliptitle"><b>{e(cid[:3])}</b> {e(title)}</h3>' if title else ""
            return f"""<div class="clip">{head}<div class="frame"><video src="{anim_dir}/{cid}.mp4" poster="{anim_dir}/{cid}.png" autoplay muted loop playsinline preload="metadata"></video></div>
        <div class="ctrl"><button onclick="sp(this,0.5)">0.5×</button><button onclick="sp(this,1)">1×</button><button onclick="rs(this)">↺ restart</button><button onclick="pp(this)">⏯ pause</button></div></div>"""
        media = "".join(clip(c, t) for c, t in L["clips"]) if L.get("clips") else clip(L["id"])
        lessons += f"<section class='lesson' id='{L['id']}'>{lesson_block(i, L, media)}</section>"
    js = """
    const vid=b=>b.closest('.clip').querySelector('video');
    function sp(b,r){vid(b).playbackRate=r}
    function rs(b){const v=vid(b);v.currentTime=0;v.play()}
    function pp(b){const v=vid(b);v.paused?v.play():v.pause()}
    const io=new IntersectionObserver(es=>es.forEach(en=>{const v=en.target;en.isIntersecting?v.play():v.pause()}),{threshold:.25});
    document.querySelectorAll('video').forEach(v=>io.observe(v));
    const links=[...document.querySelectorAll('nav a')];
    const so=new IntersectionObserver(es=>es.forEach(en=>{if(en.isIntersecting){links.forEach(a=>a.classList.toggle('on',a.getAttribute('href')==='#'+en.target.id))}}),{rootMargin:'-40% 0px -55% 0px'});
    document.querySelectorAll('main section[id]').forEach(s=>so.observe(s));
    """
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
    <title>Neovim Sensei</title><style>{CSS}</style></head><body>
    <div class="web"><nav><div class="brand">Neovim <span>Sensei</span></div><small>{len(LESSONS)} lessons · {n_clips()} animations</small><div style="height:14px"></div>{nav}</nav>
    <main>
      <div class="hero"><div class="in"><h1>Neovim <span>Sensei</span></h1>
      <p>Watch each recording of <b>your own Neovim</b>, then try the keys. The chips in the top-right corner of every animation show each key as it's pressed;
      the banner at the bottom says what's happening. <kbd>SPC</kbd> = space bar (your leader) · <kbd>⌃</kbd> control · <kbd>⌥</kbd> option · <kbd>⇧</kbd> shift.</p>
      <div style="display:flex;gap:6px;flex-wrap:wrap">{''.join(belt_chip(b) for b in BELTS)}</div></div></div>
      <section class="mac" id="mac">{mac_html()}</section>
      {lessons}
      <section class="flows" id="flows">{flows_html()}</section>
      <section class="qr" id="quickref"><h2>Quick reference</h2><p class="lead">Every key from every lesson.</p><div class="cols">{''.join(quickref_html())}</div></section>
    </main></div><script>{js}</script></body></html>"""


if __name__ == "__main__":
    dest = sys.argv[1]
    with open(os.path.join(dest, "_print.html"), "w") as f:
        f.write(build_print("animations"))
    with open(os.path.join(dest, "Neovim-Sensei.html"), "w") as f:
        f.write(build_web("animations"))
    print("built")
