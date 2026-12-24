#!/usr/bin/env python3
"""Rialo Record V2 static page generator.
Reads rr.json (dumped from the live page via dump.py) and writes
p/<slug>/, u/<slug>/, new/, fix/, badge/, feed.xml, sitemap.xml, robots.txt
into the site folder. OG images are rendered separately by og.py."""
import json, re, os, html, shutil, datetime, sys

SITE = os.environ.get("RR_SITE", "https://rialo-record.netlify.app")
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/site"
D = json.load(open("/home/claude/rr.json"))
ST = {}
m = re.search(r"window\.STATUS=(\{.*\});", open(f"{ROOT}/status.js").read())
if m: ST = json.loads(m.group(1))
STU, STD = ST.get("u", {}), ST.get("checked", "")

FLG = {"CIS":"cis","India":"in","Vietnam":"vn","China":"cn","Turkey":"tr","Bangladesh":"bd","Indonesia":"id","Africa":"af","South Korea":"kr","Pakistan":"pk","Arabic":"arab","Thailand":"th","Portuguese":"pt","Ukraine":"ua","General":"globe"}
FEAT = {"REX":r"\bREX\b|confidential comput","Reactive transactions":r"reactive|\bworkflow|native trigger|event[- ]driven|self[- ]executing|automatic(ally)? (settle|pay|trigger)","Native oracle and web calls":r"native oracle|oracle[- ]free|no oracle|web pull|native http|http call|Rialo Edge|real[- ]world data (built in|native)|without (an )?oracle","Latch":r"\bLatch\b","Stake for service":r"stake for service","Rialo Account":r"rialo account"}
FEAT_CS = {"Latch"}
e = lambda x: html.escape(str(x or ""), quote=True)
SL = lambda n: re.sub(r"[^a-z0-9]+", "-", n.lower()).strip("-")
def uslug(k):
    s = re.sub(r"[^a-z0-9_.]", "", str(k).lower()).strip(".")
    return s or "member"
def fmt(d, short=False):
    if not d: return ""
    t = datetime.date.fromisoformat(d)
    return f"{t.day} {t.strftime('%b')}" if short else f"{t.day} {t.strftime('%B %Y')}"

P = D["P"]
cnt = {}
for p in P: cnt[SL(p["n"])] = cnt.get(SL(p["n"]), 0) + 1
for p in P:
    p["slug"] = SL(p["n"]) + (f"-{p['d']}" if cnt[SL(p["n"])] > 1 else "")
    if not p.get("l"):
        o = next((x for x in P if x["n"] == p["n"] and x.get("l")), None)
        if o: p["l"] = o["l"]
    p["st"] = (STU.get(p["l"], "live") if p.get("l") else "")
    D_ = p.get("desc") or {}
    txt = " ".join([p["s"]] + (p.get("q") or []) + (p.get("r") or []) + [D_.get("a", "")] + (D_.get("f") or []))
    p["feat"] = list(dict.fromkeys((p.get("r") or []) + [k for k, rx in FEAT.items() if re.search(rx, txt, 0 if k in FEAT_CS else re.I)]))
    p["app"] = re.sub(r"v\d$", "", re.sub(r"\s+", "", p["n"].lower()))
APP = {}
for p in P: APP.setdefault(p["app"], []).append(p)
for L in APP.values(): L.sort(key=lambda x: x["d"])
byd = sorted(P, key=lambda p: (p["d"], -p["ix"]), reverse=True)

# people: spotlight / quiz members plus builders (by X handle)
PEO = {}
for x in D["people"]:
    if not x["k"]: continue
    PEO[x["k"]] = {**x, "proj": [], "xh": None}
for p in P:
    for h in p.get("x") or []:
        k = h.lower()
        if k not in PEO:
            PEO[k] = {"k": k, "n": h, "w": 0, "q": 0, "reg": None, "tier": ["m", "Builder"], "since": None, "rank": None, "walls": [], "quiz": [], "pc": None, "proj": [], "xh": h}
        PEO[k]["xh"] = h
        PEO[k]["proj"].append(p)
slugs = {}
for k, x in PEO.items():
    s = uslug(k)
    while s in slugs: s += "_"
    slugs[s] = k; x["slug"] = s
for x in PEO.values():
    if x["proj"] and x["tier"][1] == "Member": x["tier"] = ["m", "Builder"]
