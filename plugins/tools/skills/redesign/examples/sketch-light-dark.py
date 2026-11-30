"""Example for the redesign skill: one layout drawn in several visual directions, in light and dark.

    python3 sketch-light-dark.py <out dir> light
    python3 sketch-light-dark.py <out dir> dark

Writes one static first-viewport HTML file (1440x900) per direction for the mode given. The markup and BASE css
are shared and read only CSS variables; each entry in THEMES has a `light` and a `dark` token set plus its own
signature CSS, so the cards differ in look and nothing else and every direction has a dark version.

This copy draws a list app's board view (sidebar, view tabs, three columns, an open menu and a toast) with
#013333 kept in every direction. To reuse it, replace LISTS, COLS, the markup in page() and card(), and the THEMES.
Then run gallery.mjs over the two output folders to get the light and dark images side by side.
"""
import sys
from pathlib import Path

OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
MODE = sys.argv[2] if len(sys.argv) > 2 else "light"

LISTS = [("Expenses", "exp", False), ("Groceries", "shop", True), ("Home", "task", True), ("Journal", "jnl", False), ("Reading", "item", False)]
COLS = [
    ("To do", "todo", [
        ("Call the insurance about the car", "Tomorrow", "high", ["car"], "S", "soon"),
        ("Book dentist for Mia", "Thu 4 Dec", "normal", [], "", ""),
        ("Renew passport", "Thu 11 Dec", "high", ["paperwork"], "", ""),
        ("Buy a bike lock", "", "", [], "", "prop"),
    ]),
    ("Doing", "doing", [
        ("Sort the tax receipts", "Fri 19 Dec", "normal", ["paperwork"], "M", ""),
        ("Fix the garden tap", "", "low", ["house"], "S", ""),
    ]),
    ("Done", "done", [
        ("Order birthday cake", "27 Nov", "", ["birthday"], "M", "done"),
        ("Oil check", "23 Nov", "", ["car"], "S", "done"),
    ]),
]

