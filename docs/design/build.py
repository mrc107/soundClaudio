# Draws icon-directions.html (drafts, hand-written SVG). Run: python3 build.py
import math
INK,PAPER,TEAL,DARK,SOFT="#17181B","#F2F1EC","#0B6B6B","#5CD0C8","#DCEFEE"
def rec(cx,cy,r,ink=INK,hole=PAPER,lab=.36):
    g="".join(f'<circle cx="{cx}" cy="{cy}" r="{r*k}" fill="none" stroke="{PAPER}" stroke-opacity=".28" stroke-width="{r*.025}"/>' for k in (.82,.66,.5))
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{ink}"/>{g}<circle cx="{cx}" cy="{cy}" r="{r*lab}" fill="{hole}"/>'
def tile(bg,inner): return f'<svg viewBox="0 0 100 100"><rect x="9" y="9" width="82" height="82" rx="18.5" fill="{bg}"/>{inner}</svg>'
A=tile(PAPER,rec(50,50,32,lab=.46)+f'<path d="M57.6 44.2a9.6 9.6 0 1 0 0 11.6" fill="none" stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>')
dots="".join(f'<circle cx="{23+i*9}" cy="73" r="{3.4 if i!=3 else 4.6}" fill="{"none" if i!=3 else DARK}" stroke="{PAPER if i!=3 else DARK}" stroke-width="1.8"/>' for i in range(7))
B=tile(INK,f'<circle cx="50" cy="41" r="23" fill="{PAPER}"/><circle cx="50" cy="41" r="16.5" fill="none" stroke="{INK}" stroke-opacity=".3"/><circle cx="50" cy="41" r="8.5" fill="{DARK}"/><circle cx="50" cy="41" r="2.2" fill="{INK}"/>'+dots)
C=tile(TEAL,rec(50,37,23,hole=DARK)+f'<rect x="21" y="41" width="58" height="38" rx="4" fill="{PAPER}"/><path d="M28 51h29" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'+"".join(f'<circle cx="{29+i*8.4}" cy="66" r="{2.9 if i!=3 else 3.9}" fill="{"none" if i!=3 else TEAL}" stroke="{INK if i!=3 else TEAL}" stroke-width="1.6"/>' for i in range(6)))
T={"Collection":'<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="2.6"/>',
"Print":'<path d="M4 6.5h16v11H4z"/><path d="M7.5 10h6"/><path d="M7.5 14h.01M10.5 14h.01M16.5 14h.01"/><circle cx="13.5" cy="14" r=".9" fill="currentColor"/>',
"Shelves":'<path d="M4 10h16v10H4zM4 15h16"/><path d="M7 10V5M11 10V4M15.5 10l1.6-5"/>',
"Shops":'<path d="M3.5 6h17v12.5h-17z"/><path d="M3.5 7l8.5 6.5L20.500 7"/>',
"Settings":'<path d="M18.2 10.5L20.9 10.6L20.9 13.4L18.2 13.5L17.5 15.3L19.3 17.3L17.3 19.3L15.3 17.5L13.5 18.2L13.4 20.9L10.6 20.9L10.5 18.2L8.7 17.5L6.7 19.3L4.7 17.3L6.5 15.3L5.8 13.5L3.1 13.4L3.1 10.6L5.8 10.5L6.5 8.7L4.7 6.7L6.7 4.7L8.7 6.5L10.5 5.8L10.6 3.1L13.4 3.1L13.5 5.8L15.3 6.5L17.3 4.7L19.3 6.7L17.5 8.7z"/><circle cx="12" cy="12" r="2.8"/>'}
def ic(n,s): return f'<svg width="{s}" height="{s}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{T[n]}</svg>'
tabs="".join(f'<span class="tab">{ic(n,18)}{n}</span>' for n in T); big="".join(f'<figure>{ic(n,56)}<figcaption>{n}</figcaption></figure>' for n in T)
# how to read your label: 43 circles, 60 to 165 BPM, 2.5 BPM each (measured from a printed label)
X=lambda b:70+(b-60)/2.5*14
circ="".join(f'<circle cx="{X(60+2.5*i):.1f}" cy="150" r="5" fill="{INK if 60+2.5*i==120 else "#fff"}" stroke="{INK}" stroke-width="1.4"/>' for i in range(43))
num="".join(f'<text x="{X(b)}" y="134" text-anchor="middle" font-weight="{w}" font-size="19">{b}</text>' for b,w in((110,500),(120,700),(130,500)))
def note(x,y,tx,ty,h,l,anchor="middle"): return f'<path d="M{x} {y}L{tx} {ty}" stroke="{TEAL}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="3.500" fill="{TEAL}"/><text x="{tx}" y="{ty+(-26 if ty<y else 20)}" text-anchor="{anchor}" font-weight="600" font-size="17" fill="{TEAL}">{h}</text><text x="{tx}" y="{ty+(-8 if ty<y else 39)}" text-anchor="{anchor}" font-size="14.500" fill="#5E6067">{l}</text>'
lo,hi=120*.92,120*1.08; l33,a33,b33=120*.741,120*.741*.92,120*.741*1.08
read=f'''<svg viewBox="0 0 740 330" role="img" aria-label="How to read your label"><rect x="14" y="92" width="712" height="104" rx="5" fill="#fff" stroke="#DCD9CF"/>
<text x="28" y="157" font-weight="700" font-size="22">A1</text>{num}{circ}
<path d="M{X(lo)} 163H{X(hi)}" stroke="{INK}" stroke-width="5"/><path d="M{X(a33)} 163H{X(b33)}" stroke="{INK}" stroke-width="2"/><path d="M{X(l33)} 157v13" stroke="{INK}" stroke-width="2.5"/>
{note(X(120),112,X(120),66,"The BPM","filled dot: 120")}{note(X(128),166,X(136),234,"Your pitch range","thick line: 8% slower to 8% faster","start")}{note(X(l33),172,X(l33),234,"A 45 played at 33","thin line: about 89 BPM")}{note(38,172,38,284,"","")}<text x="28" y="306" font-weight="600" font-size="17" fill="{TEAL}">Side and track</text></svg>'''
size=lambda w,h,t:f'<figure><div style="width:{w*3.2}px;height:{h*3.2}px;background:#fff;border:1px solid #DCD9CF;border-radius:4px;display:grid;place-content:center;color:{INK}">{t}</div><figcaption>{w} × {h} mm</figcaption></figure>'
def card(n,s,t,why,risk): return f'<section class="c"><div class="row"><div class="i1">{s}</div><div class="i2">{s}</div><div class="i3">{s}</div></div><h3>{n}. {t}</h3><p>{why}</p><p class="m">{risk}</p></section>'
open("icon-directions.html","w",encoding="utf-8").write(f'''<!doctype html><html lang="en"><meta charset="utf-8"><title>soundClaudio icon and image directions</title><style>
body{{margin:0;background:{PAPER};color:{INK};font:15px/1.45 "Fira Sans",system-ui,sans-serif}}main{{max-width:1180px;margin:auto;padding:28px}}h1,h2,h3,text,.tab{{font-family:"Fira Sans Condensed","Fira Sans",system-ui,sans-serif}}h1{{font-size:28px;margin:0}}h2{{font-size:21px;margin:34px 0 12px}}h3{{margin:12px 0 4px;font-size:18px}}p{{margin:0 0 6px}}.m,figcaption{{color:#5E6067;font-size:14px}}
.g{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}.c,.b{{background:#fff;border:1px solid #DCD9CF;border-radius:12px;padding:18px}}.row{{display:flex;align-items:end;gap:14px}}.i1{{width:150px}}.i2{{width:48px}}.i3{{width:20px}}.row svg{{width:100%;display:block}}
.bar{{display:flex;gap:26px;padding:15px 20px;border-radius:10px;border:1px solid #DCD9CF;margin-bottom:8px;background:#fff}}.tab{{display:inline-flex;gap:8px;align-items:center;font-weight:600}}.tab:first-child{{color:{TEAL}}}.dk{{background:{INK};color:#ECEDEF;border-color:#31343C}}.dk .tab:first-child{{color:{DARK}}}figure{{margin:0;text-align:center}}.f{{display:flex;gap:40px;align-items:end;flex-wrap:wrap}}.dock{{background:linear-gradient(120deg,#5b7f95,#c79a77);border-radius:16px;padding:12px 18px;display:flex;gap:8px;width:max-content}}.dock svg{{width:72px}}</style>
<main><h1>soundClaudio: icon and image directions</h1><p class="m">Drafts, 24 December 2026. Built on UX-REVIEW.md section 4 and the teal in DESIGN.md.</p>
<h2>App icon</h2><div class="g">{card("A",A,"The record","The mark already in the app: a record with a C. Familiar and calm.","Safe. Many music apps show a record.")}{card("B",B,"Record and scale","The record above the row of dots that is printed on every label. One dot is your BPM.","Balanced. The dots are ours alone.")}{card("C",C,"Record with its label","A record in a teal sleeve with a printed label on it: what the app makes.","Bold. The small details blur first at 20 px.")}</div>
<h2>In the Dock</h2><div class="dock">{A}{B}{C}</div>
<h2>Tab icons</h2><div class="bar">{tabs}</div><div class="bar dk">{tabs}</div><div class="f b">{big}</div>
<h2>How to read your label</h2><div class="b">{read}<p class="m">A drawing, not a real label.</p></div>
<h2>Label sizes in true proportion</h2><div class="f b">{size(89,36,"<b>Wide label</b>recommended")}{size(51,29,"<b>Small label</b>DYMO")}</div></main></html>''')
