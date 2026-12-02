#!/usr/bin/env python3
"""가상의 세미나(posters/demo2/brief.yaml) 시안 6개, 2차. 흔한 도상(지구본·퍼즐·회의장)을 피한 콘셉트.
사용: python3 posters/demo2/build.py  → posters/demo2-p1..p6/poster.html"""
import os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F='file://'+R+'/fonts/'; SYS='file:///Users/ldh/Library/Fonts/'
FACE={'paperlogy':'@font-face{font-family:"D";font-weight:900;src:url("'+SYS+'Paperlogy-9Black.ttf")}',
 'gothica1':'@font-face{font-family:"D";font-weight:900;src:url("'+F+'gothica1/GothicA1-Black.ttf")}',
 'gothica1x':'@font-face{font-family:"D";font-weight:800;src:url("'+F+'gothica1/GothicA1-ExtraBold.ttf")}',
 'plex':'@font-face{font-family:"D";font-weight:700;src:url("'+F+'ibmplexsanskr/IBMPlexSansKR-Bold.ttf")}',
 'bhs':'@font-face{font-family:"D";src:url("'+F+'blackhansans/BlackHanSans-Regular.ttf")}',
 'hahmlet':'@font-face{font-family:"D";font-weight:100 900;src:url("'+F+'hahmlet/Hahmlet%5Bwght%5D.ttf")}'}
BASE='''@page{size:1414px 2000px;margin:0}*{box-sizing:border-box;margin:0;padding:0}html,body{width:1414px;height:2000px}
body{font-family:"Pretendard",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}
.poster{position:relative;width:1414px;height:2000px;overflow:hidden}.num{font-variant-numeric:tabular-nums lining-nums}.ab{position:absolute}
.col{display:grid;row-gap:16px;align-content:start}.it .h{display:flex;align-items:baseline;gap:12px}
.it .l{font-size:32px;font-weight:800;line-height:1.25;letter-spacing:-.02em}.it .t{font-size:20px;font-weight:700}
.it .topic{margin-top:2px;font-size:24px;font-weight:600;line-height:1.4;letter-spacing:-.02em}
.it .w{font-size:20px;font-weight:400;line-height:1.5;letter-spacing:-.01em}.it .w b{font-weight:700}
.pl{margin-top:4px;display:grid;grid-template-columns:auto 1fr;column-gap:14px;row-gap:1px}.pl .k{font-size:20px;font-weight:800;line-height:1.5}
.lg{display:flex;gap:30px;align-items:center}.lg .pill{display:flex;align-items:center;background:#fff;border-radius:14px;padding:10px 20px}.foot{align-items:center}
'''
A=[('14:00–14:10','개회사',None,'김OO 국장','OO부 OO정책국'),('14:10–14:50','기조발제','신흥기술과 국제 규범의 형성','이OO 원장','한국OO연구원'),
   ('14:50–15:20','발제 1','인공지능 국제 거버넌스의 쟁점과 대응','박OO 센터장','국가OOOO센터'),('15:20–15:50','발제 2','핵심 광물과 공급망 협력의 과제','최OO 선임연구위원','OO경제연구원')]
PANEL=[('좌장','정OO 교수','OO대학교 국제학부'),('토론','강OO 과장','OO부 OO과'),('','윤OO 책임연구원','한국OO기술연구원'),('','한OO 이사','OO산업협회')]
def item(t,l,topic,who,org,c): 
    return f'<div class="it"><p class="h"><span class="l">{l}</span><span class="t num" style="color:{c["t"]}">{t}</span></p>'+(f'<p class="topic">{topic}</p>' if topic else '')+(f'<p class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{who}</b> ({org})</p>' if who else '')+'</div>'
def left(c): return ''.join(item(*a,c) for a in A)
def right(c):
    p=''.join(f'<span class="k" style="color:{c["t"]}">{k}</span><span class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{n}</b> ({o})</span>' for k,n,o in PANEL)
    return item('15:50–16:00','휴식',None,None,None,c)+f'<div class="it"><p class="h"><span class="l">종합토론</span><span class="t num" style="color:{c["t"]}">16:00–16:50</span></p><div class="pl">{p}</div></div>'+item('16:50–17:00','폐회',None,None,None,c)