BASE = """*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1440px;height:900px;overflow:hidden}
body{display:grid;grid-template-columns:250px 1fr;font:var(--size,15px)/1.45 var(--font);color:var(--ink);background:var(--bg)}
.side{display:flex;flex-direction:column;padding:16px 10px;gap:2px;background:var(--side-bg);color:var(--side-ink)}
.brand{font:700 18px var(--head);padding:2px 8px 12px;display:flex;align-items:center;gap:8px}
.search{margin:0 4px 12px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;opacity:.75;font-size:14px}
.grp{font-size:11px;text-transform:uppercase;letter-spacing:.08em;padding:14px 8px 4px;opacity:.65}
.nav{display:flex;align-items:center;gap:8px;padding:6px 8px;border-radius:6px}
.dot{width:9px;height:9px;border-radius:50%;background:var(--c);flex:none}
.badge{margin-left:auto;font-size:12px;padding:0 7px;border-radius:99px;background:var(--accent);color:var(--accent-ink)}
.sh{margin-left:auto;font-size:12px;opacity:.6}
.foot{margin-top:auto;display:flex;gap:14px;padding:12px 8px 0;border-top:1px solid var(--line);font-size:13px;opacity:.8}
main{padding:22px 28px;display:flex;flex-direction:column;gap:12px;min-width:0;position:relative}
.head{display:flex;align-items:center;gap:14px}
.head h1{font:700 30px/1.1 var(--head)}
.who{display:flex;align-items:center;gap:6px;font-size:13px;color:var(--muted)}
.av{width:24px;height:24px;border-radius:50%;display:inline-grid;place-items:center;font:700 11px var(--font);background:var(--av,#cde);color:var(--av-ink,#123);flex:none}
.av.S{--av:var(--p1);--av-ink:var(--p1-ink)}.av.M{--av:var(--p2);--av-ink:var(--p2-ink)}
.tools{margin-left:auto;display:flex;gap:8px}
.btn,.filter{padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--panel);font-size:14px;display:inline-flex;align-items:center;gap:6px}
.filter{width:180px;color:var(--muted)}.btn.pri{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.tabs{display:flex;align-items:flex-end;gap:4px;border-bottom:1px solid var(--line);position:relative}
.tab{padding:8px 12px;display:flex;align-items:center;gap:6px;color:var(--muted);font-weight:500;border-bottom:2px solid transparent;margin-bottom:-1px}
.tab.on{color:var(--ink);border-color:var(--accent)}.tab .tag{font-size:11px;padding:0 6px;border:1px solid var(--line);border-radius:99px;font-weight:400}
.ai{position:relative}.menu{position:absolute;right:0;top:calc(100% + 6px);color:var(--ink);font-weight:400;text-align:left;z-index:5;width:180px;padding:6px;background:var(--panel);border:1px solid var(--line);border-radius:10px;box-shadow:0 12px 32px #0003;font-size:14px}
.menu div{padding:7px 10px;border-radius:6px}.menu .hl{background:var(--hl)}.menu .del{color:var(--danger)}
.meta{font-size:13px;color:var(--muted)}
.board{display:flex;gap:14px;align-items:flex-start}
.col{width:288px;flex:none;padding:10px;border-radius:10px;background:var(--col-bg);display:flex;flex-direction:column;gap:8px}
.ch{display:flex;align-items:center;gap:8px;padding:2px 4px}
.ch h4{font:700 12px var(--font);text-transform:uppercase;letter-spacing:.06em}.ch .n{color:var(--muted);font-size:12px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 12px;display:flex;flex-direction:column;gap:6px}
.card .t{font-weight:600}.card .m{display:flex;align-items:center;gap:8px;font-size:12.5px;color:var(--muted);flex-wrap:wrap}
.card .m .av{margin-left:auto;width:22px;height:22px;font-size:10px}
.tg{padding:0 7px;border-radius:99px;border:1px solid var(--line)}
.pr{font-weight:600}.pr.high{color:var(--danger)}
.soon .due{color:var(--danger);font-weight:600}
.done .t{text-decoration:line-through;color:var(--muted)}
.prop{border-style:dashed}.prop .m{color:var(--muted)}.acts{display:flex;gap:6px}.acts span{font-size:12.5px;padding:3px 9px;border:1px solid var(--line);border-radius:6px}.acts .ok{background:var(--accent);color:var(--accent-ink);border-color:var(--accent)}
.add{color:var(--muted);font-size:13px;padding:4px 6px}
.toast{position:absolute;right:28px;bottom:24px;display:flex;align-items:center;gap:14px;padding:14px 16px;background:var(--panel);border:1px solid var(--line);border-radius:8px;box-shadow:0 10px 24px #0002;font-size:14px;font-weight:500}
.toast .u{color:var(--accent);font-weight:700}"""

