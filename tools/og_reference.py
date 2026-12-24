import asyncio, json, sys, os
from playwright.async_api import async_playwright
ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/site"
D = json.load(open("/home/claude/og_data.json"))
LOGO = open("/home/claude/gen.py").read().split('<path d="')[1].split('"')[0]
TPL = """<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700;800&family=Geist+Mono:wght@400;500&display=swap" rel="stylesheet"><style>
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;overflow:hidden;background:#08090b;font-family:Geist,sans-serif;color:#f2f3f5;position:relative}
.g1{position:absolute;width:800px;height:800px;left:-300px;top:-300px;background:radial-gradient(circle,#2f9c8d30,transparent 60%)}
.g2{position:absolute;width:900px;height:900px;right:-380px;bottom:-480px;background:radial-gradient(circle,#7b68ee24,transparent 60%)}
.brand{position:absolute;left:64px;top:52px;display:flex;align-items:center;gap:10px;font-weight:700;font-size:22px}.brand span{color:#9aa1aa;font-weight:500;font-size:16px;margin-left:4px}
.url{position:absolute;left:64px;bottom:48px;font:500 18px "Geist Mono",monospace;display:flex;align-items:center;gap:10px;color:#dfe3e8}.url i{width:8px;height:8px;border-radius:50%;background:#4ade80;box-shadow:0 0 10px #4ade80}
#p,#u{display:none}.mp #p,.mu #u{display:block}
#p .l{position:absolute;left:64px;top:128px;width:520px}
.k{font:500 15px "Geist Mono",monospace;color:#7fd8c8;letter-spacing:.06em;text-transform:uppercase}
h1{font-size:68px;line-height:.98;letter-spacing:-.04em;font-weight:800;margin-top:14px}
.s{margin-top:18px;font-size:21px;line-height:1.42;color:#b4bac2;display:-webkit-box;-webkit-line-clamp:4;-webkit-box-orient:vertical;overflow:hidden}
.hs{display:flex;flex-wrap:wrap;gap:8px;margin-top:20px}.hs span{font:500 14px "Geist Mono",monospace;color:#cfe9e3;background:#2f9c8d1f;border:1px solid #2f9c8d55;padding:5px 10px;border-radius:8px}
.shot{position:absolute;left:640px;top:96px;width:520px;border-radius:14px;overflow:hidden;border:1px solid #ffffff22;box-shadow:0 40px 80px -20px #000;transform:perspective(1400px) rotateY(-10deg);transform-origin:left center}
.shot .bar{display:flex;gap:6px;align-items:center;padding:9px 12px;background:#15181c;font:500 12px "Geist Mono",monospace;color:#9aa1aa}.shot .bar i{width:9px;height:9px;border-radius:50%;background:#ffffff26}
.shot img{display:block;width:100%;aspect-ratio:16/10;object-fit:cover}
.cov{aspect-ratio:16/10;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;background:radial-gradient(circle at 30% 20%,#9fdcd240,transparent 60%),#16201f}.cov b{font-size:46px;letter-spacing:-.03em}.cov span{font:500 13px "Geist Mono",monospace;color:#9aa1aa;text-transform:uppercase}
.stt{position:absolute;right:40px;bottom:44px;font:500 15px "Geist Mono",monospace;padding:8px 14px;border-radius:999px;border:1px solid #4ade8055;color:#86efac;background:#4ade8014}.stt.paused{border-color:#e0b85a66;color:#e0b85a;background:#e0b85a14}.stt.down{border-color:#ff7a6b66;color:#ff9a8d;background:#ff7a6b14}
#u .av{position:absolute;right:96px;top:120px;width:330px;height:400px;border-radius:28px;display:flex;flex-direction:column;justify-content:space-between;padding:26px;border:1px solid #ffffff2a;box-shadow:0 40px 80px -20px #000;overflow:hidden}
#u .av .ini{font-size:150px;font-weight:800;line-height:1;color:#ffffffd0;align-self:center;margin-top:30px}
#u .av .tl{display:flex;justify-content:space-between;font:500 14px "Geist Mono",monospace;color:#ffffffcc}
#u .l{position:absolute;left:64px;top:140px;width:640px}
#u h1{font-size:76px;overflow-wrap:anywhere}
.rg{display:flex;align-items:center;gap:10px;margin-top:14px;font-size:22px;color:#b4bac2}.rg img{width:30px;height:21px;border-radius:4px;object-fit:cover}
.sts{display:flex;gap:34px;margin-top:34px}.sts div{font-size:46px;font-weight:700;letter-spacing:-.03em}.sts small{display:block;font:500 13px "Geist Mono",monospace;color:#8a929c;letter-spacing:.08em;text-transform:uppercase;margin-top:2px}
</style></head><body><div class="g1"></div><div class="g2"></div>
<div class="brand"><svg width="26" height="28" viewBox="0 0 226 246" fill="currentColor"><path d="LOGO"/></svg>Rialo Record<span>Community archive</span></div>
<div id="p"><div class="l"><div class="k" id="pk"></div><h1 id="pn"></h1><p class="s" id="ps"></p><div class="hs" id="px"></div></div><div class="shot" id="pv"></div><div class="stt" id="pst"></div></div>
<div id="u"><div class="l"><div class="k" id="uk"></div><h1 id="un"></h1><div class="rg" id="ur"></div><div class="sts" id="us"></div></div><div class="av" id="ua"></div></div>
<div class="url"><i></i>rialo-record.netlify.app</div>
<script>
const e=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
window.fillP=p=>{document.body.className="mp";pk.textContent=p.ev+" · "+p.d;pn.textContent=p.n;pn.style.fontSize=p.n.length>16?"54px":p.n.length>11?"62px":"72px";ps.textContent=p.s;
 px.innerHTML=p.x.map(h=>`<span>@${e(h)}</span>`).join("");
 pv.innerHTML=p.shot?`<div class="bar"><i></i><i></i><i></i></div><img src="ROOT/shots/${p.shot}.webp">`:`<div class="cov"><span>${p.ev==="Shark Tank"?"Shark Tank pitch":"Builder Hub demo"}</span><b>${e(p.n)}</b><span>${e(p.t.join(" · "))}</span></div>`;
 pst.className="stt "+(p.st||"");pst.textContent=p.st==="paused"?"Paused":p.st==="down"?"Offline":p.st==="live"?"Live demo":"Presented";
 return new Promise(r=>{const im=pv.querySelector("img");if(!im||im.complete)return r();im.onload=im.onerror=()=>r()})};
window.fillU=u=>{document.body.className="mu";uk.textContent=u.tier+(u.rank?" · No. "+u.rank:"");un.textContent=u.n;un.style.fontSize=u.n.length>18?"54px":u.n.length>12?"64px":"78px";
 ur.innerHTML=(u.flag?`<img src="ROOT/flags/${u.flag}.svg">`:"")+e(u.lab||"");
 const S=[];if(u.proj.length)S.push([u.proj.length,"Projects"]);S.push([u.w,"Spotlight walls"],[u.q,"Quiz top 10"]);if(u.wins)S.push([u.wins,"Quiz wins"]);
 us.innerHTML=S.map(([n,l])=>`<div>${n}<small>${l}</small></div>`).join("");
 const h=[...u.n].reduce((a,c)=>a+c.charCodeAt(0)*7,0)%360;ua.style.background=`linear-gradient(160deg,hsl(${h} 45% 40%),hsl(${(h+40)%360} 45% 18%))`;
 ua.innerHTML=`<div class="tl"><span>RIALO RECORD</span><span>${u.rank?"No. "+String(u.rank).padStart(3,"0"):""}</span></div><div class="ini">${e(((u.n.match(/[a-z0-9]/i)||["?"])[0]).toUpperCase())}</div><div class="tl"><span>${e(u.tier.toUpperCase())}</span><span>${u.w} WALLS</span></div>`;
 return new Promise(r=>{const im=ur.querySelector("img");if(!im||im.complete)return r();im.onload=im.onerror=()=>r()})};
</script></body></html>"""
TPL = TPL.replace("LOGO", LOGO).replace("ROOT", "file://" + ROOT)
open("/tmp/og_tpl.html", "w").write(TPL)
only = set(sys.argv[2:])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1200, "height": 630})
        await pg.goto("file:///tmp/og_tpl.html"); await pg.wait_for_timeout(2500)
        print("font", await pg.evaluate("document.fonts.check('700 20px Geist')"))
        n = 0
        for x in D["P"]:
            if only and x["slug"] not in only: continue
            await pg.evaluate("p=>fillP(p)", x)
            await pg.screenshot(path=f"{ROOT}/p/{x['slug']}/og.jpg", type="jpeg", quality=82); n += 1
        for x in D["U"]:
            if only and x["slug"] not in only: continue
            await pg.evaluate("u=>fillU(u)", x)
            await pg.screenshot(path=f"{ROOT}/u/{x['slug']}/og.jpg", type="jpeg", quality=80); n += 1
        print("rendered", n)
        await b.close()
asyncio.run(main())
