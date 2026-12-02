#!/usr/bin/env python3
"""AI 업무혁신 연구회 오픈세미나 시안 6개 조판. 내용은 brief.yaml on_poster, 기획은 plans.yaml.
사용: python3 posters/ai-seminar/build.py [--real]  → posters/ai-seminar-p1..p6/poster.html
기본은 공개용(사람 이름·소속·메일을 OO 로 가림). --real 은 private_content.py 의 실제 내용으로 조판"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F='file://'+R+'/fonts/'
FACE={'paperlogy':'@font-face{font-family:"D";font-weight:900;src:url("file:///Users/ldh/Library/Fonts/Paperlogy-9Black.ttf")}',
 'gasoek':'@font-face{font-family:"D";font-weight:900;src:url("file:///Users/ldh/Library/Fonts/Paperlogy-9Black.ttf")}@font-face{font-family:"N";src:url("'+F+'gasoekone/GasoekOne-Regular.ttf")}',
 'gothica1':'@font-face{font-family:"D";font-weight:900;src:url("'+F+'gothica1/GothicA1-Black.ttf")}',
 'bhs':'@font-face{font-family:"D";src:url("'+F+'blackhansans/BlackHanSans-Regular.ttf")}',
 'bagel':'@font-face{font-family:"D";src:url("'+F+'bagelfatone/BagelFatOne-Regular.ttf")}',
 'gothica1x':'@font-face{font-family:"D";font-weight:800;src:url("'+F+'gothica1/GothicA1-ExtraBold.ttf")}',
 'hahmlet':'@font-face{font-family:"D";font-weight:100 900;src:url("'+F+'hahmlet/Hahmlet%5Bwght%5D.ttf")}'}
BASE='''@page{size:1414px 2000px;margin:0}*{box-sizing:border-box;margin:0;padding:0}html,body{width:1414px;height:2000px}
body{font-family:"Pretendard",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}
.poster{position:relative;width:1414px;height:2000px;overflow:hidden}.num{font-variant-numeric:tabular-nums lining-nums}.ab{position:absolute}
.talk .lb{display:flex;align-items:baseline;gap:12px;font-size:24px;font-weight:800}.talk .lb span{font-weight:700}
.talk h3{margin-top:8px;font-size:32px;font-weight:800;line-height:1.3;letter-spacing:-.02em;text-wrap:balance}
.talk .sub{margin-top:6px;font-size:23px;font-weight:500;line-height:1.4;letter-spacing:-.01em}
.talk .who{margin-top:14px;font-size:24px;font-weight:800;line-height:1.4}.talk .who span{font-weight:500;font-size:21px;margin-left:6px}
.talk .bio{margin-top:2px;font-size:20px;font-weight:400;line-height:1.5}
.lg{display:flex;gap:38px;align-items:center}.lg .pill{display:flex;gap:30px;align-items:center;background:#fff;border-radius:14px;padding:10px 20px}.bl{filter:blur(7px)}.foot{align-items:center}
.sch{display:grid;grid-template-columns:auto 1fr;column-gap:20px;row-gap:6px;font-size:22px;line-height:1.5}.sch .t{font-weight:700}.sch b{font-weight:800}.sch i{font-style:normal;font-weight:400;font-size:20px}
'''
# 공개용 기본값은 사람 이름·소속·메일을 OO 로 가린 값이다. 실제 내용은 private_content.py (--real)
REAL='--real' in sys.argv
if REAL:
    from private_content import T,INTRO,SP,OVER,CONTACT,LOGOS
else:
    T=[('제1주제','19:10–19:50','AI 연구자가 바라보는 ‘AI for Science’','AI 연구자의 AI for Science 개발 여정','장OO 선임연구원','한국OOOO연구원','OO대학교 OO공학 박사(2026) · 한국OOOO연구원 선임연구원(2020~)'),
       ('제2주제','19:50–20:30','AI 신뢰성 기술과 정책, 어디까지 왔나?','엔터프라이즈 AI부터 최신 멀티 에이전트까지','박OO 책임연구원','OO보안원','OO대학교 OO학부 박사(2026) · OO보안원 책임연구원(2021~)')]
    INTRO='황OO 선임연구원 (한국OO공사 OO연구원)'; SP=['장OO 선임연구원','박OO 책임연구원']; OVER='KIRD · AiFrenz'
    CONTACT='문의&nbsp;&nbsp;황OO 연구회장&nbsp;&nbsp;OOOO@OOOO.com'
    LOGOS=[('kird','svg',46,True),('aifrenz','png',42,True)]   # 개최기관 로고(각 기관 공식 홈페이지에서 받음. 저장소에는 올리지 않음)
def B(s): return s      # 공개용은 이름·소속·메일을 OO 로 가려 적는다(흐림 처리는 쓰지 않음)
def talk(i,c1,c2): l,t,h,s,w,o,b=T[i]; return f'<div class="talk"><p class="lb" style="color:{c1}">{l}<span class="num">{t}</span></p><h3>{h}</h3><p class="sub">{s}</p><p class="who">{B(w)}<span>{B(o)}</span></p><p class="bio" style="color:{c2}">{B(b)}</p></div>'
def sched(c1): return f'<div class="sch"><span class="t num" style="color:{c1}">18:30–19:00</span><span><b>저녁식사 및 네트워킹</b></span><span class="t num" style="color:{c1}">19:00–19:10</span><span><b>오픈세미나 및 AI 업무혁신 연구회 소개</b> <i>{B(INTRO)}</i></span><span class="t num" style="color:{c1}">19:10–19:50</span><span><b>제1주제</b> <i>{B(SP[0])}</i></span><span class="t num" style="color:{c1}">19:50–20:30</span><span><b>제2주제</b> <i>{B(SP[1])}</i></span></div>'
DATE='2026. 7. 23.(목) 18:30–20:30' if REAL else '2026. 0. 0.(목) 18:30–20:30'; MD='7.23' if REAL else '0.0'; YMD='2026. 7. 23.(목)' if REAL else '2026. 0. 0.(목)'   # 공개용은 월·일을 0 으로
VENUE='대전광역시 유성구 도룡동'; AUD='대한민국 과학기술인'; 
LG='../../assets/logos/'
def logos(white):
    def img(d,e,h,wv): return f'<img src="{LG}{d}/logo{"_white" if white and wv else ""}.{e}" alt="" style="height:{h}px">'
    plain=''.join(img(*x) for x in LOGOS if not white or x[3]); boxed=''.join(img(*x) for x in LOGOS if white and not x[3])
    return f'<span class="lg">{plain}{"<span class=pill>"+boxed+"</span>" if boxed else ""}</span>'
def bottom_color(k):
    im=Image.open(f'{R}/posters/ai-seminar-p{k}/assets/art.png').convert('RGB'); W,H=im.size; px=sorted([im.getpixel((x,H-3)) for x in range(10,W-10,40)],key=sum); return '#%02X%02X%02X'%px[len(px)//2]
def write(k,face,note,css,body):
    open(f'{R}/posters/ai-seminar-p{k}/poster.html','w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>AI 업무혁신 연구회 오픈세미나 — 시안 {k}</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{BASE}{css}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')

# ── p1 tonal_3d: 주황 그라데이션 + 3D 정물
write(1,'paperlogy','모드 tonal_3d / 저녁의 실험대(플라스크+방패) / schemes tw-orange-light / 흰 글자는 큰 제목·날짜에만',f'''
.poster{{background:{bottom_color(1)};color:#7C2D12}}.art{{left:-113px;top:-392px;width:1640px}}
.over{{left:86px;top:84px;padding:7px 22px 8px;border:2px solid #fff;border-radius:99px;font-size:22px;font-weight:800;color:#fff}}
h1{{left:86px;top:150px;font-family:"D";font-weight:900;font-size:124px;line-height:1.12;letter-spacing:-.02em;color:#fff;text-shadow:0 8px 30px rgba(154,52,18,.45)}}
.when{{left:86px;top:452px;font-size:46px;font-weight:800;color:#fff;text-shadow:0 4px 18px rgba(154,52,18,.5)}}
.where{{left:86px;top:520px;font-size:28px;font-weight:700;color:#fff;text-shadow:0 3px 14px rgba(154,52,18,.55)}}
.cards{{left:86px;right:86px;top:1262px;display:grid;grid-template-columns:1fr 1fr;gap:26px}}
.cards .talk{{background:rgba(255,255,255,.95);border-radius:30px;padding:28px 30px 30px;box-shadow:0 14px 40px rgba(154,52,18,.25)}}
.s{{left:86px;right:86px;top:1690px}}.foot{{left:86px;right:86px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;font-weight:700}}.foot .sg{{display:flex;gap:30px;font-weight:800}}
''',f'''<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{B(OVER)}</p><h1 class="ab">AI 업무혁신 연구회<br>오픈세미나</h1>
<p class="ab when num">{DATE}</p><p class="ab where">{VENUE}&nbsp;&nbsp;|&nbsp;&nbsp;{AUD}</p>
<div class="ab cards">{talk(0,'#C2410C','#9A3412')}{talk(1,'#C2410C','#9A3412')}</div>
<div class="ab s">{sched('#9A3412')}</div>
<div class="ab foot"><span>{CONTACT}</span>{logos(False)}</div>''')

# ── p2 bold_graphic: 노랑 바탕 + 'AI' 글자 조형 (A=화살, I=입력 커서)
write(2,'paperlogy','모드 bold_graphic / AI 글자 조형: A=위로 솟는 화살, I=입력 커서 / palettes ref-g16-si30(서울연구 30년의 색, verdict v8 로 교체) / 글자 효과 없음','''
.poster{background:linear-gradient(180deg,#018AC8 0,#018AC8 55%,#0A7BB5 100%);color:#fff}.art{left:0;top:0;width:1414px;height:960px}
.yr{left:652px;top:196px;font-size:34px;font-weight:800}.dt{left:644px;top:228px;font-family:"D";font-weight:900;font-size:136px;line-height:1.05;color:#FE996D;letter-spacing:-.03em}
.tm{left:652px;top:380px;font-size:34px;font-weight:800;line-height:1.35}
h1{left:86px;top:1010px;font-family:"D";font-weight:900;font-size:84px;line-height:1.15;letter-spacing:-.02em;white-space:nowrap}
.meta{left:86px;top:1124px;font-size:28px;font-weight:700}.meta b{font-weight:900;color:#FFD9C7;margin-right:14px}
.cols{left:86px;right:86px;top:1206px;border-top:12px solid #EFEFEF;padding-top:30px;display:grid;grid-template-columns:1fr 1fr;gap:56px}
.s{left:86px;right:86px;top:1650px;border-top:3px solid rgba(255,255,255,.7);padding-top:22px}.foot{left:86px;right:86px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;font-weight:700}
''',f'''<svg class="ab art" viewBox="0 0 1414 960" role="img" aria-label="AI">
<path d="M430 20 L900 930 H612 L560 790 H300 L248 930 H-40 Z M430 430 L352 640 H508 Z" fill="#EFEFEF" fill-rule="evenodd"/>
<path d="M430 20 L548 248 H312 Z" fill="#59BBF1"/>
<rect x="1030" y="20" width="190" height="910" fill="#EFEFEF"/><rect x="930" y="20" width="390" height="120" fill="#EFEFEF"/><rect x="930" y="810" width="390" height="120" fill="#EFEFEF"/>
<rect x="1030" y="140" width="190" height="60" fill="#59BBF1"/></svg>
<p class="ab yr num">2026</p><p class="ab dt num">{MD}</p><p class="ab tm num">(목)<br>18:30–20:30</p>
<h1 class="ab">AI 업무혁신 연구회 오픈세미나</h1>
<p class="ab meta"><b>{B(OVER)}</b>{VENUE}&nbsp;&nbsp;|&nbsp;&nbsp;{AUD}</p>
<div class="ab cols">{talk(0,'#FFD9C7','#E3F3FB')}{talk(1,'#FFD9C7','#E3F3FB')}</div>
<div class="ab s">{sched('#FFD9C7')}</div>
<div class="ab foot"><span>{CONTACT}</span>{logos(True)}</div>''')

# ── p3 dark_glow: 짙은 청록 + 빛나는 구
write(3,'gothica1','모드 dark_glow / 빛나는 핵을 감싼 투명한 막 / schemes tw-teal-dark / 좌 글자, 우 아트','''
.poster{background:#0F766E;color:#fff}.art{left:-40px;top:-190px;width:1720px}
.over{left:86px;top:92px;font-size:22px;font-weight:800;color:#5EEAD4;letter-spacing:.06em}
h1{left:86px;top:140px;font-family:"D";font-weight:900;font-size:98px;line-height:1.18;letter-spacing:-.03em}
.dt{left:86px;top:560px;font-family:"D";font-weight:900;font-size:128px;line-height:1;color:#99F6E4;letter-spacing:-.03em}
.tm{left:86px;top:700px;font-size:34px;font-weight:800;line-height:1.4}.tm span{display:block;font-size:24px;font-weight:500;color:#CCFBF1}
.talks{left:86px;top:860px;width:470px;display:grid;row-gap:36px}.talk .sub,.talk .who span{color:#CCFBF1}.talks .talk h3{font-size:30px}.talks .who span{display:block;margin-left:0}
.bt{left:86px;width:880px;top:1590px;padding-top:26px}.bt::before{content:'';position:absolute;left:0;top:0;width:470px;border-top:2px solid rgba(153,246,228,.5)}
.foot{left:86px;right:86px;bottom:56px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;color:#CCFBF1}.foot .sg{display:flex;gap:30px;font-weight:800;color:#fff}
''',f'''<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{B(OVER)}</p><h1 class="ab">AI 업무혁신<br>연구회<br>오픈세미나</h1>
<p class="ab dt num">{MD}</p><p class="ab tm num">2026 (목) 18:30–20:30<span>{VENUE} · {AUD}</span></p>
<div class="ab talks">{talk(0,'#5EEAD4','#99F6E4')}{talk(1,'#5EEAD4','#99F6E4')}</div>
<div class="ab bt">{sched('#5EEAD4')}</div>
<div class="ab foot"><span>{CONTACT}</span>{logos(True)}</div>''')

# ── p4 light_editorial: 미색 + 아주 큰 제목 + 흐름
write(4,'bhs','모드 light_editorial / 제목이 곧 그림, 옆으로 흐름 그래픽 / palettes chr-cc245-l1 / 글자 효과 없음','''
.poster{background:#F6F4ED;color:#0D4A4E}.art{left:0;top:-60px;width:1414px}
.over{left:86px;top:80px;font-size:22px;font-weight:800;letter-spacing:.06em}
h1{left:80px;top:138px;font-family:"D";font-size:178px;line-height:1.06;letter-spacing:-.01em}h1 small{display:block;margin-top:-1px;font-size:84px;line-height:1.15}
/* 제목 줄 사이 간격은 실측으로 46px 로 통일, 묶음 사이는 그 2배(92px) */
.bar{left:86px;top:680px;width:120px;height:10px;background:#FF947B}
.dt{left:86px;top:723px;font-size:54px;font-weight:800;line-height:1.25;letter-spacing:-.01em}.dt span{display:block;font-size:26px;font-weight:600;margin-top:10px;color:#3C6E71}
.talks{left:86px;top:948px;width:640px;display:grid;row-gap:46px;color:#111}.talk h3{color:#0D4A4E}
.bt{left:86px;top:1560px;width:640px;border-top:3px solid #0D4A4E;padding-top:24px;color:#111}
.foot{left:86px;bottom:52px;width:640px;font-size:21px;font-weight:600;line-height:1.6;color:#111;display:grid;row-gap:18px}
''',f'''<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{B(OVER)}</p><h1 class="ab">AI<br>업무혁신<small>연구회 오픈세미나</small></h1>
<div class="ab bar"></div><p class="ab dt num">{YMD}<br>18:30–20:30<span>{VENUE} · {AUD}</span></p>
<div class="ab talks">{talk(0,'#B8442A','#3C6E71')}{talk(1,'#B8442A','#3C6E71')}</div>
<div class="ab bt">{sched('#0D4A4E')}</div>
<div class="ab foot">{logos(False)}<span>{CONTACT}</span></div>''')

# ── p5 flat_illust: 짙은 녹색 + 평면 삽화 띠
write(5,'gothica1x','모드 flat_illust / 노트북 화면이 작업대 / palettes wada189-d1 / 상단 삽화 띠 + 하단 2단','''
.poster{background:#253122;color:#fff}.art{left:0;top:0;width:1414px}
.ln{left:0;top:943px;width:1414px;height:6px;background:#F8ED43}
.over{left:86px;top:1000px;font-size:22px;font-weight:800;color:#62C6BF;letter-spacing:.06em}
h1{left:86px;top:1040px;font-family:"D";font-weight:800;font-size:96px;line-height:1.2;letter-spacing:-.03em;color:#F8ED43}
.dt{left:86px;top:1440px;font-family:"D";font-weight:800;font-size:120px;line-height:1;letter-spacing:-.03em;color:#fff}
.tm{left:86px;top:1576px;font-size:32px;font-weight:800;line-height:1.4}.tm span{display:block;font-size:23px;font-weight:500;color:#CFE9E5}
.talks{left:760px;right:86px;top:1004px;display:grid;row-gap:40px}.talk .sub,.talk .who span{color:#CFE9E5}
.bt{left:760px;right:86px;top:1560px;border-top:3px solid #62C6BF;padding-top:22px}.sch{font-size:21px}.sch i{font-size:19px;display:block}
.foot{left:86px;right:86px;bottom:52px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#CFE9E5}.foot .sg{display:flex;gap:30px;font-weight:800;color:#fff}
''',f'''<img class="ab art" src="assets/art.png" alt=""><div class="ab ln"></div>
<p class="ab over">{B(OVER)}</p><h1 class="ab">AI 업무혁신<br>연구회<br>오픈세미나</h1>
<p class="ab dt num">{MD}</p><p class="ab tm num">2026 (목) 18:30–20:30<span>{VENUE} · {AUD}</span></p>
<div class="ab talks">{talk(0,'#62C6BF','#A9D9D4')}{talk(1,'#62C6BF','#A9D9D4')}</div>
<div class="ab bt">{sched('#F8ED43')}</div>
<div class="ab foot"><span>{CONTACT}</span>{logos(True)}</div>''')

# ── p6 photo: 사진의 색(해질녘 파랑 + 스탠드 불빛)에서 뽑은 한 계열. 제목은 사진 아래쪽 어두운 번짐 위에
write(6,'hahmlet','모드 photo(조건부) / 저녁의 세미나 자리 / 색은 사진에서 추출: 해질녘 남색 #18233F~#5D79A5 + 불빛 호박색 #E9A65B / 사진은 생성 이미지(실제 사진 받으면 교체)','''
.poster{background:#141D36;color:#fff}.ph{left:0;top:0;width:1414px;height:1120px;object-fit:cover;object-position:46% 30%}
.tint{left:0;top:0;width:1414px;height:1122px;background:linear-gradient(180deg,rgba(20,29,54,.42) 0,rgba(20,29,54,.05) 26%,rgba(20,29,54,.12) 48%,rgba(20,29,54,.86) 80%,#141D36 100%)}
.over{left:86px;top:86px;font-size:22px;font-weight:800;color:#fff;letter-spacing:.06em;text-shadow:0 2px 12px rgba(10,15,30,.7)}
h1{left:86px;top:820px;font-family:"D";font-weight:800;font-size:112px;line-height:1.16;letter-spacing:-.04em;text-shadow:0 6px 30px rgba(10,15,30,.6)}
.dt{right:86px;top:86px;text-align:right;font-family:"D";font-weight:800;font-size:120px;line-height:1;letter-spacing:-.04em;color:#F3B670;text-shadow:0 4px 24px rgba(10,15,30,.65)}
.tm{left:86px;top:1108px;font-size:34px;font-weight:800;line-height:1.4;color:#F3B670}.tm span{font-size:25px;font-weight:500;color:#DCE3F2;margin-left:22px}
.cols{left:86px;right:86px;top:1206px;display:grid;grid-template-columns:1fr 1fr;gap:56px}.cols .talk{border-top:3px solid #F3B670;padding-top:24px}.talk .sub,.talk .who span{color:#DCE3F2}
.bt{left:86px;right:86px;top:1640px;border-top:1px solid rgba(220,227,242,.45);padding-top:24px}
.foot{left:86px;right:86px;bottom:52px;display:flex;justify-content:space-between;font-size:21px;font-weight:600;color:#DCE3F2}
''',f'''<img class="ab ph" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab over">{B(OVER)}</p><p class="ab dt num">{MD}</p>
<h1 class="ab">AI 업무혁신 연구회<br>오픈세미나</h1>
<p class="ab tm num">2026 (목) 18:30–20:30<span>{VENUE} · {AUD}</span></p>
<div class="ab cols">{talk(0,'#F3B670','#B9C4DC')}{talk(1,'#F3B670','#B9C4DC')}</div>
<div class="ab bt">{sched('#F3B670')}</div>
<div class="ab foot"><span>{CONTACT}</span>{logos(True)}</div>''')
print('6 written')