THEMES = {
  # Assigned: 1960s kitchen enamelware.
  "assigned": dict(
    fonts="Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800&family=Figtree:wght@400;500;600;700",
    light="""--font:'Figtree',sans-serif;--head:'Bricolage Grotesque',sans-serif;--bg:#F3ECDC;--panel:#FFFCF4;--ink:#132626;--muted:#6A6658;--line:#E2D8C2;
--side-bg:#013333;--side-ink:#F3ECDC;--accent:#D2452F;--accent-ink:#FFF;--danger:#B3261E;--hl:#F6E3D6;--col-bg:#EAE1CB;
--p1:#F2C14E;--p1-ink:#3B2A00;--p2:#8CC7BC;--p2-ink:#0E3B35;--band:#D2452F""",
    dark="""--font:'Figtree',sans-serif;--head:'Bricolage Grotesque',sans-serif;--bg:#16191F;--panel:#20252E;--ink:#F1EBDD;--muted:#A49E90;--line:#323946;
--side-bg:#013333;--side-ink:#F1EBDD;--accent:#F0785F;--accent-ink:#1B0E0A;--danger:#FF8A7A;--hl:#3A2A27;--col-bg:#1B2028;
--p1:#E3B341;--p1-ink:#2A1E00;--p2:#6FB3A7;--p2-ink:#06231F;--band:#E4573F""",
    css=""".side{border-right:0}.side .search{border-color:#ffffff30;opacity:.7}.side .line,.foot{border-color:#ffffff25}
.side .nav.on{background:#F3ECDC;color:#013333;font-weight:700;border-radius:99px}.dot{width:12px;height:12px;box-shadow:0 0 0 2px #ffffff40}
.brand .lid{width:22px;height:22px;border-radius:50%;background:var(--band);box-shadow:inset 0 0 0 3px #ffffff55}
main::before{content:'';position:absolute;left:0;right:0;top:0;height:8px;background:var(--band)}
.head h1{font-size:34px;letter-spacing:-.01em}.ttype{width:30px;height:30px;border-radius:50%;background:var(--band);box-shadow:inset 0 0 0 4px #ffffff55}
.btn,.filter{border-radius:99px;border-width:1.5px}.btn.pri{font-weight:700}
.tab{font-weight:600}.tab.on{border-bottom-width:3px;border-color:var(--band)}
.col{border-radius:16px;padding:12px}.ch h4{font:800 13px var(--head);letter-spacing:.04em}
.ch .pill{width:10px;height:10px;border-radius:50%}.todo .pill{background:#9A968A}.doing .pill{background:#2F6FB0}.done-col .pill{background:#3E8E5A}
.card{border-radius:12px;border-width:1.5px;box-shadow:0 1px 0 var(--line)}.tg{border-radius:99px;background:var(--col-bg);border:0;padding:1px 8px}
.pr.high{background:var(--danger);color:#fff;padding:0 7px;border-radius:99px}.prop{border-width:1.5px;border-color:var(--muted)}
.soon{box-shadow:inset 4px 0 0 var(--danger)}.menu{border-radius:14px}.menu .hl{border-radius:99px}.toast{border-radius:99px;padding:12px 20px}"""),
  # Pick: library index-card catalog.
  "model-pick": dict(
    fonts="Archivo:wght@400;500;600;700&family=Courier+Prime:wght@400;700",
    light="""--font:'Archivo',sans-serif;--head:'Archivo',sans-serif;--mono:'Courier Prime',monospace;--bg:#EFE8D8;--panel:#FFFEF9;--ink:#0F2424;--muted:#6E685C;--line:#DDD3BE;
--side-bg:#E3D3AC;--side-ink:#2B2418;--accent:#013333;--accent-ink:#FFF;--danger:#B42318;--hl:#F6EDDA;--col-bg:transparent;
--p1:#C9DBEF;--p1-ink:#1D3A5C;--p2:#F1D0C9;--p2-ink:#5C1F16;--rule:#C2372D;--blue:#8FB2D6""",
    dark="""--font:'Archivo',sans-serif;--head:'Archivo',sans-serif;--mono:'Courier Prime',monospace;--bg:#1A1814;--panel:#26231E;--ink:#EEE6D5;--muted:#A39A88;--line:#3A352C;
--side-bg:#013333;--side-ink:#EEE2C4;--accent:#6FBFB8;--accent-ink:#022020;--danger:#FF8F82;--hl:#3A3226;--col-bg:transparent;
--p1:#3D5A7A;--p1-ink:#DCEBFA;--p2:#7A433A;--p2-ink:#FBE4DF;--rule:#E8665A;--blue:#4B6A8C""",
    css=""".side{border-right:1px solid var(--line);padding-right:0}.nav{border-radius:6px 0 0 6px}
.side .nav.on{background:var(--bg);font-weight:700;margin-right:-1px;box-shadow:-1px 0 0 var(--line),0 -1px 0 var(--line),0 1px 0 var(--line)}
.grp,.meta,.card .m,.ch .n,.tab .tag,.foot{font-family:var(--mono)}.grp{letter-spacing:.12em}
.head h1{font-weight:700;letter-spacing:-.01em}
.tabs{border-color:var(--ink);gap:6px}.tab{border:1px solid var(--line);border-bottom:0;border-radius:8px 8px 0 0;background:var(--side-bg);margin-bottom:0}
.tab.on{background:var(--panel);border-color:var(--ink);margin-bottom:-1px;padding-bottom:9px}
.col{padding:0;gap:10px}.ch{border-bottom:2px solid var(--ink);padding:0 2px 6px}.ch h4{font:700 13px var(--font);letter-spacing:.1em}
.card{border-radius:3px;padding:0 12px 10px;box-shadow:0 1px 2px #0000001a,0 2px 0 -1px var(--line)}
.card .t{padding:9px 0 5px;border-top:2px solid var(--rule);margin:0 -12px;padding-left:12px;padding-right:12px;border-bottom:1px solid var(--blue)}
.card .m{font-size:12.5px}.tg{border-radius:2px;border-style:dashed}.pr{font-family:var(--mono);text-transform:uppercase;font-size:11.5px}
.prop{border-style:dashed}.prop .t{border-top-style:dashed;border-top-color:var(--muted)}.done{opacity:.75}.done .t{border-top-color:var(--muted)}
.btn,.filter{border-radius:4px}.badge{border-radius:3px;font-family:var(--mono)}.menu{border-radius:4px;border-color:var(--ink)}.toast{border-radius:4px;border-top:3px solid var(--rule)}"""),
  # Challenger: mixtape J-card.
  "challenger-jcard": dict(
    fonts="Kalam:wght@700&family=Hanken+Grotesk:wght@400;500;600;700",
    light="""--font:'Hanken Grotesk',sans-serif;--head:'Kalam',cursive;--bg:#FFFFFF;--panel:#FFFFFF;--ink:#013333;--muted:#7A8584;--line:#D3E2E0;
--side-bg:#FFFFFF;--side-ink:#013333;--accent:#013333;--accent-ink:#FFF;--danger:#D7262E;--hl:#E8F3F2;--col-bg:transparent;
--p1:#FFE08A;--p1-ink:#4A3500;--p2:#C9D6FF;--p2-ink:#1B2E86;--stripe:#D7262E""",
    dark="""--font:'Hanken Grotesk',sans-serif;--head:'Kalam',cursive;--bg:#121616;--panel:#171C1C;--ink:#BFE3DF;--muted:#8A9796;--line:#273332;
--side-bg:#013333;--side-ink:#BFE3DF;--accent:#6FBFB8;--accent-ink:#022020;--danger:#FF6B6F;--hl:#1E2A29;--col-bg:transparent;
--p1:#E6C35A;--p1-ink:#2B2000;--p2:#5368C9;--p2-ink:#E8EDFF;--stripe:#E5383F""",
    css=""".side{border-left:10px solid var(--stripe);border-right:1px solid var(--line)}.brand{font:700 26px var(--head)}
.side .nav.on{font-weight:700;text-decoration:underline 2px;text-underline-offset:4px}.badge{background:var(--stripe)}
.head h1{font:700 40px/1 var(--head);text-decoration:underline 3px;text-underline-offset:6px}
.tab.on{font-weight:700}.col{padding:0 4px;gap:0}.ch{border-bottom:2px solid var(--ink);padding:0 0 6px}
.ch h4{font:700 22px/1 var(--head);text-transform:none;letter-spacing:0}.ch .n{margin-left:auto;font:600 14px var(--font);color:var(--ink)}
.card{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:10px 2px;background:none}
.card .m{color:var(--muted)}.card .m .due{order:9;margin-left:auto;font-weight:600;color:var(--ink)}.card .m .av{margin-left:0}
.tg{border:0;padding:0;text-decoration:underline 1px;text-underline-offset:3px}.pr.high{color:var(--stripe)}
.prop,.prop .t{color:var(--muted)}.prop .t{border-bottom:1.5px dashed var(--muted);align-self:flex-start;font-weight:500}
.acts .ok{background:none;color:var(--ink);border:1.5px solid var(--ink)}.add{padding:8px 2px}
.btn,.filter{border-radius:6px}.btn.pri{background:var(--ink)}.menu{border:1.5px solid var(--ink);border-radius:6px}.toast{border:1.5px solid var(--ink);border-radius:6px}"""),
  # Challenger: Japanese high-density web.
  "challenger-dense": dict(
    fonts="Noto+Sans:wght@400;500;700",
    light="""--font:'Noto Sans',sans-serif;--head:'Noto Sans',sans-serif;--size:13px;--bg:#FFFFFF;--panel:#FFFFFF;--ink:#111418;--muted:#5D6570;--line:#D3D8DF;
--teal:#013333;--side-bg:#F3F5F8;--side-ink:#111418;--accent:#E60012;--accent-ink:#FFF;--danger:#E60012;--hl:#FFF0F0;--col-bg:#F3F5F8;
--p1:#FFD9A8;--p1-ink:#5A2E00;--p2:#BFE3D0;--p2-ink:#0D4027""",
    dark="""--font:'Noto Sans',sans-serif;--head:'Noto Sans',sans-serif;--size:13px;--bg:#121418;--panel:#1A1D22;--ink:#E9ECF0;--muted:#98A0AB;--line:#2E333B;
--teal:#013333;--side-bg:#16191E;--side-ink:#E9ECF0;--accent:#FF3B4A;--accent-ink:#FFF;--danger:#FF5A66;--hl:#3A1C20;--col-bg:#16191E;
--p1:#7A5420;--p1-ink:#FFE6C4;--p2:#2D6A4C;--p2-ink:#D6F5E5""",
    css="""body{grid-template-columns:210px 1fr}.side{padding:10px 6px;border-right:1px solid var(--line)}.brand{background:var(--teal);color:#fff;margin:-10px -6px 8px;padding:10px 12px}.brand{font-size:15px;padding:2px 6px 8px}
.search{border-radius:2px;padding:5px 8px;font-size:12px;margin-bottom:6px}.grp{background:var(--panel);border-left:3px solid var(--accent);padding:3px 6px;margin-top:8px;font-weight:700;opacity:1;letter-spacing:.04em}
.nav{padding:3px 6px;border-radius:0;border-bottom:1px dotted var(--line)}.side .nav.on{background:var(--hl);font-weight:700;box-shadow:inset 3px 0 0 var(--accent)}.badge{border-radius:2px}
main{padding:12px 16px;gap:8px}.head h1{font-size:20px}.btn,.filter{border-radius:2px;padding:4px 9px;font-size:12px}.filter{width:150px}
.tabs{border-bottom:2px solid var(--accent);gap:2px}.tab{background:var(--side-bg);border:1px solid var(--line);border-bottom:0;padding:4px 10px;font-size:12px;margin:0}
.tab.on{background:var(--accent);color:#fff;border-color:var(--accent)}.tab.on .tag{border-color:#fff8;color:#fff}
.board{gap:8px}.col{width:300px;border:1px solid var(--line);border-radius:0;padding:0;gap:0;background:var(--panel)}
.ch{background:var(--teal);color:#fff;padding:4px 8px}.ch .n{color:#fff;opacity:.9;margin-left:auto}.ch h4{font-size:12px}
.card{border:0;border-bottom:1px solid var(--line);border-radius:0;padding:6px 8px;gap:2px}.card .t{font-weight:500}.card .m{font-size:11.5px;gap:5px}
.tg{border-radius:2px;background:var(--side-bg);padding:0 4px;border:0}.pr.high{background:var(--accent);color:#fff;padding:0 4px;border-radius:2px;font-size:10.5px}
.soon .due{background:#FFE14D;color:#111;padding:0 4px;font-weight:700}.prop{background:repeating-linear-gradient(-45deg,transparent 0 6px,var(--hl) 6px 12px)}
.acts span{border-radius:2px;padding:1px 7px}.add{padding:5px 8px;font-size:12px}.menu{border-radius:0;border-top:3px solid var(--accent)}.toast{border-radius:0;border-left:4px solid var(--accent)}"""),
  # Canon: the category standard.
  "canon": dict(
    fonts="Inter:wght@400;500;600;700",
    light="""--font:'Inter',sans-serif;--head:'Inter',sans-serif;--size:14px;--bg:#FFFFFF;--panel:#FFFFFF;--ink:#111827;--muted:#6B7280;--line:#E5E7EB;
--side-bg:#F9FAFB;--side-ink:#111827;--accent:#013333;--accent-ink:#FFF;--danger:#DC2626;--hl:#E3F0EF;--col-bg:#F3F4F6;
--p1:#DBEAFE;--p1-ink:#1E40AF;--p2:#FCE7F3;--p2-ink:#9D174D""",
    dark="""--font:'Inter',sans-serif;--head:'Inter',sans-serif;--size:14px;--bg:#0B0F17;--panel:#151A23;--ink:#F3F4F6;--muted:#9CA3AF;--line:#262C38;
--side-bg:#10141C;--side-ink:#E5E7EB;--accent:#6FBFB8;--accent-ink:#022020;--danger:#F87171;--hl:#0F2B2A;--col-bg:#10141C;
--p1:#1E3A8A;--p1-ink:#DBEAFE;--p2:#831843;--p2-ink:#FCE7F3""",
    css=""".side{border-right:1px solid var(--line)}.side .nav.on{background:var(--hl);color:var(--accent);font-weight:600}
.head h1{font-size:24px;font-weight:600}.card{border-radius:10px;box-shadow:0 1px 2px #0000000d}.tg{background:var(--col-bg);border:0;color:var(--muted)}
.pr.high{background:#FEE2E2;color:#B91C1C;padding:0 7px;border-radius:99px;font-size:12px}.col{border-radius:12px}.ch h4{text-transform:none;letter-spacing:0;font-size:13.5px}"""),
}