WALL = {w["ix"]: w for w in D["walls"]}

LOGO = '<svg width="22" height="24" viewBox="0 0 226 246" fill="currentColor" aria-hidden="true"><path d="M144 243C139 241 133 237 130 232L128 228L127 197L126 166L124 161C122 158 119 154 117 153C110 147 109 147 65 147C19 147 18 147 11 141C-2 130 0 110 16 101C18 100 24 99 63 99C106 99 108 98 112 96C132 87 131 59 110 53C107 52 99 51 88 51C71 50 69 50 64 47C45 38 48 10 68 3C76 1 154 2 159 4C169 9 174 15 175 26C177 42 184 49 200 51C209 52 214 55 218 60C227 70 225 85 215 93C209 98 205 99 174 99C145 99 142 99 136 104C125 112 124 130 134 140C139 144 142 146 151 147C164 149 169 153 173 162C176 168 176 220 173 228C170 239 156 246 144 243Z"/></svg>'
XI = '<svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 2H22l-6.8 7.8L23 22h-6.2l-4.8-6.3L6.4 22H3.3l7.3-8.3L1 2h6.3l4.4 5.8zm-1.1 18h1.7L6.3 3.9H4.5z"/></svg>'
STL = {"live": ("Live", "st-live"), "paused": ("Paused", "st-paused"), "down": ("Offline", "st-down")}

def page(path, title, desc, body, og=None, extra_head="", canon=None):
    url = f"{SITE}{canon or path}"
    ogi = og or f"{SITE}/og.jpg?v=3"
    ow, oh = ("1200", "630") if og else ("1600", "900")
    doc = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{e(url)}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(url)}">
