"""Example for the redesign skill: one layout drawn in several visual directions.

    python3 sketch-generator.py <output folder>

Writes one static first-viewport HTML file (1440x900) per direction. The markup
and BASE css are shared; each entry in THEMES adds only its own type, palette,
density and signature details, so the cards differ in look and nothing else.

This copy draws a personal capture app's home screen. To reuse it, replace the
demo content (REVIEW, LOG, TODO, TOBUY, NAV), the shared markup in page() and
row(), and the THEMES. Keep the grey "host" bar and icon rail if the app sits
inside a host whose chrome it cannot restyle.
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

REVIEW = [
    ("Gift ideas for Mia", "a kite, Lego Duplo, a balance bike",
     "Should these go on the birthday shopping list, or are they just ideas?", "Shopping", "Birthday"),
    ("Lab results.pdf", "1 file, 2 pages",
     "I can't read PDFs. Is this a health record?", "Health", "Records"),
]
LOG = [
    ("Today", [
        ("11:20", "", "", "Voice note, 0:14", "", "proc"),
        ("11:00", "Health", "Symptom", "Headache since the morning, mild", "", "filed"),
        ("08:40", "Expense", "Food", "Sandwich", "$4.00", "filed"),
        ("08:12", "Expense", "Transport", "Gas", "€45.00", "edit"),
    ]),
    ("Yesterday", [
        ("20:30", "Review", "Restaurants", "Carbonara at Luigi's", "★★★★ · $18.00", "filed"),
        ("17:10", "People", "Bob", "Met Bob. Stressed about work.", "", "filed"),
        ("12:00", "Document", "IDs & licences", "Driving licence", "expires Mar 2028", "filed"),
        ("09:20", "Item", "Books", "The Left Hand of Darkness", "", "filed"),
    ]),
]
TODO = [("Renew passport", "12 Dec", "Home"), ("Oil check", "May 2027", "Car"), ("Make the entry list wider", "", "Capture")]
TOBUY = [("Soap", "Main"), ("Milk", "Main"), ("Balloons", "Birthday"), ("Ball", "Birthday")]
NAV = [("", ["Home", "Chat"]), ("Lists", ["Tasks", "Shopping"]),
       ("Records", ["Expenses", "Items", "Reviews", "Documents", "Health", "People", "Log"]),
       ("", ["Categories", "Settings"])]
TYPE_HUE = {"Health": "#C2255C", "Expense": "#B45309", "Review": "#7C3AED", "People": "#0E7490",
            "Document": "#475569", "Item": "#15803D", "Shopping": "#1D4ED8", "": "#94A3B8"}

BASE = """*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1440px;height:900px;overflow:hidden}
body{display:grid;grid-template:44px 1fr/52px 212px 1fr;font:14px/1.35 var(--font);color:var(--ink);background:var(--ground)}
.host{grid-column:1/-1;display:flex;align-items:center;gap:12px;padding:0 16px;background:#fff;border-bottom:1px solid #E2E5EA;color:#64748B;font:600 13px system-ui}
.apps{background:#fff;border-right:1px solid #E2E5EA;display:flex;flex-direction:column;align-items:center;gap:14px;padding-top:16px}
.apps i{width:20px;height:20px;border-radius:5px;background:#CBD5E1}.apps i.on{background:#64748B}
.rail{padding:18px 12px;display:flex;flex-direction:column;gap:2px}
.rail h1{font-size:22px;padding:0 10px 12px}.rail small{padding:12px 10px 4px;font-size:11px;text-transform:uppercase;letter-spacing:.08em;opacity:.7}
.rail a{padding:6px 10px;display:block}
main{overflow:hidden;display:flex;flex-direction:column}
.band{padding:22px 32px 14px}
.cap{display:flex;align-items:center;gap:10px;height:64px;padding:0 10px 0 20px;position:relative}
.cap .ph{font-size:24px;flex:1;opacity:.55}.cap kbd{font:600 12px var(--font);padding:3px 7px;border:1px solid currentColor;border-radius:4px;opacity:.6}
.result{display:flex;align-items:center;gap:10px;margin-top:12px;font-size:14px}.result q{opacity:.75}.result .acts{margin-left:auto;display:flex;gap:14px}
.cols{display:grid;grid-template-columns:1.65fr 1fr;gap:36px;padding:8px 32px;flex:1}
.h{display:flex;align-items:baseline;gap:10px;margin:14px 0 4px}.h b{margin-left:auto}
.rv{padding:10px 0}.rv p{margin:2px 0 8px}.rv .acts{display:flex;gap:10px;align-items:center}
.r{display:flex;align-items:baseline;gap:8px;padding:7px 2px;position:relative}
.r .t{flex:1;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.v{font-variant-numeric:tabular-nums;white-space:nowrap}.tm{font-size:12px;opacity:.6;width:40px;text-align:right}
.cat{position:relative}.pop{position:absolute;left:0;top:26px;z-index:5;width:170px;padding:6px;background:#fff;color:#111;font:400 13px/1.35 var(--font);text-transform:none;letter-spacing:0;text-align:left;box-shadow:0 8px 24px #0003}
.pop div{padding:5px 8px}.pop .sel{font-weight:700}
.ck{display:flex;align-items:center;gap:10px;padding:7px 2px}.ck i{width:18px;height:18px;border:1.5px solid currentColor;flex:none}.ck .t{flex:1}.ck .m{font-size:12px;opacity:.7}
a{color:inherit}"""

THEMES = {
    "assigned": dict(
        fonts="Libre+Franklin:wght@400;600;800&family=Barlow+Condensed:wght@600;700",
        css=""":root{--font:'Libre Franklin',sans-serif;--head:'Barlow Condensed',sans-serif;--ink:#141414;--ground:#F1F2EE;--shell:#F7D117;--alert:#D5281B}
.rail{background:var(--shell)}.rail h1{font:700 30px/1 var(--head);text-transform:uppercase}.rail a.on{background:#141414;color:var(--shell);font-weight:800}
.band{background:var(--shell)}.cap{background:#fff;border:2px solid #141414}
.btn{background:#141414;color:#fff;font:800 12px var(--font);text-transform:uppercase;letter-spacing:.04em;padding:9px 14px}.btn.alt{background:none;color:#141414;border:1.5px solid #141414}
.h{background:#141414;color:#fff;padding:5px 10px;font:700 24px/1 var(--head);text-transform:uppercase;letter-spacing:.03em}.h.alert{background:var(--alert)}
.r,.ck,.rv{border-bottom:1px solid #14141440}.rv{border:2px solid var(--alert);border-top:0;padding:10px 12px}
.lead{font-weight:800;font-size:12px;text-transform:uppercase;letter-spacing:.03em}.cat{font-weight:600}.v{font-weight:700}
.r.proc .lead{border-bottom:2px dashed #141414;font-weight:600}.r.edit .cat{background:#141414;color:var(--shell);padding:0 5px}
.pop{border:2px solid #141414;box-shadow:4px 4px 0 #14141433}.pop .sel{background:var(--shell)}"""),
    "model-pick": dict(
        fonts="Overpass:wght@400;600;800&family=Overpass+Mono:wght@400;600",
        css=""":root{--font:'Overpass',sans-serif;--mono:'Overpass Mono',monospace;--ink:#0E1B2E;--ground:#F3F6FA;--shell:#12327A;--hi:#FFC917;--ok:#1E7F52}
.rail{background:var(--shell);color:#fff}.rail a.on{background:var(--hi);color:#0E1B2E;font-weight:800;border-radius:3px}
.band{background:#fff;border-bottom:1px solid #D5DEEA}.cap{background:#fff;border:2px solid var(--shell);border-radius:4px}
.btn{background:var(--shell);color:#fff;font:800 13px var(--font);padding:9px 14px;border-radius:3px}.btn.alt{background:#fff;color:var(--shell);border:1.5px solid var(--shell)}.btn.go{background:var(--hi);color:#0E1B2E}
.h{font:800 22px/1 var(--font);color:var(--shell)}.h b{font:600 12px var(--mono);letter-spacing:.06em}
.cols{grid-template-columns:2.1fr 1fr}.r{display:grid;grid-template-columns:52px 1fr 176px 108px 58px;gap:10px;padding:8px 10px;background:#fff}.r:nth-child(even){background:#E9EFF8}
.tm{font:600 13px var(--mono);opacity:1;width:auto;text-align:left}.as{display:flex;gap:7px;align-items:center}.as i{width:10px;height:10px;flex:none}
.v{text-align:right;font-weight:600}.st{font:600 11px var(--mono);text-transform:uppercase;letter-spacing:.06em;color:var(--ok)}
.st.wait{color:#0E1B2E;border:1.5px dashed #0E1B2E;padding:0 6px;justify-self:start}.r.edit .as{outline:2px solid var(--shell);outline-offset:3px}
.rv{background:#fff;border-left:6px solid var(--hi);padding:10px 14px;margin-bottom:6px}.h.alert b{background:var(--hi);color:#0E1B2E;padding:2px 8px}
.ck{background:#fff;padding:8px 10px}.ck:nth-child(even){background:#E9EFF8}.pop{border:1px solid #B8C6DA;border-radius:4px}.pop .sel{background:#E9EFF8}"""),
    "challenger-jcard": dict(
        fonts="Hanken+Grotesk:wght@400;600;800",
        css=""":root{--font:'Hanken Grotesk',sans-serif;--ink:#1F3FBF;--pencil:#6B7280;--ground:#fff;--rule:#D3DEF6;--stripe:#E0301E}
.rail{border-left:8px solid var(--stripe);border-right:1px solid var(--rule)}.rail a.on{font-weight:800;text-decoration:underline 2px;text-underline-offset:4px}
.band{border-bottom:1px solid var(--rule)}.cap{border:2px solid var(--ink);border-radius:6px}
.btn{background:var(--ink);color:#fff;font:700 13px var(--font);padding:9px 14px;border-radius:5px}.btn.alt{background:none;color:var(--ink);text-decoration:underline;padding:9px 2px}
.h{font:800 22px/1.1 var(--font);text-transform:uppercase;border-bottom:2px solid var(--ink);padding-bottom:4px}.h b{font-size:14px}
.r,.ck,.rv{border-bottom:1px solid var(--rule)}.cat{text-decoration:underline 1px;text-underline-offset:3px}.lead{font-weight:800}.v{font-weight:800}
.pencil,.r.proc,.rv p,.rv .t{color:var(--pencil)}.pencil,.r.proc .t{border-bottom:1.5px dashed var(--pencil)}.r.proc .t{flex:none}
.r.edit .cat{background:var(--ink);color:#fff;text-decoration:none;padding:0 5px;border-radius:3px}.pop{border:1.5px solid var(--ink);border-radius:6px;color:var(--ink)}.pop .sel{background:#EAF0FF}"""),
    "challenger-plate": dict(
        fonts="Schibsted+Grotesk:wght@400;500;700&family=JetBrains+Mono:wght@400;500",
        css=""":root{--font:'Schibsted Grotesk',sans-serif;--mono:'JetBrains Mono',monospace;--ink:#16181A;--ground:#F5F4F6;--seal:#DCDDF3;--rule:#C9C7C4}
.rail{border-right:1px solid var(--rule)}.rail h1{font-weight:400;letter-spacing:-.02em}.rail a.on{background:var(--ink);color:#fff}
.band{border-bottom:1px solid var(--rule)}.cap{background:#fff;border:1px solid var(--ink)}
.x::before,.x::after{content:'+';position:absolute;font:400 16px/1 var(--mono);color:var(--ink)}.x::before{left:-6px;top:-9px}.x::after{right:-6px;bottom:-8px}
.btn{background:var(--ink);color:#fff;font:500 11px var(--mono);text-transform:uppercase;letter-spacing:.12em;padding:10px 14px}.btn.alt{background:none;color:var(--ink);border:1px solid var(--ink)}
.h{font:400 26px/1.1 var(--font);letter-spacing:-.02em;border-bottom:1px solid var(--ink);padding-bottom:6px}.h b,.lead,.tm,.ck .m{font:500 11px var(--mono);text-transform:uppercase;letter-spacing:.14em}
.r,.ck,.rv{border-bottom:1px solid var(--rule)}.lead{width:92px;flex:none}.v{font-weight:500}
.seal{width:46px;height:46px;border-radius:50%;background:var(--seal);display:grid;place-items:center;font:500 8px/1.2 var(--mono);text-align:center;letter-spacing:.1em;transform:rotate(-12deg);flex:none}
.seal.none{background:none;border:1px dashed var(--ink);transform:none;font-size:15px}.result .lead{width:auto}.rv{display:flex;gap:14px;align-items:flex-start}.r.proc{opacity:.55}
.r.edit{background:#fff}.r.edit .cat{background:var(--seal);padding:0 5px}.pop{border:1px solid var(--ink)}.pop .sel{background:var(--seal)}"""),
    "canon": dict(
        fonts="",
        css=""":root{--font:system-ui,-apple-system,'Segoe UI',sans-serif;--ink:#111827;--ground:#fff;--accent:#2563EB;--rule:#E5E7EB}
.rail{background:#F9FAFB;border-right:1px solid var(--rule)}.rail a{border-radius:6px}.rail a.on{background:#E8EEFD;color:var(--accent);font-weight:600}
.cap{border:1px solid #CBD5E1;border-radius:12px;box-shadow:0 1px 3px #0000000f}
.btn{background:var(--accent);color:#fff;font:600 13px var(--font);padding:8px 14px;border-radius:8px}.btn.alt{background:#fff;color:var(--ink);border:1px solid #CBD5E1}
.h{font:600 22px/1.2 var(--font)}.h b{font:500 12px var(--font);background:#F1F5F9;border-radius:99px;padding:2px 9px;color:#475569}
.r,.ck{border-bottom:1px solid var(--rule)}.rv{border:1px solid #FCD34D;background:#FFFBEB;border-radius:10px;padding:12px 14px;margin-bottom:8px}
.dot{width:8px;height:8px;border-radius:50%;flex:none;align-self:center}.cat{font-size:12px;background:#F1F5F9;border-radius:99px;padding:1px 8px;color:#475569}.v{font-weight:600}
.ck i{border-radius:5px;border-color:#94A3B8}.r.proc{color:#94A3B8;font-style:italic}.r.edit .cat{background:var(--accent);color:#fff}.pop{border:1px solid var(--rule);border-radius:10px}.pop .sel{color:var(--accent)}"""),
}

POP = '<div class="pop"><div>Food</div><div class="sel">Transport ✓</div><div>Bills</div><div>+ New category</div></div>'


def row(key, tm, typ, cat, title, val, state):
    cls = f"r {state}" if state != "filed" else "r"
    if state == "edit":
        cat = cat + POP
    if key == "model-pick":
        filed = (f'<span class="as"><i style="background:{TYPE_HUE[typ]}"></i>{typ} › <span class="cat">{cat}</span></span>'
                 if typ else '<span class="as"></span>')
        st = '<span class="st wait">Filing…</span>' if state == "proc" else '<span class="st">Filed</span>'
        return f'<div class="{cls}"><span class="tm">{tm}</span><span class="t">{title}</span>{filed}<span class="v">{val}</span>{st}</div>'
    if state == "proc":
        lead = '<span class="lead">Filing…</span>'
    elif key == "canon":
        lead = f'<i class="dot" style="background:{TYPE_HUE[typ]}"></i>'
    else:
        lead = f'<span class="lead">{typ}</span>'
    cat_html = f'<span class="cat">{cat}</span>' if cat else ""
    if key == "canon":
        body = f'{lead}<span class="t">{title}</span>{cat_html}'
    elif key == "challenger-jcard":
        body = f'<span class="t">{title}</span>{lead}{cat_html}'
    else:
        body = f'{lead}{cat_html}<span class="t">{title}</span>'
    return f'<div class="{cls}">{body}<span class="v">{val}</span><span class="tm">{tm}</span></div>'


def review(key, title, body, question, typ, cat):
    seal = '<span class="seal none">?</span>' if key == "challenger-plate" else ""
    return (f'<div class="rv">{seal}<div><span class="t"><strong>{title}</strong> — {body}</span><p>{question}</p>'
            f'<div class="acts"><span class="btn">File as {typ} › {cat}</span><span class="btn alt">Something else…</span>'
            f'<a>Leave unfiled</a></div></div></div>')


def result(key):
    seal = '<span class="seal">FILED<br>BY AI</span>' if key == "challenger-plate" else ""
    if key == "model-pick":
        filing = f'<span class="as"><i style="background:{TYPE_HUE["Expense"]}"></i><strong>Expense › Food</strong></span><span>$4.00 · Today</span>'
    elif key == "canon":
        filing = '<strong>Expense</strong> <span class="cat">Food</span> $4.00 · Today'
    else:
        filing = '<span class="lead">Expense</span> <span class="cat">Food</span> · <span class="v">$4.00</span> · Today'
    return (f'<div class="result">{seal}<q>I spent four dollars on a sandwich</q> → {filing}'
            f'<span class="acts"><a>Change</a><a>Undo</a></span></div>')


def page(key, theme):
    nav = "".join((f"<small>{g}</small>" if g else "<small>&nbsp;</small>" if i else "")
                  + "".join(f'<a class="{"on" if n == "Home" else ""}">{n}</a>' for n in items)
                  for i, (g, items) in enumerate(NAV))
    log = "".join(f'<div class="h">{day}</div><div>' + "".join(row(key, *r) for r in rows) + "</div>" for day, rows in LOG)
    todo = "".join(f'<div class="ck"><i></i><span class="t">{t}</span><span class="m">{d}</span><span class="m">{p}</span></div>' for t, d, p in TODO)
    tobuy = "".join(f'<div class="ck"><i></i><span class="t">{t}</span><span class="m">{l}</span></div>' for t, l in TOBUY)
    font = (f'<link href="https://fonts.googleapis.com/css2?family={theme["fonts"]}&display=swap" rel="stylesheet">\n'
            if theme["fonts"] else "")
    x = " x" if key == "challenger-plate" else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Capture home — {key}</title>
{font}<style>
{BASE}
{theme["css"]}
</style></head>
<body>
<header class="host"><span>Host app</span><span style="margin-left:auto">host bar (unchanged)</span></header>
<nav class="apps"><i></i><i class="on"></i><i></i><i></i><i></i></nav>
<nav class="rail"><h1>Capture</h1>{nav}</nav>
<main>
<div class="band">
<div class="cap{x}"><span class="ph">Capture something, or ask…</span><kbd>⌘K</kbd><span class="btn alt">Voice</span><span class="btn alt">Photo</span><span class="btn go">Add</span></div>
{result(key)}
</div>
<div class="cols">
<section>
<div class="h alert">Needs you<b>2</b></div>
{"".join(review(key, *r) for r in REVIEW)}
{log}
</section>
<section>
<div class="h">To do<b>3</b></div><div>{todo}</div>
<div class="h">To buy<b>4</b></div><div>{tobuy}</div>
</section>
</div>
</main>
</body></html>
"""


OUT.mkdir(parents=True, exist_ok=True)
for key, theme in THEMES.items():
    html = page(key, theme)
    (OUT / f"{key}.html").write_text(html, encoding="utf-8")
    print(key, len(html.splitlines()), "lines")