OVER='OO부 · 한국OO연구원'; TAG='기술 전환기의 과학기술외교, 무엇을 준비할 것인가'; WHEN='2027 (목) 14:00–17:00'; VENUE='서울 OO컨벤션센터 3층 OO홀'; CONTACT='문의&nbsp;&nbsp;세미나 운영사무국&nbsp;&nbsp;02-000-0000'
def logo(dark): i='<img src="../../assets/logos/mois/logo.png" alt="" style="height:50px">'; return f'<span class="lg">{"<span class=pill>"+i+"</span>" if dark else i}</span>'
def bottom_color(k):
    im=Image.open(f'{R}/posters/demo2-p{k}/assets/art.png').convert('RGB'); W,H=im.size; px=sorted([im.getpixel((x,H-3)) for x in range(10,W-10,40)],key=sum); return '#%02X%02X%02X'%px[len(px)//2]
def write(k,face,note,css,body):
    open(f'{R}/posters/demo2-p{k}/poster.html','w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>2027 신흥기술 국제협력 정책세미나 — 시안 {k} (가상의 행사)</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{BASE}{css}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')


import random
# ── p1 tonal_3d: 양쪽에서 올라와 한 단에서 만나는 계단
c=dict(t='#0E7490',s='#3F6472',b='#083344')
write(1,'paperlogy','모드 tonal_3d / 양쪽에서 올라와 한 단에서 만나는 계단 / schemes tw-cyan-blend / 글자는 계열의 가장 짙은 색',f"""
.poster{{background:{bottom_color(1)};color:#083344}}.art{{left:-28px;top:-215px;width:1470px}}
.over{{left:86px;top:84px;padding:8px 30px 9px;background:#083344;border-radius:99px;font-size:22px;font-weight:800;color:#fff}}
h1{{left:86px;top:152px;font-family:"D";font-weight:900;font-size:108px;line-height:1.16;letter-spacing:-.02em;color:#083344}}
.tag{{left:86px;top:424px;width:760px;font-size:34px;font-weight:600;line-height:1.36;letter-spacing:-.02em;color:#0B4A5E}}
.wh{{right:86px;top:148px;width:420px;text-align:right;color:#083344}}.date{{font-family:"D";font-weight:900;font-size:156px;line-height:.95;letter-spacing:-.03em;color:#083344}}
.when{{margin-top:14px;font-size:34px;font-weight:800;white-space:nowrap}}.where{{margin-top:6px;font-size:25px;font-weight:700}}
.prog{{left:86px;right:86px;top:1340px;display:grid;grid-template-columns:1fr 1fr;column-gap:26px}}.prog .col{{background:rgba(255,255,255,.95);border-radius:30px;padding:26px 30px 28px;box-shadow:0 14px 40px rgba(8,51,68,.2)}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:700}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p>
<div class="ab wh"><p class="date num">3.18</p><p class="when num">{WHEN}</p><p class="where">{VENUE}</p></div>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(False)}</div>""")

# ── p2 bold_graphic: 서로 꿰인 두 고리. 날짜와 일시는 고리의 빈 속에
c=dict(t='#8FD9F5',s='#D6E2F3',b='#FFFFFF')
write(2,'gothica1','모드 bold_graphic / 서로 꿰인 두 고리 / palettes ref-g06-ntis / 글자 효과 없음',f"""
.poster{{background:linear-gradient(180deg,#26467D 0,#26467D 58%,#1F3B6C 100%);color:#fff}}.art{{left:0;top:0;width:1414px;height:960px}}
.dA{{left:137px;top:366px;width:380px;text-align:center}}.dA .d{{margin-top:8px;font-family:"D";font-weight:900;font-size:130px;line-height:1.1;letter-spacing:-.05em;color:#fff}}.dA .y{{font-size:30px;font-weight:800;line-height:1.2;color:#FEF604}}
.dB{{left:900px;top:404px;width:380px;text-align:center;font-size:32px;font-weight:800;line-height:1.4}}.dB span{{display:block;font-size:24px;font-weight:600;color:#D6E2F3;margin-top:6px}}
.over{{left:86px;top:990px;font-size:22px;font-weight:800;color:#FEF604;letter-spacing:.04em}}
h1{{left:86px;top:1026px;font-family:"D";font-weight:900;font-size:86px;line-height:1.15;letter-spacing:-.04em;white-space:nowrap}}
.tag{{left:86px;top:1142px;font-size:32px;font-weight:500;letter-spacing:-.02em;color:#D6E2F3}}
.prog{{left:86px;right:86px;top:1230px;border-top:12px solid #fff;padding-top:28px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;color:#D6E2F3}}
""",f"""<svg class="ab art" viewBox="0 0 1414 960" aria-hidden="true" fill="none" stroke-width="150">
<circle cx="420" cy="480" r="380" stroke="#FEF604"/><circle cx="994" cy="480" r="380" stroke="#4FC3F0"/>
<clipPath id="up"><rect x="0" y="-80" width="1414" height="560"/></clipPath><circle cx="420" cy="480" r="380" stroke="#FEF604" clip-path="url(#up)"/></svg>
<div class="ab dA num"><p class="y">2027</p><p class="d">3.18</p></div>
<p class="ab dB num">(목) 14:00–17:00<span>{VENUE}</span></p>
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력 정책세미나</h1><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>""")

# ── p3 dark_glow: 양쪽에서 온 빛의 실이 한 줄로 엮임
c=dict(t='#93C5FD',s='#DBEAFE',b='#FFFFFF')
write(3,'plex','모드 dark_glow / 양쪽에서 온 실이 한 줄로 엮임 / schemes tw-blue-dark',f"""
.poster{{background:{bottom_color(3)};color:#fff}}.art{{left:0;top:0;width:1414px}}
.over{{left:86px;top:92px;font-size:22px;font-weight:800;color:#93C5FD;letter-spacing:.06em}}
h1{{left:86px;top:138px;font-family:"D";font-weight:700;font-size:112px;line-height:1.18;letter-spacing:-.04em}}
.tag{{left:86px;top:436px;font-size:32px;font-weight:500;letter-spacing:-.02em;color:#DBEAFE}}
.date{{right:86px;top:120px;font-family:"D";font-weight:700;font-size:150px;line-height:1;letter-spacing:-.04em;color:#BFDBFE}}
.tm{{left:86px;top:1150px;font-size:34px;font-weight:800}}.tm span{{font-size:26px;font-weight:500;color:#DBEAFE;margin-left:24px}}
.prog{{left:86px;right:86px;top:1232px;border-top:2px solid rgba(191,219,254,.55);padding-top:30px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;color:#DBEAFE}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p><p class="ab date num">3.18</p>
<p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>""")

# ── p4 light_editorial: 한지 위에서 두 붓질이 한 획으로 만남
c=dict(t='#B02E24',s='#4A4A4A',b='#111111')
write(4,'hahmlet','모드 light_editorial / 두 붓질이 한 획으로 만남 / 색: 한지 미색 + 먹색 + 인주색 소량',f"""
.poster{{background:{bottom_color(4)};color:#1B2A41}}.art{{left:0;top:-60px;width:1414px}}
.over{{left:86px;top:80px;font-size:22px;font-weight:800;letter-spacing:.06em}}
h1{{left:82px;top:128px;font-family:"D";font-weight:800;font-size:156px;line-height:1.14;letter-spacing:-.06em}}h1 small{{display:block;margin-top:10px;font-size:82px;line-height:1.15;font-weight:700}}
.bar{{left:86px;top:640px;width:120px;height:10px;background:#C8372D}}
.dt{{left:86px;top:680px;font-size:50px;font-weight:800;line-height:1.25;letter-spacing:-.01em}}.dt span{{display:block;font-size:25px;font-weight:600;margin-top:8px;color:#44536B}}
.tag{{left:86px;top:900px;width:600px;font-size:27px;font-weight:600;line-height:1.4;color:#111}}
.prog{{left:86px;top:1000px;width:600px;border-top:3px solid #1B2A41;padding-top:24px;color:#111}}.prog .col{{row-gap:13px}}.prog .l{{color:#1B2A41;font-size:29px}}.prog .topic{{font-size:23px}}
.foot{{left:86px;bottom:50px;width:600px;font-size:21px;font-weight:600;color:#111;display:flex;justify-content:space-between}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술<br>국제협력<small>정책세미나</small></h1>
<div class="ab bar"></div><p class="ab dt num">2027. 3. 18.(목)<br>14:00–17:00<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(False)}</div>""")

# ── p5 flat: 서로 다른 조각이 한 판을 이루는 기하 모자이크(코드 생성, seed 고정)
rnd=random.Random(318); S=157.2; COL=['#FF947B','#EAD3A2','#F6F4ED','#5284AB']; tiles=''
for r in range(6):
    for q in range(9):
        x,y=q*S,r*S; a,b=rnd.sample(COL,2); k=rnd.choice(['q0','q1','q2','q3','half','dot','tri','solid','bars','empty','q0','q2'])
        if k=='empty': continue
        if k=='solid': tiles+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{S}" height="{S}" fill="{a}"/>'; continue
        if k.startswith('q'):
            cx,cy=[(x,y),(x+S,y),(x+S,y+S),(x,y+S)][int(k[1])]
            tiles+=f'<rect x="{x:.1f}" y="{y:.1f}" width="{S}" height="{S}" fill="{b}"/><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{S}" fill="{a}" clip-path="inset(0)" style="clip-path:path(\'M{x:.1f} {y:.1f}h{S}v{S}h-{S}z\')"/>'
        elif k=='half': tiles+=f'<path d="M{x:.1f} {y+S:.1f} a{S/2:.1f} {S/2:.1f} 0 0 1 {S} 0z" fill="{a}"/>'
        elif k=='dot': tiles+=f'<circle cx="{x+S/2:.1f}" cy="{y+S/2:.1f}" r="{S*.3:.1f}" fill="{a}"/>'
        elif k=='tri': tiles+=f'<path d="M{x:.1f} {y+S:.1f}L{x+S:.1f} {y+S:.1f}L{x+S:.1f} {y:.1f}z" fill="{a}"/>'
        elif k=='bars': tiles+=''.join(f'<rect x="{x:.1f}" y="{y+i*S/4:.1f}" width="{S}" height="{S/8:.1f}" fill="{a}"/>' for i in range(4))
c=dict(t='#FFB8A6',s='#D7E6E4',b='#FFFFFF')
write(5,'gothica1','모드 flat_illust / 서로 다른 조각이 한 판을 이루는 기하 모자이크(코드 생성) / palettes chr-cc245',f"""
.poster{{background:#0D4A4E;color:#fff}}.art{{left:0;top:0;width:1414px;height:943px}}
.over{{left:86px;top:1000px;font-size:22px;font-weight:800;color:#FFB8A6;letter-spacing:.06em}}
h1{{left:86px;top:1040px;font-family:"D";font-weight:900;font-size:96px;line-height:1.2;letter-spacing:-.04em;color:#EAD3A2}}
.tag{{left:86px;top:1400px;width:540px;font-size:27px;font-weight:500;line-height:1.45;color:#D7E6E4}}
.date{{left:84px;top:1516px;font-family:"D";font-weight:900;font-size:128px;line-height:1;letter-spacing:-.04em}}
.tm{{left:86px;top:1660px;font-size:30px;font-weight:800;line-height:1.4}}.tm span{{display:block;font-size:23px;font-weight:500;color:#D7E6E4}}
.prog{{left:740px;right:86px;top:1004px}}.prog .col{{row-gap:13px}}.prog .l{{font-size:29px}}.prog .topic{{font-size:23px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#D7E6E4}}
""",f"""<svg class="ab art" viewBox="0 0 1414 943" aria-hidden="true">{tiles}</svg>
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술<br>국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p>
<p class="ab date num">3.18</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>""")

# ── p6 photo: 다리 사진을 두 색(짙은 녹색~미색)으로 바꿔 한 계열로
c=dict(t='#E6C98F',s='#D5E0DA',b='#FFFFFF')
write(6,'gothica1x','모드 photo(조건부) / 건너편으로 이어지는 다리 / 듀오톤(짙은 녹색~미색) / 사진은 생성 이미지',f"""
.poster{{background:#0D2622;color:#fff}}.ph{{left:0;top:0;width:1414px;height:1080px;object-fit:cover;object-position:50% 30%}}
.tint{{left:0;top:0;width:1414px;height:1082px;background:linear-gradient(180deg,rgba(13,38,34,.25) 0,rgba(13,38,34,0) 30%,rgba(13,38,34,.2) 52%,rgba(13,38,34,.9) 82%,#0D2622 100%)}}
.date{{right:86px;top:76px;font-family:"D";font-weight:800;font-size:132px;line-height:1;letter-spacing:-.05em;color:#0D2622}}
.over{{left:86px;top:752px;font-size:24px;font-weight:800;letter-spacing:.06em;color:#E6C98F}}
h1{{left:86px;top:796px;font-family:"D";font-weight:800;font-size:108px;line-height:1.16;letter-spacing:-.05em;text-shadow:0 6px 30px rgba(5,18,16,.6)}}
.tm{{left:86px;top:1076px;font-size:32px;font-weight:800;color:#E6C98F}}.tm span{{font-size:25px;font-weight:500;color:#D5E0DA;margin-left:22px}}
.tag{{left:86px;top:1130px;font-size:27px;font-weight:500;color:#D5E0DA}}
.prog{{left:86px;right:86px;top:1216px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{border-top:3px solid #E6C98F;padding-top:24px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#D5E0DA}}
""",f"""<img class="ab ph" src="assets/duo.png" alt=""><div class="ab tint"></div>
<p class="ab date num">3.18</p><p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력<br>정책세미나</h1>
<p class="ab tm num">{WHEN}<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>""")
print('6 written')
