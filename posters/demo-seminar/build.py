#!/usr/bin/env python3
"""가상의 세미나(brief.yaml) 시안 6개 조판. 모드마다 하나씩.
사용: python3 posters/demo-seminar/build.py  → posters/demo-seminar-p1..p6/poster.html"""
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
    im=Image.open(f'{R}/posters/demo-seminar-p{k}/assets/art.png').convert('RGB'); W,H=im.size; px=sorted([im.getpixel((x,H-3)) for x in range(10,W-10,40)],key=sum); return '#%02X%02X%02X'%px[len(px)//2]
def write(k,face,note,css,body):
    open(f'{R}/posters/demo-seminar-p{k}/poster.html','w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>2027 신흥기술 국제협력 정책세미나 — 시안 {k} (가상의 행사)</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{BASE}{css}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')

# ── p1 tonal_3d
c=dict(t='#2563EB',s='#475B86',b='#1E3A8A')
write(1,'paperlogy','모드 tonal_3d / 지구본을 도는 칩·광물·위성 / schemes tw-blue-light',f'''
.poster{{background:{bottom_color(1)};color:#1E3A8A}}.art{{left:-113px;top:-330px;width:1640px}}
.shade{{left:0;top:0;width:1414px;height:700px;background:linear-gradient(180deg,rgba(23,48,120,.34) 0,rgba(23,48,120,0) 100%)}}
.over{{left:86px;top:84px;padding:8px 30px 9px;background:#fff;border-radius:99px;font-size:22px;font-weight:800;color:#1E3A8A}}
h1{{left:86px;top:152px;font-family:"D";font-weight:900;font-size:108px;line-height:1.16;letter-spacing:-.02em;color:#fff;text-shadow:0 8px 30px rgba(30,58,138,.4)}}
.tag{{left:86px;top:424px;width:760px;font-size:36px;font-weight:600;line-height:1.36;letter-spacing:-.02em;color:#fff;text-shadow:0 3px 16px rgba(30,58,138,.5)}}
.wh{{right:86px;top:148px;width:420px;text-align:right;color:#fff;text-shadow:0 4px 20px rgba(30,58,138,.45)}}.date{{font-family:"D";font-weight:900;font-size:156px;line-height:.95;letter-spacing:-.03em}}
.when{{margin-top:14px;font-size:34px;font-weight:800;white-space:nowrap}}.where{{margin-top:6px;font-size:25px;font-weight:700}}
.prog{{left:86px;right:86px;top:1316px;display:grid;grid-template-columns:1fr 1fr;column-gap:26px}}.prog .col{{background:rgba(255,255,255,.95);border-radius:30px;padding:26px 30px 28px;box-shadow:0 14px 40px rgba(30,58,138,.22)}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:700}}
''',f'''<img class="ab art" src="assets/art.png" alt=""><div class="ab shade"></div>
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p>
<div class="ab wh"><p class="date num">3.18</p><p class="when num">{WHEN}</p><p class="where">{VENUE}</p></div>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(False)}</div>''')

# ── p2 bold_graphic: 겹치는 두 원(겹친 곳 = 협력). 날짜는 겹친 면 안에
c=dict(t='#FFB8A6',s='#D7E6E4',b='#FFFFFF')
write(2,'gothica1','모드 bold_graphic / 두 원이 겹치는 곳이 협력 / palettes chr-cc245-d2 / 글자 효과 없음',f'''
.poster{{background:linear-gradient(180deg,#0D4A4E 0,#0D4A4E 60%,#0A3D41 100%);color:#fff}}.art{{left:0;top:0;width:1414px;height:900px}}
.dbox{{left:585px;top:300px;width:220px;text-align:center;color:#0D4A4E}}.dbox .y{{font-size:26px;font-weight:800}}.dbox .d{{font-family:"D";font-weight:900;font-size:92px;line-height:1.05;letter-spacing:-.04em}}.dbox .tm{{font-size:24px;font-weight:800;line-height:1.35}}
.over{{left:86px;top:936px;font-size:22px;font-weight:800;color:#EAD3A2;letter-spacing:.04em}}
h1{{left:86px;top:974px;font-family:"D";font-weight:900;font-size:86px;line-height:1.15;letter-spacing:-.04em;white-space:nowrap}}
.tag{{left:86px;top:1090px;font-size:32px;font-weight:500;letter-spacing:-.02em}}.tag b{{font-weight:800;color:#EAD3A2;margin-right:18px}}
.prog{{left:86px;right:86px;top:1184px;border-top:12px solid #F6F4ED;padding-top:28px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:600}}
''',f'''<svg class="ab art" viewBox="0 0 1414 900" aria-hidden="true"><defs><clipPath id="a"><circle cx="380" cy="420" r="430"/></clipPath></defs>
<circle cx="380" cy="420" r="430" fill="#FF947B"/><circle cx="1010" cy="460" r="430" fill="#EAD3A2"/><circle cx="1010" cy="460" r="430" fill="#F6F4ED" clip-path="url(#a)"/></svg>
<div class="ab dbox num"><p class="y">2027</p><p class="d">3.18</p><p class="tm">(목)<br>14:00–17:00</p></div>
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술 국제협력 정책세미나</h1><p class="ab tag"><b>{VENUE}</b>{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>''')

# ── p3 dark_glow
c=dict(t='#A5B4FC',s='#C7D2FE',b='#FFFFFF')
write(3,'plex','모드 dark_glow / 두 빛 덩어리를 잇는 흐름 / schemes tw-indigo-dark / 좌 글자, 우상단 아트',f'''
.poster{{background:{bottom_color(3)};color:#fff}}.art{{left:0;top:0;width:1414px}}
.over{{left:86px;top:92px;font-size:22px;font-weight:800;color:#A5B4FC;letter-spacing:.06em}}
h1{{left:86px;top:138px;font-family:"D";font-weight:700;font-size:104px;line-height:1.18;letter-spacing:-.04em}}
.tag{{left:86px;top:540px;width:480px;font-size:30px;font-weight:500;line-height:1.45;letter-spacing:-.02em;color:#E0E7FF}}
.date{{left:86px;top:700px;font-family:"D";font-weight:700;font-size:132px;line-height:1;letter-spacing:-.04em;color:#C7D2FE}}
.tm{{left:86px;top:846px;font-size:32px;font-weight:800;line-height:1.4}}.tm span{{display:block;font-size:24px;font-weight:500;color:#E0E7FF}}
.prog{{left:86px;right:86px;top:1196px;border-top:2px solid rgba(199,210,254,.55);padding-top:30px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;color:#E0E7FF}}
''',f'''<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술<br>국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p>
<p class="ab date num">3.18</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>''')

# ── p4 light_editorial
c=dict(t='#A63A22',s='#4A4A4A',b='#111111')
write(4,'bhs','모드 light_editorial / 제목이 곧 그림, 오른쪽에 종이를 오려 만든 지구 / palettes chr-cako1-l1',f'''
.poster{{background:#F4E9D5;color:#2A5C8A}}.art{{left:0;top:-60px;width:1414px}}
.over{{left:86px;top:80px;font-size:22px;font-weight:800;letter-spacing:.06em}}
h1{{left:80px;top:132px;font-family:"D";font-size:166px;line-height:1.1;letter-spacing:-.01em}}h1 small{{display:block;margin-top:6px;font-size:84px;line-height:1.15}}
.bar{{left:86px;top:650px;width:120px;height:10px;background:#D55A3A}}
.dt{{left:86px;top:690px;font-size:50px;font-weight:800;line-height:1.25;letter-spacing:-.01em}}.dt span{{display:block;font-size:25px;font-weight:600;margin-top:8px;color:#3F5F7F}}
.tag{{left:86px;top:912px;width:600px;font-size:27px;font-weight:600;line-height:1.4;color:#111}}
.prog{{left:86px;top:1010px;width:600px;border-top:3px solid #2A5C8A;padding-top:24px;color:#111}}.prog .col{{row-gap:13px}}.prog .l{{color:#2A5C8A;font-size:29px}}.prog .topic{{font-size:23px}}
.foot{{left:86px;bottom:50px;width:640px;font-size:21px;font-weight:600;color:#111;display:flex;justify-content:space-between}}
''',f'''<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술<br>국제협력<small>정책세미나</small></h1>
<div class="ab bar"></div><p class="ab dt num">2027. 3. 18.(목)<br>14:00–17:00<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(False)}</div>''')

# ── p5 flat_illust
c=dict(t='#FFB0A0',s='#E9DDEB',b='#FFFFFF')
write(5,'gothica1x','모드 flat_illust / 양쪽에서 블록으로 잇는 다리 / palettes chr-cc238-d1 / 상단 삽화 띠 + 하단 2단',f'''
.poster{{background:#553C60;color:#fff}}.art{{left:0;top:0;width:1414px}}.ln{{left:0;top:943px;width:1414px;height:6px;background:#FBE090}}
.over{{left:86px;top:1000px;font-size:22px;font-weight:800;color:#FFB0A0;letter-spacing:.06em}}
h1{{left:86px;top:1040px;font-family:"D";font-weight:800;font-size:92px;line-height:1.2;letter-spacing:-.04em;color:#FBE090}}
.tag{{left:86px;top:1392px;width:540px;font-size:27px;font-weight:500;line-height:1.45;color:#F5E9DE}}
.date{{left:86px;top:1510px;font-family:"D";font-weight:800;font-size:124px;line-height:1;letter-spacing:-.04em}}
.tm{{left:86px;top:1650px;font-size:30px;font-weight:800;line-height:1.4}}.tm span{{display:block;font-size:23px;font-weight:500;color:#F5E9DE}}
.prog{{left:740px;right:86px;top:1004px}}.prog .col{{row-gap:13px}}.prog .l{{font-size:29px}}.prog .topic{{font-size:23px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#F5E9DE}}
''',f'''<img class="ab art" src="assets/art.png" alt=""><div class="ab ln"></div>
<p class="ab over">{OVER}</p><h1 class="ab">신흥기술<br>국제협력<br>정책세미나</h1><p class="ab tag">{TAG}</p>
<p class="ab date num">3.18</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>''')

# ── p6 photo: 색은 사진에서(회의장의 청록) + 나무 책상의 호박색
c=dict(t='#F0B878',s='#D5E4E6',b='#FFFFFF')
write(6,'hahmlet','모드 photo(조건부) / 회의가 열리기 전의 회의장 / 색은 사진에서 추출 / 사진은 생성 이미지',f'''
.poster{{background:#0E2C33;color:#fff}}.ph{{left:0;top:0;width:1414px;height:1100px;object-fit:cover;object-position:50% 50%}}
.tint{{left:0;top:0;width:1414px;height:1102px;background:linear-gradient(180deg,rgba(14,44,51,.50) 0,rgba(14,44,51,.08) 28%,rgba(14,44,51,.15) 50%,rgba(14,44,51,.88) 80%,#0E2C33 100%)}}
.over{{left:86px;top:760px;font-size:24px;font-weight:800;letter-spacing:.06em;color:#F0B878;text-shadow:0 2px 12px rgba(5,20,24,.8)}}
.date{{right:86px;top:80px;font-family:"D";font-weight:800;font-size:124px;line-height:1;letter-spacing:-.04em;color:#F0B878;text-shadow:0 4px 24px rgba(5,20,24,.7)}}
h1{{left:86px;top:806px;font-family:"D";font-weight:800;font-size:108px;line-height:1.16;letter-spacing:-.05em;text-shadow:0 6px 30px rgba(5,20,24,.65)}}
.tm{{left:86px;top:1086px;font-size:32px;font-weight:800;color:#F0B878}}.tm span{{font-size:25px;font-weight:500;color:#D5E4E6;margin-left:22px}}
.tag{{left:86px;top:1140px;font-size:27px;font-weight:500;color:#D5E4E6}}
.prog{{left:86px;right:86px;top:1226px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{border-top:3px solid #F0B878;padding-top:24px}}
.foot{{left:86px;right:86px;bottom:50px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#D5E4E6}}
''',f'''<img class="ab ph" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab over">{OVER}</p><p class="ab date num">3.18</p><h1 class="ab">신흥기술 국제협력<br>정책세미나</h1>
<p class="ab tm num">{WHEN}<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot"><span>{CONTACT}</span>{logo(True)}</div>''')
print('6 written')