TYPE_C = {"exp": "#2E7D74", "shop": "#E0A526", "task": "#D2452F", "jnl": "#2F5DA8", "item": "#8A5BB0"}


def card(t, due, pri, tags, who, state):
    if state == "prop":
        return ('<div class="card prop"><div class="t">' + t + '</div><div class="m">Suggested by the assistant from a voice note</div>'
                '<div class="acts"><span class="ok">Keep</span><span>Discard</span></div></div>')
    m = []
    if due: m.append(f'<span class="due">{due}</span>')
    if pri and pri != "normal": m.append(f'<span class="pr {pri}">{pri.capitalize()}</span>')
    m += [f'<span class="tg">{g}</span>' for g in tags]
    if who: m.append(f'<span class="av {who}">{who}</span>')
    return f'<div class="card {state}"><div class="t">{t}</div><div class="m">{"".join(m)}</div></div>'


def page(key, th):
    nav = "".join(
        f'<div class="nav{" on" if n == "Home" else ""}"><i class="dot" style="--c:{TYPE_C[k]}"></i>{n}{"<span class=sh>shared</span>" if sh else ""}</div>'
        for n, k, sh in LISTS)
    cols = "".join(
        f'<div class="col {cid}{"-col" if cid == "done" else ""}"><div class="ch"><i class="pill"></i><h4>{name}</h4><span class="n">{len(cards)}</span></div>'
        + "".join(card(*c) for c in cards) + '<div class="add">+ Add card</div></div>'
        for name, cid, cards in COLS)
    tokens = th[MODE]
    fonts = f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={th["fonts"]}&display=swap">' if th["fonts"] else ""
    return f"""<!doctype html><html><head><meta charset="utf-8">{fonts}
<style>:root{{{tokens}}}
{BASE}
{th['css']}</style></head><body>
<aside class="side"><div class="brand"><i class="lid"></i>Lists</div><div class="search">Search everything…</div>
<div class="nav">Inbox<span class="badge">2</span></div><div class="nav">Recent actions</div>
<div class="grp">Views</div><div class="nav">Due this week</div>
<div class="grp">Lists</div>{nav}<div class="nav add" style="opacity:.7">+ New list</div>
<div class="foot"><span>All saved</span><span>Settings</span><span>Lock</span></div></aside>
<main><div class="head"><i class="ttype"></i><h1>Home</h1><span class="who"><span class="av M">M</span><span class="av S">S</span>Shared with Sam</span>
<div class="tools"><span class="filter">Filter…</span><span class="btn ai">✦ AI ▾<div class="menu"><div>◉ Picture</div><div class="hl">● Voice note</div><div>T Text</div></div></span><span class="btn">⚙</span></div></div>
<div class="tabs"><div class="tab on">▦ Board <span class="tag">default</span> ▾</div><div class="tab">☰ Due soon</div><div class="tab">+ Add view</div>
</div>
<div class="meta">8 items · 2 assigned to Sam</div>
<div class="board">{cols}</div>
<div class="toast">Moved “Sort the tax receipts” to Doing <span class="u">Undo</span> <span>✕</span></div>
</main></body></html>"""


for key, th in THEMES.items():
    (OUT / f"{key}.html").write_text(page(key, th))
    print("wrote", key, MODE)
