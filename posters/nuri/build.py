#!/usr/bin/env python3
"""우주정책포럼(posters/nuri/brief.yaml) 시안 6개. 모드마다 하나씩, 흔한 도상(불꽃 뿜는 로켓·별·지구)을 피한 콘셉트.
사용: python3 posters/nuri/build.py [--real]  → posters/nuri-p1..p6/poster.html"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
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

# 공개용 기본값은 사람 이름과 기관을 OO 로 가린 값이다. 실제 내용은 private_content.py (--real)
REAL='--real' in sys.argv
A=[('14:00–14:03','개회',None,'사회자',None),('14:03–14:10','환영사',None,'이OO 회장','한국OOOO총연합회'),
   ('14:10–14:30','발제 1','누리호 2차 발사의 의의와 미래지향적 국가우주개발','이OO 본부장','한국OOOO연구원'),
   ('14:30–14:50','발제 2','미래지향적 우주개발 거버넌스 개편의 이슈와 쟁점','안OO 팀장','국가OOOO센터')]
PANEL=[('좌장','이OO 기자','OO일보, OO기자협회장'),('토론','방OO 교수','OO대 항공우주공학과'),('','권OO 교수','OO대 OO공학부'),
       ('','한OO 부문장','한국OOOO산업 OO부문'),('','윤OO 교수','OO대 행정학과'),('','김OO 연구위원','OOOO연구원'),('','김OO 실장','OOOO진흥원')]
def item(t,l,topic,who,org,c):
    w='' if not who else (f'<p class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{who}</b>'+(f' ({org})' if org else '')+'</p>')
    return f'<div class="it"><p class="h"><span class="l">{l}</span><span class="t num" style="color:{c["t"]}">{t}</span></p>'+(f'<p class="topic">{topic}</p>' if topic else '')+w+'</div>'
def left(c): return ''.join(item(*a,c) for a in A)
def right(c):
    p=''.join(f'<span class="k" style="color:{c["t"]}">{k}</span><span class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{n}</b> ({o})</span>' for k,n,o in PANEL)
    return f'<div class="it"><p class="h"><span class="l">라운드테이블 토론</span><span class="t num" style="color:{c["t"]}">14:50–15:50</span></p><div class="pl">{p}</div></div>'+item('15:50–16:00','플로어','플로어 질문에 대한 답변 및 토론','사회자',None,c)
OVER='한국OOOO총연합회 – 국가OOOO센터 공동 우주정책포럼'; TAG='항공우주와 미래사회, 정책적 수월성을 어떻게 확보할 것인가?'
WHEN='2022 (화) 14:00–16:00'; VENUE='서울 OO컨벤션센터 12층 OO홀'
SIGN='<span class="sg"><b>한국OOOO총연합회</b><b>국가OOOO센터</b></span>'
if REAL: from private_content import A,PANEL,OVER,TAG,WHEN,VENUE,SIGN
def bottom_color(k):
    im=Image.open(f'{R}/posters/nuri-p{k}/assets/art.png').convert('RGB'); W,H=im.size; px=sorted([im.getpixel((x,H-3)) for x in range(10,W-10,40)],key=sum); return '#%02X%02X%02X'%px[len(px)//2]
def write(k,face,note,css,body):
    open(f'{R}/posters/nuri-p{k}/poster.html','w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>누리호 2차 발사의 의의와 미래지향적 국가우주개발의 방향 — 시안 {k}</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{BASE}.sg{{display:flex;gap:30px;font-weight:800}}.over{{white-space:nowrap}}\n{css}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')
FOOT='.foot{left:86px;right:86px;bottom:56px;display:flex;justify-content:flex-end;font-size:24px}'

# ── p1 tonal_3d: 단 분리 순간의 발사체 (2차 발사 = 다음 단계로 넘어감). 글자는 계열의 가장 짙은 색
c=dict(t='#0F766E',s='#45706B',b='#0F4A45')
write(1,'paperlogy','모드 tonal_3d / 단 분리 순간의 발사체 / schemes ok-c4-table(청록→녹색, 사용자 승인 배색) / 글자는 짙은 청록',f"""
.poster{{background:{bottom_color(1)};color:#0F4A45}}.art{{left:0;top:-150px;width:1414px}}
.over{{left:86px;top:84px;padding:8px 26px 9px;background:#0F4A45;border-radius:99px;font-size:20px;font-weight:800;color:#fff}}
h1{{left:86px;top:150px;font-family:"D";font-weight:900;font-size:92px;line-height:1.18;letter-spacing:-.02em}}
.tag{{left:86px;top:520px;width:560px;font-size:32px;font-weight:700;line-height:1.4}}
.wh{{right:86px;top:150px;text-align:right}}.date{{font-family:"D";font-weight:900;font-size:150px;line-height:.95;letter-spacing:-.03em}}
.when{{margin-top:12px;font-size:32px;font-weight:800}}.where{{margin-top:6px;width:380px;margin-left:auto;font-size:24px;font-weight:800;line-height:1.45}}
.prog{{left:86px;right:86px;top:1400px;display:grid;grid-template-columns:1fr 1fr;column-gap:26px}}.prog .col{{background:rgba(255,255,255,.95);border-radius:30px;padding:24px 28px 26px;box-shadow:0 14px 40px rgba(15,74,69,.2);row-gap:12px}}
.prog .l{{font-size:29px}}.prog .topic{{font-size:22px}}
{FOOT}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<div class="ab wh"><p class="date num">6.28</p><p class="when num">{WHEN}</p><p class="where">{VENUE}</p></div>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")

# ── p2 bold_graphic: 큰 숫자 '2'를 세 단으로 잘라 위로 벌림 (2차 = 단 분리)
c=dict(t='#E8643C',s='#CFC6B4',b='#F4E9D5')
write(2,'gothica1','모드 bold_graphic / 숫자 2를 세 단으로 잘라 위로 벌림 / palettes chr-cako1(검정 + 미색 + 주홍) / 효과 없음',f"""
.poster{{background:#111111;color:#F4E9D5}}.art{{left:0;top:0;width:1414px;height:1000px}}
.over{{left:86px;top:978px;font-size:21px;font-weight:800;color:#E8643C}}
.dt{{left:86px;top:150px;font-family:"D";font-weight:900;font-size:120px;line-height:1;letter-spacing:-.04em}}.tm{{left:90px;top:282px;font-size:30px;font-weight:800;line-height:1.4}}.tm span{{display:block;width:300px;font-size:21px;font-weight:600;color:#CFC6B4}}
h1{{left:86px;top:1016px;font-family:"D";font-weight:900;font-size:76px;line-height:1.2;letter-spacing:-.04em}}
.tag{{left:86px;top:1226px;font-size:28px;font-weight:500;color:#CFC6B4}}
.prog{{left:86px;right:86px;top:1304px;border-top:10px solid #F4E9D5;padding-top:24px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:12px}}.prog .l{{font-size:28px}}.prog .topic{{font-size:22px}}
{FOOT}
""",f"""<svg class="ab art" viewBox="0 0 1414 1000" aria-hidden="true"><g fill="#F4E9D5">
<path d="M560 40 H1160 A230 230 0 0 1 1390 270 V300 H1160 V290 A40 40 0 0 0 1120 250 H800 V300 H560 Z"/>
<path d="M800 380 H1390 V440 L1080 700 H800 L1150 440 H800 Z" transform="translate(0 -20)"/>
<path d="M560 760 H900 L800 840 H1390 V960 H560 Z" fill="#E8643C"/></g></svg>
<p class="ab over">{OVER}</p><p class="ab dt num">6.28</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<h1 class="ab">누리호 2차 발사의 의의와<br>미래지향적 국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")

# ── p3 dark_glow: 장노출 사진처럼 한 줄기로 솟는 빛
c=dict(t='#F5B971',s='#C9D2EE',b='#FFFFFF')
write(3,'plex','모드 dark_glow / 장노출로 찍은 듯 솟아오르는 빛의 궤적 / 짙은 남색 + 호박색 빛',f"""
.poster{{background:{bottom_color(3)};color:#fff}}.art{{left:0;top:0;width:1414px}}
.veil{{left:0;top:1170px;width:1414px;height:850px;background:linear-gradient(180deg,rgba(30,42,90,0) 0,{bottom_color(3)} 16%)}}
.over{{left:86px;top:88px;font-size:21px;font-weight:700;color:#F5B971}}
h1{{left:86px;top:136px;font-family:"D";font-weight:700;font-size:94px;line-height:1.2;letter-spacing:-.04em}}
.tag{{left:86px;top:500px;width:560px;font-size:28px;font-weight:500;line-height:1.45;color:#C9D2EE}}
.date{{left:86px;top:640px;font-family:"D";font-weight:700;font-size:132px;line-height:1;letter-spacing:-.04em;color:#F5B971}}
.tm{{left:86px;top:786px;font-size:30px;font-weight:800;line-height:1.4}}.tm span{{display:block;width:560px;font-size:22px;font-weight:500;color:#C9D2EE}}
.prog{{left:86px;right:86px;top:1270px;border-top:2px solid rgba(245,185,113,.6);padding-top:30px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:20px}}.prog .l{{font-size:31px}}.prog .topic{{font-size:24px}}.prog .w,.prog .pl .k{{font-size:21px}}
{FOOT}
""",f"""<img class="ab art" src="assets/art.png" alt=""><div class="ab veil"></div>
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<p class="ab date num">6.28</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")

# ── p4 light_editorial: 종이를 겹겹이 오려 만든 궤도. 제목 서체는 획 사이가 메워지지 않는 Gothic A1 800
c=dict(t='#1F3FA0',s='#4A4A4A',b='#111111')
write(4,'gothica1x','모드 light_editorial / 종이를 겹겹이 오려 만든 궤도 고리 / 미색 + 군청 + 금색 소량',f"""
.poster{{background:#F2EDE6;color:#1F3FA0}}.art{{left:200px;top:-300px;width:1440px}}
.over{{left:86px;top:84px;font-size:20px;font-weight:800}}
h1{{left:82px;top:140px;font-family:"D";font-weight:800;font-size:164px;line-height:1.12;letter-spacing:-.05em}}h1 small{{display:block;margin-top:24px;font-size:68px;line-height:1.22;letter-spacing:-.04em;color:#111}}
.bar{{left:86px;top:770px;width:120px;height:10px;background:#E0A93B}}
.dt{{left:86px;top:812px;font-size:52px;font-weight:800;line-height:1.25}}.dt span{{display:block;font-size:25px;font-weight:600;margin-top:10px;color:#3F5279}}
.tag{{left:86px;top:1080px;font-size:29px;font-weight:600;color:#111}}
.prog{{left:86px;right:86px;top:1190px;border-top:3px solid #1F3FA0;padding-top:28px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px;color:#111}}
.prog .col{{row-gap:30px}}.prog .l{{color:#1F3FA0;font-size:35px}}.prog .topic{{font-size:26px}}.prog .w,.prog .t,.prog .pl .k{{font-size:22px}}
{FOOT}.foot{{color:#1F3FA0}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">누리호<br>2차 발사<small>의의와 미래지향적<br>국가우주개발의 방향</small></h1>
<div class="ab bar"></div><p class="ab dt num">2022. 6. 28.(화)<br>14:00–16:00<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")

# ── p5 flat_illust: 새벽의 발사장이 있는 바닷가 풍경
c=dict(t='#F4D58D',s='#CFE2D8',b='#FFFFFF')
write(5,'gothica1x','모드 flat_illust / 해가 뜨는 바닷가 발사장 풍경(사람 없음) / 짙은 녹색 + 노랑 + 산호 + 민트',f"""
.poster{{background:#1E3B33;color:#fff}}.art{{left:0;top:0;width:1414px}}.ln{{left:0;top:940px;width:1414px;height:6px;background:#F4D58D}}
.over{{left:86px;top:994px;font-size:21px;font-weight:800;color:#8FC0A9}}
h1{{left:86px;top:1034px;font-family:"D";font-weight:800;font-size:66px;line-height:1.22;letter-spacing:-.04em;color:#F4D58D}}
.tag{{left:86px;top:1212px;font-size:26px;font-weight:500;color:#CFE2D8}}
.dt{{right:86px;top:1034px;text-align:right;font-family:"D";font-weight:800;font-size:104px;line-height:1;letter-spacing:-.04em}}.tm{{right:86px;top:1146px;text-align:right;font-size:26px;font-weight:800}}
.prog{{left:86px;right:86px;top:1284px;border-top:3px solid #8FC0A9;padding-top:22px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:11px}}.prog .l{{font-size:27px}}.prog .topic{{font-size:21px}}
{FOOT}.foot{{color:#CFE2D8}}
""",f"""<img class="ab art" src="assets/art.png" alt=""><div class="ab ln"></div>
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의 의의와<br>미래지향적 국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<p class="ab dt num">6.28</p><p class="ab tm num">{WHEN}</p>
<div class="ab prog"><div class="col">{left(c)}<div class="it"><p class="w" style="color:#CFE2D8">{VENUE}</p></div></div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")

# ── p6 photo: 발사 전 새벽의 발사장. 색은 사진에서(새벽 남색 + 수평선의 주황빛)
c=dict(t='#F2B279',s='#CCD6E6',b='#FFFFFF')
write(6,'hahmlet','모드 photo(조건부) / 발사를 앞둔 새벽의 발사대 / 색은 사진에서 추출 / 사진은 생성 이미지',f"""
.poster{{background:#16213A;color:#fff}}.ph{{left:0;top:0;width:1414px;height:1180px;object-fit:cover;object-position:46% 40%}}
.tint{{left:0;top:0;width:1414px;height:1182px;background:linear-gradient(180deg,rgba(22,33,58,.45) 0,rgba(22,33,58,.05) 26%,rgba(22,33,58,.15) 50%,rgba(22,33,58,.9) 82%,#16213A 100%)}}
.date{{right:86px;top:80px;font-family:"D";font-weight:800;font-size:128px;line-height:1;letter-spacing:-.04em;color:#FFFFFF;text-shadow:0 4px 24px rgba(10,15,30,.7)}}
.over{{left:86px;top:776px;font-size:21px;font-weight:800;color:#F2B279;text-shadow:0 2px 12px rgba(10,15,30,.8)}}
h1{{left:86px;top:820px;font-family:"D";font-weight:800;font-size:84px;line-height:1.2;letter-spacing:-.05em;text-shadow:0 6px 30px rgba(10,15,30,.65)}}
.tm{{left:86px;top:1176px;font-size:30px;font-weight:800;color:#F2B279}}.tm span{{font-size:22px;font-weight:500;color:#CCD6E6;margin-left:20px}}
.tag{{left:86px;top:1228px;font-size:26px;font-weight:500;color:#CCD6E6}}
.prog{{left:86px;right:86px;top:1320px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{border-top:3px solid #F2B279;padding-top:24px;row-gap:17px}}.prog .l{{font-size:31px}}.prog .topic{{font-size:24px}}.prog .w,.prog .pl .k{{font-size:21px}}
{FOOT}.foot{{color:#CCD6E6}}
""",f"""<img class="ab ph" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab date num">6.28</p><p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1>
<p class="ab tm num">{WHEN}<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{SIGN}</div>""")
print('6 written')
