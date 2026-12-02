#!/usr/bin/env python3
"""우주정책포럼 2차 시안 6개(1차와 콘셉트가 겹치지 않게). 모드마다 하나씩, 흔한 도상(불꽃 뿜는 로켓·별·지구)을 피한 콘셉트.
사용: python3 posters/nuri/build.py [--real]  → posters/nuri2-p1..p6/poster.html"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'nuri'))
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
REAL='--real' in sys.argv   # 실제 내용은 posters/nuri/private_content.py (저장소 제외)
A=[('14:00–14:03','개회',None,'사회자',None),('14:03–14:10','환영사',None,'이OO 회장','OO총연합회'),
   ('14:10–14:30','발제 1','누리호 2차 발사의 의의와 미래지향적 국가우주개발','이OO 본부장','OO연구원'),
   ('14:30–14:50','발제 2','미래지향적 우주개발 거버넌스 개편의 이슈와 쟁점','안OO 팀장','OO센터')]
PANEL=[('좌장','이OO 기자','OO일보, OO협회장'),('토론','방OO 교수','OO대 OO학과'),('','권OO 교수','OO대 OO학부'),
       ('','한OO 부문장','OO산업 OO부문'),('','윤OO 교수','OO대 OO학과'),('','김OO 연구위원','OO연구원'),('','김OO 실장','OO진흥원')]
def item(t,l,topic,who,org,c):
    w='' if not who else (f'<p class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{who}</b>'+(f' ({org})' if org else '')+'</p>')
    return f'<div class="it"><p class="h"><span class="l">{l}</span><span class="t num" style="color:{c["t"]}">{t}</span></p>'+(f'<p class="topic">{topic}</p>' if topic else '')+w+'</div>'
def left(c): return ''.join(item(*a,c) for a in A)
def right(c):
    p=''.join(f'<span class="k" style="color:{c["t"]}">{k}</span><span class="w" style="color:{c["s"]}"><b style="color:{c["b"]}">{n}</b> ({o})</span>' for k,n,o in PANEL)
    return f'<div class="it"><p class="h"><span class="l">라운드테이블 토론</span><span class="t num" style="color:{c["t"]}">14:50–15:50</span></p><div class="pl">{p}</div></div>'+item('15:50–16:00','플로어','플로어 질문에 대한 답변 및 토론','사회자',None,c)
OVER='OO총연합회 – OO센터 공동 우주정책포럼'; TAG='항공우주와 미래사회, 정책적 수월성을 어떻게 확보할 것인가?'
WHEN='2022 (화) 14:00–16:00'; VENUE='서울 OO컨벤션센터 12층 OO홀'
SIGN='<span class="sg"><b>OO총연합회</b><b>OO센터</b></span>'
MD='0.0'; YMD='2022. 0. 0.(화)'   # 공개용은 월·일을 0 으로. 실제 날짜는 private_content.py
if REAL: from private_content import A,PANEL,OVER,TAG,WHEN,VENUE,SIGN,MD,YMD
def sign(dark):
    """하단 주최 표기. 공개판은 가린 글자, 실제판(--real)은 private_content.real_sign 이 공식 로고를 넣는다."""
    if not REAL: return SIGN
    from private_content import real_sign
    return real_sign(dark)
def bottom_color(k):
    im=Image.open(f'{R}/posters/nuri2-p{k}/assets/art.png').convert('RGB'); W,H=im.size; px=sorted([im.getpixel((x,H-3)) for x in range(10,W-10,40)],key=sum); return '#%02X%02X%02X'%px[len(px)//2]
def write(k,face,note,css,body):
    open(f'{R}/posters/nuri2-p{k}/poster.html','w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>누리호 2차 발사의 의의와 미래지향적 국가우주개발의 방향 — 시안 {k}</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{BASE}.sg{{display:flex;gap:30px;font-weight:800}}.over{{white-space:nowrap}}\n{css}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')
FOOT='.foot{left:86px;right:86px;bottom:56px;display:flex;justify-content:flex-end;font-size:24px}'


# ── p1 tonal_3d: 하늘에 뜬 작은 섬 위의 발사장 디오라마
c=dict(t='#1D5FB4',s='#3F5878',b='#0E2A55')
write(1,'paperlogy','모드 tonal_3d / 하늘에 뜬 섬 위의 발사장 디오라마(CEED 계열) / 하늘색 그라데이션, 흰 글자 + 짙은 남색',f"""
.poster{{background:{bottom_color(1)};color:#0E2A55}}.art{{left:0;top:-130px;width:1414px}}
.over{{left:86px;top:84px;padding:8px 26px 9px;background:#0E2A55;border-radius:99px;font-size:20px;font-weight:800;color:#fff}}
h1{{left:86px;top:156px;font-family:"D";font-weight:900;font-size:96px;line-height:1.17;letter-spacing:-.02em;color:#0E2A55}}
.tag{{left:86px;top:520px;font-size:31px;font-weight:700;color:#0E2A55}}
.wh{{right:86px;top:156px;text-align:right;color:#0E2A55}}.date{{font-family:"D";font-weight:900;font-size:146px;line-height:.95;letter-spacing:-.03em}}
.when{{margin-top:12px;font-size:31px;font-weight:800}}
.vn{{left:86px;top:1312px;font-size:25px;font-weight:800;color:#0E2A55}}
.prog{{left:86px;right:86px;top:1370px;display:grid;grid-template-columns:1fr 1fr;column-gap:26px}}.prog .col{{background:rgba(255,255,255,.95);border-radius:30px;padding:24px 28px 26px;box-shadow:0 14px 40px rgba(14,42,85,.18);row-gap:12px}}
.prog .l{{font-size:29px}}.prog .topic{{font-size:22px}}
{FOOT}.foot{{color:#0E2A55}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<div class="ab wh"><p class="date num">{MD}</p><p class="when num">{WHEN}</p></div><p class="ab vn">{VENUE}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{sign(False)}</div>""")

# ── p2 bold_graphic: 정식 명칭 KSLV-Ⅱ 를 포스터 폭보다 크게. 주홍 바탕 + 미색 + 검정
c=dict(t='#FFE3C8',s='#FBE2D6',b='#FFFFFF')
write(2,'gothica1','모드 bold_graphic / 누리호의 정식 명칭 KSLV-Ⅱ 를 잘려 나갈 만큼 크게 / 주홍 + 미색 + 먹색 / 효과 없음',f"""
.poster{{background:#AE2D24;color:#fff}}
.big{{left:-30px;top:20px;font-family:"D";font-weight:900;font-size:410px;line-height:.82;letter-spacing:-.06em;color:#F4E9D5;white-space:nowrap}}
.big span{{display:block;color:#1A1A1A}}
.over{{left:86px;top:820px;font-size:21px;font-weight:800;color:#FFE3C8}}
h1{{left:86px;top:860px;font-family:"D";font-weight:900;font-size:78px;line-height:1.2;letter-spacing:-.04em}}
.tag{{left:86px;top:1074px;font-size:28px;font-weight:600;color:#FBE2D6}}
.dt{{right:86px;top:560px;text-align:right;font-family:"D";font-weight:900;font-size:116px;line-height:1;letter-spacing:-.04em;color:#F4E9D5}}
.tm{{right:86px;top:680px;text-align:right;font-size:27px;font-weight:800;color:#F4E9D5}}
.prog{{left:86px;right:86px;top:1160px;border-top:10px solid #1A1A1A;padding-top:26px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:18px}}.prog .l{{font-size:30px}}.prog .topic{{font-size:23px}}.prog .w,.prog .pl .k{{font-size:21px}}
.vn{{left:86px;top:1790px;font-size:23px;font-weight:700;color:#FBE2D6}}
{FOOT}
""",f"""<p class="ab big" data-art="1">KSLV<span>-Ⅱ</span></p>
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의 의의와<br>미래지향적 국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<p class="ab dt num">{MD}</p><p class="ab tm num">{WHEN}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<p class="ab vn">{VENUE}</p>
<div class="ab foot">{sign(True)}</div>""")

# ── p3 dark_glow: 아래에서 올려다본 엔진 노즐 4개, 안쪽에서 번지는 호박색 빛
c=dict(t='#F2B26B',s='#C8D0EA',b='#FFFFFF')
write(3,'plex','모드 dark_glow / 아래에서 올려다본 엔진 노즐 4개 / 짙은 남색 + 호박색 빛',f"""
.poster{{background:{bottom_color(3)};color:#fff}}.art{{left:0;top:-250px;width:1414px}}
.over{{left:86px;top:846px;font-size:21px;font-weight:700;color:#F2B26B}}
h1{{left:86px;top:890px;font-family:"D";font-weight:700;font-size:98px;line-height:1.2;letter-spacing:-.04em}}
.tag{{left:86px;top:1270px;font-size:29px;font-weight:500;color:#C8D0EA}}
.date{{left:86px;top:96px;font-family:"D";font-weight:700;font-size:150px;line-height:1;letter-spacing:-.04em;color:#F2B26B}}
.tm{{left:90px;top:262px;font-size:31px;font-weight:800;line-height:1.45}}.tm span{{display:block;width:520px;font-size:23px;font-weight:500;color:#C8D0EA}}
.prog{{left:86px;right:86px;top:1350px;border-top:2px solid rgba(242,178,107,.6);padding-top:26px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:14px}}.prog .l{{font-size:29px}}.prog .topic{{font-size:22px}}.prog .w,.prog .pl .k{{font-size:21px}}
{FOOT}.foot{{color:#C8D0EA}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab date num">{MD}</p><p class="ab tm num">{WHEN}<span>{VENUE}</span></p>
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{sign(True)}</div>""")

# ── p4 light_editorial: 찢은 종이를 길게 겹쳐 솟아오르는 형태
c=dict(t='#A3301A',s='#4A4A4A',b='#111111')
write(4,'hahmlet','모드 light_editorial / 찢은 종이 띠로 만든 솟아오르는 형태(전시 포스터풍) / 미색 + 코발트 + 주홍 소량 / 명조 제목',f"""
.poster{{background:{bottom_color(4)};color:#14244F}}.art{{left:0;top:0;width:1414px}}
.over{{left:86px;top:84px;font-size:20px;font-weight:800;color:#2350B5}}
h1{{left:82px;top:138px;font-family:"D";font-weight:800;font-size:116px;line-height:1.16;letter-spacing:-.05em}}
.bar{{left:86px;top:574px;width:120px;height:10px;background:#D9482B}}
.tag{{left:86px;top:612px;width:780px;font-size:30px;font-weight:600;line-height:1.45;color:#111}}
.dt{{left:86px;top:738px;font-size:50px;font-weight:800;line-height:1.25}}.dt span{{display:block;font-size:25px;font-weight:600;margin-top:10px;color:#3F5279}}
.prog{{left:86px;top:960px;width:820px;border-top:3px solid #14244F;padding-top:26px;color:#111}}.prog .col{{row-gap:19px}}.prog .l{{color:#2350B5;font-size:31px}}.prog .topic{{font-size:24px}}.prog .w,.prog .pl .k{{font-size:21px}}
.foot{{left:86px;bottom:56px;font-size:24px;color:#14244F;display:flex}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">누리호<br>2차 발사의 의의와<br>국가우주개발의 방향</h1>
<div class="ab bar"></div><p class="ab tag">{TAG}</p>
<p class="ab dt num">{YMD}&nbsp;&nbsp;14:00–16:00<span>{VENUE}</span></p>
<div class="ab prog"><div class="col">{left(c)}{right(c)}</div></div>
<div class="ab foot">{sign(False)}</div>""")

# ── p5 flat_illust: 대기층을 가로지르는 비행 궤적(인포그래픽풍 평면 그림)
c=dict(t='#F2B53B',s='#C9D6EA',b='#FFFFFF')
write(5,'gothica1x','모드 flat_illust / 대기층 띠를 가로지르는 비행 궤적 / 남색 계열 + 겨자색',f"""
.poster{{background:#10224D;color:#fff}}.art{{left:0;top:0;width:1414px}}
.over{{left:86px;top:1000px;font-size:21px;font-weight:800;color:#F2B53B}}
h1{{left:86px;top:1040px;font-family:"D";font-weight:800;font-size:68px;line-height:1.22;letter-spacing:-.04em}}
.tag{{left:86px;top:1222px;font-size:26px;font-weight:500;color:#C9D6EA}}
.dt{{left:86px;top:40px;font-family:"D";font-weight:800;font-size:104px;line-height:1;letter-spacing:-.04em;color:#F2B53B}}.tm{{left:90px;top:156px;font-size:26px;font-weight:800}}
.prog{{left:86px;right:86px;top:1300px;border-top:3px solid #F2B53B;padding-top:24px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{row-gap:15px}}.prog .l{{font-size:28px}}.prog .topic{{font-size:22px}}
{FOOT}.foot{{color:#C9D6EA}}
""",f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">누리호 2차 발사의 의의와<br>미래지향적 국가우주개발의 방향</h1><p class="ab tag">{TAG}</p>
<p class="ab dt num">{MD}</p><p class="ab tm num">{WHEN}</p>
<div class="ab prog"><div class="col">{left(c)}<div class="it"><p class="w" style="color:#C9D6EA">{VENUE}</p></div></div><div class="col">{right(c)}</div></div>
<div class="ab foot">{sign(True)}</div>""")

# ── p6 photo: 해 뜰 무렵 발사대로 옮겨지는 발사체. 색은 사진에서(새벽 주황 + 그림자 남색)
c=dict(t='#F3B27A',s='#D9D2CC',b='#FFFFFF')
write(6,'gothica1x','모드 photo(조건부) / 해 뜰 무렵 발사대로 옮겨지는 발사체 / 색은 사진에서 추출 / 사진은 생성 이미지',f"""
.poster{{background:#1E1C26;color:#fff}}.ph{{left:0;top:0;width:1414px;height:1120px;object-fit:cover;object-position:50% 50%}}
.tint{{left:0;top:0;width:1414px;height:1122px;background:linear-gradient(180deg,rgba(30,28,38,.72) 0,rgba(30,28,38,.05) 30%,rgba(30,28,38,.1) 52%,rgba(30,28,38,.9) 84%,#1E1C26 100%)}}
.over{{left:86px;top:786px;font-size:21px;font-weight:800;color:#F3B27A;text-shadow:0 2px 12px rgba(10,10,20,.8)}}
.date{{right:86px;top:74px;font-family:"D";font-weight:800;font-size:128px;line-height:1;letter-spacing:-.04em;text-shadow:0 4px 24px rgba(10,10,20,.6)}}
h1{{left:86px;top:830px;font-family:"D";font-weight:800;font-size:86px;line-height:1.2;letter-spacing:-.05em;text-shadow:0 6px 30px rgba(10,10,20,.65)}}
.tm{{left:86px;top:1170px;font-size:30px;font-weight:800;color:#F3B27A}}.tm span{{font-size:22px;font-weight:500;color:#D9D2CC;margin-left:20px}}
.tag{{left:86px;top:1222px;font-size:26px;font-weight:500;color:#D9D2CC}}
.prog{{left:86px;right:86px;top:1310px;display:grid;grid-template-columns:1fr 1fr;column-gap:56px}}.prog .col{{border-top:3px solid #F3B27A;padding-top:24px;row-gap:16px}}.prog .l{{font-size:30px}}.prog .topic{{font-size:23px}}
{FOOT}.foot{{color:#D9D2CC}}
""",f"""<img class="ab ph" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab over">{OVER}</p><p class="ab date num">{MD}</p><h1 class="ab">누리호 2차 발사의<br>의의와 미래지향적<br>국가우주개발의 방향</h1>
<p class="ab tm num">{WHEN}<span>{VENUE}</span></p><p class="ab tag">{TAG}</p>
<div class="ab prog"><div class="col">{left(c)}</div><div class="col">{right(c)}</div></div>
<div class="ab foot">{sign(True)}</div>""")
print('6 written')