<meta property="og:image" content="{e(ogi)}"><meta property="og:image:width" content="{ow}"><meta property="og:image:height" content="{oh}"><meta property="og:type" content="website"><meta property="og:site_name" content="Rialo Record">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{e(ogi)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="alternate" type="application/rss+xml" title="Rialo Record" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/sub.css?v=2"><script>try{{var t=localStorage.getItem("rr-theme");if(t)document.documentElement.dataset.theme=t}}catch(_){{}}</script>{extra_head}
<script src="/analytics.js" defer></script></head><body>
<header class="top"><a class="brand" href="/">{LOGO}<b>Rialo Record</b></a><nav><a href="/#builds">Builds</a><a href="/#spotlight">Spotlight</a><a href="/#quiz">Quiz</a><a href="/new/">New</a></nav></header>
<main class="wrap">{body}</main>
<footer class="foot"><p>Rialo Record is a fan made archive of the Rialo community by <a href="https://x.com/ekinoks_26">ecamli</a>. Not an official Rialo site.</p><p><a href="/">Home</a> · <a href="/new/">What is new</a> · <a href="/feed.xml">RSS</a> · <a href="/fix/">Suggest a fix</a></p></footer>
</body></html>"""
    out = f"{ROOT}{path}index.html"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write(doc)

def vis(p):
    if p.get("shot"):
        return f'<div class="vis"><div class="bar"><i></i><i></i><i></i><span>{e(re.sub(r"^https?://", "", p.get("l") or "").split("/")[0])}</span></div><img src="/shots/{e(p["shot"])}.webp" alt="{e(p["n"])} website" width="960" height="600"></div>'
    return f'<div class="vis cover"><span>{"Shark Tank pitch" if p["ev"] == "Shark Tank" else "Builder Hub demo"}</span><b>{e(p["n"])}</b><span>{e(" · ".join(p["t"]))}</span></div>'

def recaps(p):
    t0 = datetime.date.fromisoformat(p["d"])
    L = [(d, u) for d, u in D["recap"] if 0 <= (datetime.date.fromisoformat(d) - t0).days <= 3]
    if not L: return ""
    seen = {}; out = []
    for d, u in L:
        h = u.split("/")[0]; lab = "X post" if h == "i" else "@" + h
        seen[lab] = seen.get(lab, 0) + 1
        out.append(f'<a href="https://x.com/{e(u)}" target="_blank" rel="noopener">{e(lab)}{" (" + str(seen[lab]) + ")" if seen[lab] > 1 else ""}</a>')
    return '<h2>Community recaps on X</h2><div class="chips">' + "".join(out) + "</div>"

def pcard(p):
    st = p["st"]
    return f'<a class="pc" href="/p/{p["slug"]}/"><span class="pcv">{vis(p)}</span><span class="pcb"><b>{e(p["n"])}</b><small>{e(p["ev"])} · {fmt(p["d"], True)}{" · " + STL[st][0] if st and st != "live" else ""}</small><span>{e(p["s"])}</span></span></a>'

# ---------- project pages
for i, p in enumerate(byd):
    D_ = p.get("desc") or {}
    st = p["st"]
    hist = APP[p["app"]]
    histh = ""
    if len(hist) > 1:
        histh = '<h2>Pitch history</h2><ol class="hist">' + "".join(
            (f'<li class="cur"><b>{fmt(h["d"])}</b> {e(h["ev"])} (this page)</li>' if h is p else f'<li><a href="/p/{h["slug"]}/"><b>{fmt(h["d"])}</b> {e(h["ev"])}</a></li>') for h in hist) + "</ol>"
    built = ""
    if p.get("x"):
        built = '<h2>Built by</h2><div class="chips">' + "".join(
            f'<a href="/u/{PEO[h.lower()]["slug"]}/">@{e(h)}</a><a class="xl" href="https://x.com/{e(h)}" target="_blank" rel="noopener" aria-label="@{e(h)} on X">{XI}</a>' for h in p["x"]) + "</div>"
    prev_ = byd[i + 1] if i + 1 < len(byd) else None
    next_ = byd[i - 1] if i > 0 else None
    body = f"""<article class="proj">
<p class="kick">{e(p['ev'])} · {fmt(p['d'])}</p><h1>{e(p['n'])}</h1>
{f'<p class="stline"><span class="tag {STL[st][1]}">{STL[st][0]}</span>{"Link checked " + fmt(STD) if STD else ""}</p>' if st else ""}
<div class="hero">{vis(p)}</div>
<div class="tags">{"".join(f'<span class="tag">{e(t)}</span>' for t in p['t'])}</div>
<p class="lead">{e(p['s'])}</p>
{f'<p>{e(D_.get("a"))}</p>' if D_.get("a") else ""}
{('<h2>What it does</h2><ul class="feat">' + "".join(f"<li>{e(x)}</li>" for x in D_["f"]) + "</ul>") if D_.get("f") else ""}
{('<h2>Rialo features mentioned</h2><div class="chips plain">' + "".join(f"<span>{e(x)}</span>" for x in p["feat"]) + "</div>") if p["feat"] else ""}
{('<h2>From the Q&amp;A</h2><ul class="qa">' + "".join(f"<li>{e(x)}</li>" for x in p["q"]) + "</ul>") if p.get("q") else ""}
{built}{histh}{recaps(p)}
<div class="ctas">{f'<a class="btn pri" href="{e(p["l"])}" target="_blank" rel="noopener">Visit {e(re.sub(r"^https?://", "", p["l"]).split("/")[0])} →</a>' if p.get("l") else ""}<button class="btn" data-copy="{SITE}/p/{p['slug']}/">Copy link</button><a class="btn" target="_blank" rel="noopener" href="https://x.com/intent/post?text={e(html.escape(p['n']) and __import__('urllib.parse').parse.quote(p['n'] + ' on Rialo Record'))}&amp;url={__import__('urllib.parse').parse.quote(SITE + '/p/' + p['slug'] + '/')}">Share on X</a></div>
<p class="fixl">Is this your project, or is something wrong? <a href="/fix/?p={p['slug']}">Suggest a fix</a> · <a href="/badge/?p={p['slug']}">Get the Featured badge</a></p>
<nav class="pn">{f'<a href="/p/{prev_["slug"]}/"><small>Older</small>{e(prev_["n"])}</a>' if prev_ else "<span></span>"}{f'<a class="r" href="/p/{next_["slug"]}/"><small>Newer</small>{e(next_["n"])}</a>' if next_ else "<span></span>"}</nav>
</article><script src="/sub.js" defer></script>"""
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": p["n"], "description": p["s"], "datePublished": p["d"], "url": f"{SITE}/p/{p['slug']}/"}
    if p.get("l"): ld["sameAs"] = p["l"]
    if p.get("x"): ld["author"] = [{"@type": "Person", "name": "@" + h, "url": f"https://x.com/{h}"} for h in p["x"]]
    page(f"/p/{p['slug']}/", f"{p['n']} · {p['ev']} {fmt(p['d'], True)} · Rialo Record", p["s"], body,
         og=f"{SITE}/p/{p['slug']}/og.jpg",
         extra_head='<script type="application/ld+json">' + json.dumps(ld).replace("</", "<\\/") + "</script>")

# ---------- people pages
def flag_of(x):
    if x.get("pc"): return f'<img class="flag" src="/flags/{x["pc"][1]}.svg" alt="">', x["pc"][0]
    r = x.get("reg")
    if r and r in FLG: return f'<img class="flag" src="/flags/{FLG[r]}.svg" alt="">', r
    return "", ""
for k, x in PEO.items():
    fl, lab = flag_of(x)
    wins = sum(1 for q in x["quiz"] if q["rk"] == 1)
    W = sorted(x["walls"], key=lambda w: w.get("d") or "", reverse=True)
    wl = ""
    if W:
        items = []
        for w in W:
            ww = WALL.get(w["ix"]) or {}
            if ww.get("i"):
                items.append(f'<a class="wt" href="/img/w{int(ww["i"]):02d}.webp" target="_blank" rel="noopener"><img loading="lazy" src="/img/t/w{int(ww["i"]):02d}.webp" alt="Members of the week, {fmt(w.get("d"))}"><span><b>{fmt(w.get("d")) if w.get("d") else "Before March 2026"}</b>{e(w["reg"])}</span></a>')
            else:
                items.append(f'<div class="wt none"><span><b>{fmt(w.get("d")) if w.get("d") else "Before March 2026"}</b>{e(w["reg"])}</span></div>')
        wl = "<h2>Spotlight walls</h2><div class=\"wts\">" + "".join(items) + "</div>"
    ql = ""
    if x["quiz"]:
        ql = "<h2>Quizcord finals</h2><ul class=\"ql\">" + "".join(f'<li><b>{"Won" if q["rk"] == 1 else "#" + str(q["rk"])}</b><span>{fmt(q["d"])}</span><em>{q["sc"]:,}</em></li>' for q in sorted(x["quiz"], key=lambda q: q["d"], reverse=True)) + "</ul>"
    pl = ("<h2>Projects</h2><div class=\"pcs\">" + "".join(pcard(p) for p in sorted(x["proj"], key=lambda p: p["d"], reverse=True)) + "</div>") if x["proj"] else ""
    stats = [(x["w"], "Spotlight walls"), (x["q"], "Quiz top 10"), (wins, "Quiz wins")]
    if x["proj"]: stats.insert(0, (len(x["proj"]), "Projects"))
    since = x.get("since") or (min(p["d"] for p in x["proj"]) if x["proj"] else None)
    xa = f'<a class="btn" href="https://x.com/{e(x["xh"])}" target="_blank" rel="noopener">{XI} @{e(x["xh"])} on X</a>' if x.get("xh") else ""
    card = f'<a class="btn" href="/#m={e(k)}">Open member card</a>' if (x["w"] or x["q"]) else ""
    body = f"""<section class="prof">
<div class="ph"><span class="av" style="--h:{sum(ord(c) * 7 for c in x['n']) % 360}">{e((re.sub(r'[^A-Za-z0-9]', '', x['n'])[:1] or '?').upper())}</span><div>
<p class="kick">{e(x['tier'][1])}{f" · No. {x['rank']}" if x.get('rank') else ""}</p><h1>{e(x['n'])}</h1>
<p class="reg">{fl}{e(lab)}{(" · since " + fmt(since)) if since else ""}</p></div></div>
<div class="stats">{"".join(f'<div><b>{n}</b><span>{l}</span></div>' for n, l in stats)}</div>
<div class="ctas">{card}{xa}<button class="btn" data-copy="{SITE}/u/{x['slug']}/">Copy profile link</button></div>
{pl}{wl}{ql}
</section><script src="/sub.js" defer></script>"""
    bits = []
    if x["proj"]: bits.append(f"{len(x['proj'])} project{'s' if len(x['proj']) > 1 else ''}")
    if x["w"]: bits.append(f"{x['w']} Spotlight wall{'s' if x['w'] > 1 else ''}")
    if x["q"]: bits.append(f"{x['q']} quiz top 10")
    desc = f"{x['n']} on Rialo Record: " + ", ".join(bits) + "."
    page(f"/u/{x['slug']}/", f"{x['n']} · Rialo Record", desc, body, og=f"{SITE}/u/{x['slug']}/og.jpg")

# ---------- what is new (by week)
EV = []
ses = {}
for p in P: ses.setdefault((p["d"], p["ev"]), []).append(p)
for (d, ev), L in ses.items(): EV.append({"d": d, "k": "B" if ev == "Builder Hub" else "S", "t": f"{ev}: " + ", ".join(p["n"] for p in L), "u": f"/p/{L[0]['slug']}/", "L": L})
for w in D["walls"]:
    if w.get("i") and w.get("d"): EV.append({"d": w["d"], "k": "W", "t": "Members of the week wall", "u": f"/img/w{int(w['i']):02d}.webp", "img": f"/img/t/w{int(w['i']):02d}.webp"})
for q in D["quiz"]:
    t = q["top"][0]
    EV.append({"d": q["d"], "k": "Q", "t": f"Quiz final won by {t['nm']} with {t['sc']:,}", "u": "/#quiz"})
EV.sort(key=lambda x: x["d"], reverse=True)
def wk(d):
    t = datetime.date.fromisoformat(d); s = t - datetime.timedelta(days=t.weekday()); return s.isoformat()
weeks = {}
for x in EV: weeks.setdefault(wk(x["d"]), []).append(x)
KN = {"B": "Builder Hub", "S": "Shark Tank", "W": "Spotlight", "Q": "Quiz"}
blocks = []
for i, (ws, L) in enumerate(sorted(weeks.items(), reverse=True)[:12]):
    s = datetime.date.fromisoformat(ws); en = s + datetime.timedelta(days=6)
    rows = []
    for x in L:
        if x["k"] in "BS":
            rows.append(f'<li class="k{x["k"]}"><span class="kb">{KN[x["k"]]}</span><b>{fmt(x["d"], True)}</b><div class="pcs sm">' + "".join(pcard(p) for p in x["L"]) + "</div></li>")
        elif x["k"] == "W":
            rows.append(f'<li class="kW"><span class="kb">Spotlight</span><b>{fmt(x["d"], True)}</b><a class="wt one" href="{x["u"]}" target="_blank" rel="noopener"><img loading="lazy" src="{x["img"]}" alt="Members of the week wall"><span><b>Members of the week</b>15 regional winners</span></a></li>')
        else:
            rows.append(f'<li class="kQ"><span class="kb">Quiz</span><b>{fmt(x["d"], True)}</b><a href="{x["u"]}">{e(x["t"])}</a></li>')
    blocks.append(f'<section class="week"><h2>{"This week" if i == 0 else "Week of " + fmt(ws, True)}<small>{fmt(ws, True)} to {fmt(en.isoformat(), True)}</small></h2><ul class="evl">{"".join(rows)}</ul></section>')
page("/new/", "What is new on Rialo Record", "Every update to Rialo Record, week by week: new Builder Hub and Shark Tank projects, Spotlight walls and Quizcord finals.",
     '<p class="kick">Updates</p><h1>What is new</h1><p class="lead">Every addition to the record, week by week. Follow along with the <a href="/feed.xml">RSS feed</a>.</p>' + "".join(blocks))

# ---------- RSS
items = []
for x in EV[:40]:
    link = SITE + x["u"] if x["u"].startswith("/") and not x["u"].startswith("/#") else SITE + "/" + x["u"].lstrip("/")
    d = datetime.datetime.fromisoformat(x["d"] + "T12:00:00+00:00")
    desc = "; ".join(f'{p["n"]}: {p["s"]}' for p in x.get("L", [])) or x["t"]
    items.append(f"<item><title>{e(x['t'])}</title><link>{e(link)}</link><guid isPermaLink=\"false\">{e(x['k'] + x['d'] + x['t'])}</guid><pubDate>{d.strftime('%a, %d %b %Y %H:%M:%S +0000')}</pubDate><description>{e(desc)}</description></item>")
open(f"{ROOT}/feed.xml", "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>Rialo Record</title><link>{SITE}/</link><description>New projects, Spotlight walls and Quizcord finals from the Rialo community.</description><language>en</language>{"".join(items)}</channel></rss>\n')

# ---------- fix form (Netlify Forms)
opts = "".join(f'<option value="{p["slug"]}">{e(p["n"])} ({fmt(p["d"], True)})</option>' for p in byd)
page("/fix/", "Suggest a fix · Rialo Record", "Spotted something wrong on Rialo Record, or is this your project? Send a correction.",
     f"""<p class="kick">Corrections</p><h1>Suggest a fix</h1><p class="lead">Wrong link, missing builder, a new demo URL or a better description? Send it here. Every message is read before the next update.</p>
<form class="fx" name="correction" method="POST" action="/fix/thanks/" data-netlify="true" netlify-honeypot="company">
<input type="hidden" name="form-name" value="correction"><p class="hp"><label>Leave empty <input name="company"></label></p>
<label>Project<select name="project" id="fxp"><option value="">General, not about one project</option>{opts}</select></label>
<label>What should change<select name="kind"><option>Wrong or new demo link</option><option>Builder or X handle</option><option>Description or details</option><option>Spotlight or quiz entry</option><option>Something else</option></select></label>
<label>Details<textarea name="details" rows="6" required placeholder="Tell us what is wrong and what it should be. Links help."></textarea></label>
<label>Your X or Discord handle (optional)<input name="handle" placeholder="@handle"></label>
<button class="btn pri" type="submit">Send correction</button></form>
<script>(function(){{var p=new URLSearchParams(location.search).get("p");if(p){{var s=document.getElementById("fxp");s.value=p}}}})()</script>""")
page("/fix/thanks/", "Thanks · Rialo Record", "Correction received.", '<p class="kick">Corrections</p><h1>Thank you</h1><p class="lead">Your note is in. It will be checked before the next update of the record.</p><p><a class="btn" href="/">Back to Rialo Record</a></p>')

# ---------- badge page
page("/badge/", "Featured on Rialo Record badge", "Add a Featured on Rialo Record badge to your project site.",
     f"""<p class="kick">For builders</p><h1>Featured on Rialo Record</h1><p class="lead">Presented at Builder Hub or Shark Tank? Show it on your site. The badge links back to your project page.</p>
<label class="bsel">Your project<select id="bp">{opts}</select></label>
<div class="bprev"><div class="bx dark"><a id="bl1" href="#"><img src="/badge.svg" alt="Featured on Rialo Record" width="220" height="48"></a></div><div class="bx light"><a id="bl2" href="#"><img src="/badge-light.svg" alt="Featured on Rialo Record" width="220" height="48"></a></div></div>
<h2>Dark badge</h2><pre id="c1"></pre><button class="btn" data-copyfrom="c1">Copy code</button>
<h2>Light badge</h2><pre id="c2"></pre><button class="btn" data-copyfrom="c2">Copy code</button>
<script>(function(){{var s=document.getElementById("bp"),q=new URLSearchParams(location.search).get("p");if(q)s.value=q;function d(){{var u="{SITE}/p/"+s.value+"/";["1","2"].forEach(function(n){{var img=n=="1"?"badge.svg":"badge-light.svg";document.getElementById("bl"+n).href=u;document.getElementById("c"+n).textContent='<a href="'+u+'" target="_blank" rel="noopener"><img src="{SITE}/'+img+'" alt="Featured on Rialo Record" width="220" height="48"></a>'}})}}s.onchange=d;d()}})()</script><script src="/sub.js" defer></script>""")

# ---------- sitemap + robots
urls = ["/", "/new/", "/fix/", "/badge/"] + [f"/p/{p['slug']}/" for p in byd] + [f"/u/{x['slug']}/" for x in PEO.values()]
open(f"{ROOT}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}{u}</loc></url>" for u in urls) + "</urlset>\n")
open(f"{ROOT}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

# ---------- data for OG renderer
json.dump({"P": [{"slug": p["slug"], "n": p["n"], "ev": p["ev"], "d": fmt(p["d"]), "s": p["s"], "shot": p.get("shot"), "x": p.get("x") or [], "t": p["t"], "st": p["st"]} for p in P],
           "U": [{"slug": x["slug"], "n": x["n"], "tier": x["tier"][1], "rank": x.get("rank"), "w": x["w"], "q": x["q"], "wins": sum(1 for q in x["quiz"] if q["rk"] == 1), "proj": [p["n"] for p in x["proj"]], "flag": (x["pc"][1] if x.get("pc") else FLG.get(x.get("reg") or "", "")), "lab": flag_of(x)[1]} for x in PEO.values()]},
          open("/home/claude/og_data.json", "w"))
print("projects", len(P), "people", len(PEO), "weeks", len(weeks))
