#!/usr/bin/env python3
"""기관 톤에 맞춘 예시: KIRD 지식 웨비나 시안 6개 조판. 브랜드 키트(brands/kird)의 색 단계만 쓴다.
사용: python3 bin/brand.py kird && python3 posters/kird-webinar/build.py [--real] → posters/kird-webinar-p1..p6/poster.html
기본은 공개용(사람 이름·소속·부서·전화는 OO/0, 회차와 날짜의 월·일은 0). --real 은 private_content.py 의 실제 내용으로 조판.
brands/kird 는 저장소에 없다(로고는 기관의 것). 양식 brands/_template/brand.json 으로 만들고 bin/brand.py 를 돌리면 ramp.json 이 생긴다."""
import os, sys, json, re
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = 'file://' + R + '/fonts/'
RP = json.load(open(R + '/brands/kird/ramp.json')); B = {int(k): v for k, v in RP['primary'].items()}; G = {int(k): v for k, v in RP['secondary'].items()}
# 제목 서체는 bin/fontmatch.py 로 고른다: KIRD 로고타입과 가장 닮은 서체 = IBM Plex Sans KR Bold (겹침 0.80). 굵기도 로고타입에 맞춰 700.
# 굵기가 모자란 만큼은 크기로 채우고, 시안끼리의 차이는 서체가 아니라 줄 수·크기 대비·굵기 짝(300/500/700)으로 낸다
PX = F + 'ibmplexsanskr/IBMPlexSansKR-'
ONE = ''.join(f'@font-face{{font-family:"D";font-weight:{w};src:url("{PX}{n}.ttf")}}' for w, n in ((300, 'Light'), (500, 'Medium'), (700, 'Bold')))
FACE = {k: ONE for k in ('paperlogy', 'gothica1', 'gothica1x', 'pretendard')}
BASE = '''@page{size:1414px 2000px;margin:0}*{box-sizing:border-box;margin:0;padding:0}html,body{width:1414px;height:2000px}
body{font-family:"Pretendard",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}
.poster{position:relative;width:1414px;height:2000px;overflow:hidden}.num{font-variant-numeric:tabular-nums lining-nums}.ab{position:absolute}
.hd{font-size:22px;font-weight:800;letter-spacing:.08em;margin-bottom:14px}
.pg{display:grid;grid-template-columns:auto 1fr;column-gap:22px;row-gap:10px;font-size:24px;line-height:1.5}.pg .t{font-weight:700}.pg b{font-weight:800}.pg ul{list-style:none}
.pg li{padding-left:16px;text-indent:-16px;font-weight:600}.pg li::before{content:"·";display:inline-block;width:16px;text-indent:0;font-weight:800}
.inf{display:grid;grid-template-columns:auto 1fr;column-gap:22px;row-gap:8px;font-size:24px;line-height:1.5}.inf dt{font-weight:800}.inf dd{font-weight:500}
.sp{display:flex;gap:48px}.sp p{font-size:31px;font-weight:800;line-height:1.35}.sp span{display:block;font-size:22px;font-weight:500}
.ap{display:grid;grid-template-columns:repeat(3,1fr);column-gap:32px;font-size:23px;font-weight:500;line-height:1.5}.ap b{display:block;font-family:"D";font-weight:900;font-size:44px;line-height:1.1;margin-bottom:8px}
.apv{display:grid;grid-template-columns:auto 1fr;column-gap:14px;row-gap:6px;font-size:23px;font-weight:500;line-height:1.5}.apv b{font-weight:900}
.ai{font-size:19px;font-weight:500}.foot{align-items:flex-end}.foot .c{font-size:22px;font-weight:700;line-height:1.6}
'''
OVER = '제00회 지식 웨비나'; H1 = ['딥페이크 탐지 기술의', '현재와 미래']; MD = '0.0'; TM = '15:00–17:00'; YMD = '2026. 0. 0.(목)'
HOW = '줌/Webex를 활용한 실시간 원격 세미나'; AUD = '산·학·연 과학기술분야 종사자'; FEE = '무료 (1시간 이상 수강 시 ‘참가증’ 발급)'
SPK = [('정OO 교수', 'OO대학교'), ('조OO 책임연구원', '한국OOOO연구원')]
PRG = [('15:00–16:00', ['생성형 AI와 딥페이크의 진화', '음성 딥페이크 탐지 기술', '영상 딥페이크 탐지 기술과 활용', '딥페이크 대응 기술의 미래와 연구개발 인사이트']),
       ('16:00–16:30', '사전질의 응답'), ('16:30–17:00', '참여자 토론 및 현장질의')]
APP = ['알파캠퍼스(www.alpha-campus.kr) 커뮤니티 – 세미나 신청', '세미나 신청 시 ‘사전질문’ 작성(선택)', '행사 당일 신청자에게 참여 링크 발송']
CONTACT = '문의&nbsp;&nbsp;국가과학기술인력개발원 OOOO실<br>양OO 연구원 (000-000-0000)'
if '--real' in sys.argv:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from private_content import OVER, MD, YMD, SPK, CONTACT
AI = '배경 이미지는 생성형 AI를 활용하여 제작되었습니다.'       # KIRD 기존 포스터의 관례(brands/kird/brand.json tone.conventions)


def prog(c1, hd=True):
    rows = ''.join(f'<span class="t num" style="color:{c1}">{t}</span>' + (f'<ul>{"".join("<li>" + x + "</li>" for x in v)}</ul>' if isinstance(v, list) else f'<span><b>{v}</b></span>') for t, v in PRG)
    return (f'<p class="hd" style="color:{c1}">PROGRAM</p>' if hd else '') + f'<div class="pg">{rows}</div>'


def info(c1, when=False):
    rows = ([('일시', f'{YMD} {TM}')] if when else []) + [('대상', AUD), ('방법', HOW), ('참가비', FEE)]
    return '<dl class="inf">' + ''.join(f'<dt style="color:{c1}">{a}</dt><dd>{b}</dd>' for a, b in rows) + '</dl>'


def spk(c2): return '<div class="sp">' + ''.join(f'<p>{n}<span style="color:{c2}">{o}</span></p>' for n, o in SPK) + '</div>'
def app(c1): return f'<p class="hd" style="color:{c1}">신청방법</p><div class="ap">' + ''.join(f'<p><b class="num" style="color:{c1}">0{i + 1}</b>{x}</p>' for i, x in enumerate(APP)) + '</div>'
def appv(c1): return f'<p class="hd" style="color:{c1}">신청방법</p><div class="apv">' + ''.join(f'<b class="num" style="color:{c1}">{i + 1}</b><span>{x}</span>' for i, x in enumerate(APP)) + '</div>'
def logo(white, h=48): return f'<img src="../../brands/kird/logo{"_white" if white else ""}.svg" alt="KIRD" style="height:{h}px">'
def foot(white, ai=True): return f'<div class="ab foot"><p class="c">{CONTACT}{"<span class=ai><br>" + AI + "</span>" if ai else ""}</p>{logo(white)}</div>'


def px(k, x, y):
    im = Image.open(f'{R}/posters/kird-webinar-p{k}/assets/art.png').convert('RGB'); W, H = im.size
    return '#%02X%02X%02X' % im.getpixel((min(W - 8, int(x * W)), min(H - 8, int(y * H))))


def TW(c): return re.sub(r'(font-family:"D";font-weight:)\d+', r'\g<1>700', c)      # 제목 서체는 로고타입 굵기(700)로 통일


def write(k, face, note, css, body):
    open(f'{R}/posters/kird-webinar-p{k}/poster.html', 'w').write(f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>KIRD 지식 웨비나(예시) — 시안 {k}</title>\n<!-- {note} -->\n<style>\n{FACE[face]}\n{TW(BASE + css)}</style>\n<div class="poster">\n{body}\n</div>\n</html>\n')


FOOT = 'left:86px;right:86px;bottom:56px;display:flex;justify-content:space-between'

# ── p1 tonal_3d: 기관 파랑 그라데이션 + 가면을 들추니 드러나는 블록 얼굴
write(1, 'paperlogy', '모드 tonal_3d / 가면 아래가 조각(블록)으로 드러난다 / KIRD 파랑 한 계열, 연두는 블록 하나 / 흰 글자는 위쪽 짙은 구역에만', f"""
.poster{{background:{px(1, .5, 1)};color:{B[900]}}}.art{{left:0;top:-190px;width:1414px}}
.tint{{left:0;top:0;width:1414px;height:560px;background:linear-gradient(180deg,rgba(27,67,98,.55) 0,rgba(27,67,98,.42) 60%,rgba(27,67,98,0) 100%)}}
.over{{left:86px;top:84px;font-size:26px;font-weight:800;color:#fff;letter-spacing:.02em}}
h1{{left:86px;top:126px;font-family:"D";font-weight:900;font-size:110px;line-height:1.16;letter-spacing:-.035em;color:#fff;text-shadow:0 8px 30px rgba(13,33,48,.35)}}
.when{{left:86px;top:412px;font-size:46px;font-weight:800;color:#fff}}
.cards{{left:86px;right:86px;top:1284px;display:grid;grid-template-columns:1.15fr 1fr;gap:24px}}
.card{{background:rgba(255,255,255,.96);border-radius:28px;padding:24px 30px 26px;box-shadow:0 14px 40px rgba(35,87,128,.2)}}.card .inf{{margin-top:22px;font-size:22px}}.card .pg{{font-size:23px;row-gap:8px}}
.a{{left:86px;right:86px;top:1666px}}.a .ap b{{display:inline;font-size:30px;margin-right:10px}}.a .ap{{font-size:22px}}
.foot{{{FOOT};bottom:48px}}.foot .c{{font-size:21px}}
""", f"""<img class="ab art" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab over">{OVER}</p><h1 class="ab">{H1[0]}<br>{H1[1]}</h1>
<p class="ab when num">{YMD} {TM}</p>
<div class="ab cards"><div class="card">{prog(B[600])}</div><div class="card"><p class="hd" style="color:{B[600]}">연사</p>{spk(B[700])}{info(B[600])}</div></div>
<div class="ab a">{app(B[700])}</div>
{foot(False)}""")

# ── p2 bold_graphic: 짙은 기관 파랑 + 가로로 썰려 어긋난 큰 글자 FAKE (한 띠만 연두)
SL = [(0, 24, 0, B[50]), (24, 42, 54, B[50]), (42, 60, -38, G[500]), (60, 80, 30, B[50]), (80, 100, 0, B[50])]
hero = ''.join(f'<span style="clip-path:inset({a}% -200px {100 - b}% -200px);transform:translateX({dx}px);color:{c}">FAKE</span>' for a, b, dx, c in SL)
write(2, 'paperlogy', '모드 bold_graphic / FAKE 를 가로로 썰어 어긋나게: 조작된 영상 / KIRD 파랑 700 단계 + 연두 한 띠 / 글자 효과 없음', f"""
.poster{{background:{B[700]};color:#fff}}
.hero{{left:66px;top:30px;width:1290px;height:560px;font-family:"D";font-weight:900;font-size:486px;line-height:560px;letter-spacing:-.04em;white-space:nowrap}}.hero span{{position:absolute;left:0;top:0}}
.over{{left:86px;top:640px;font-size:26px;font-weight:800;color:{G[300]};letter-spacing:.02em}}
h1{{left:86px;top:684px;font-family:"D";font-weight:900;font-size:86px;line-height:1.15;letter-spacing:-.04em;white-space:nowrap}}
.dr{{left:80px;top:838px;display:flex;gap:46px}}.dt{{font-family:"D";font-weight:900;font-size:160px;line-height:1;color:{G[500]};letter-spacing:-.03em}}
.tm{{margin-top:14px;font-size:40px;font-weight:800;line-height:1.42}}.tm span{{display:block;font-size:27px;font-weight:600;color:{B[200]}}}
.cols{{left:86px;right:86px;top:1070px;border-top:12px solid {B[50]};padding-top:30px;display:grid;grid-template-columns:1.15fr 1fr;gap:56px}}.cols .inf{{margin-top:26px}}.sp span{{color:{B[200]}}}
.a{{left:86px;right:86px;top:1500px;border-top:3px solid rgba(255,255,255,.55);padding-top:26px}}
.foot{{{FOOT};color:{B[100]}}}
""", f"""<p class="ab hero" data-art aria-hidden="true">{hero}</p>
<p class="ab over">{OVER}</p><h1 class="ab">{H1[0]} {H1[1]}</h1>
<div class="ab dr"><p class="dt num">{MD}</p><p class="tm num">2026 (목) {TM}<span>{HOW}</span></p></div>
<div class="ab cols"><div>{prog(G[300])}</div><div><p class="hd" style="color:{G[300]}">연사</p>{spk(B[200])}{info(G[300])}</div></div>
<div class="ab a">{app(G[300])}</div>
{foot(True, ai=False)}""")

# ── p3 dark_glow: 짙은 남색 + 유리 막대로 된 음성 파형, 가운데 몇 개만 연두로 빛난다(탐지된 구간)
write(3, 'gothica1', '모드 dark_glow / 음성 파형에서 조작된 구간만 연두로 / KIRD 파랑의 어두운 단계 + 연두 강조 / 파형 띠가 가운데를 가로지름', f"""
.poster{{background:{px(3, .02, 1)};color:#fff}}.art{{left:0;top:-140px;width:1414px}}
.over{{left:86px;top:90px;font-size:26px;font-weight:800;color:{B[300]};letter-spacing:.02em}}
h1{{left:86px;top:136px;font-family:"D";font-weight:900;font-size:112px;line-height:1.16;letter-spacing:-.04em}}h1 i{{font-style:normal;font-weight:300}}
.dr{{left:80px;top:446px;display:flex;gap:44px}}.dt{{font-family:"D";font-weight:900;font-size:140px;line-height:1;color:{G[500]};letter-spacing:-.03em}}
.tm{{margin-top:10px;font-size:38px;font-weight:800;line-height:1.42}}.tm span{{display:block;font-size:26px;font-weight:500;color:{B[200]}}}
.cols{{left:86px;right:86px;top:1196px;display:grid;grid-template-columns:1.15fr 1fr;gap:56px}}.cols>div{{border-top:3px solid {B[400]};padding-top:24px}}.cols .inf{{margin-top:26px}}.sp span{{color:{B[200]}}}
.a{{left:86px;right:86px;top:1570px;border-top:1px solid rgba(193,220,241,.45);padding-top:24px}}
.foot{{{FOOT};color:{B[200]}}}
""", f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab"><i>{H1[0]}</i><br>{H1[1]}</h1>
<div class="ab dr"><p class="dt num">{MD}</p><p class="tm num">2026 (목) {TM}<span>{HOW}</span></p></div>
<div class="ab cols"><div>{prog(B[300])}</div><div><p class="hd" style="color:{B[300]}">연사</p>{spk(B[200])}{info(B[300])}</div></div>
<div class="ab a">{app(G[400])}</div>
{foot(True)}""")

# ── p4 light_editorial: 아주 옅은 파랑 종이 + 큰 제목 + 띠로 잘라 어긋나게 붙인 옆얼굴
write(4, 'paperlogy', '모드 light_editorial / 띠로 잘라 어긋나게 붙인 옆얼굴(조작된 얼굴) / KIRD 파랑 종이 + 연두 한 띠 / 글자 효과 없음', f"""
.poster{{background:{px(4, .02, .5)};color:{B[950]}}}.art{{left:0;top:-60px;width:1414px}}
.over{{left:86px;top:84px;font-size:26px;font-weight:800;color:{B[600]};letter-spacing:.02em}}
h1{{left:82px;top:134px;font-family:"D";font-weight:900;font-size:118px;line-height:1.13;letter-spacing:-.04em;color:{B[600]}}}
.bar{{left:86px;top:566px;width:120px;height:10px;background:{G[500]}}}
.dt{{left:86px;top:606px;font-size:50px;font-weight:800;line-height:1.25;letter-spacing:-.01em;color:{B[800]}}}
.col{{left:86px;top:786px;width:600px;display:grid;row-gap:50px}}.col>div+div{{border-top:3px solid {B[600]};padding-top:24px}}.col .inf{{margin-top:22px}}.sp{{gap:36px}}.sp p{{font-size:29px}}
.foot{{left:86px;bottom:52px;width:600px;display:grid;row-gap:18px}}.foot .c{{font-size:21px}}
""", f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">딥페이크<br>탐지 기술의<br>{H1[1]}</h1>
<div class="ab bar"></div><p class="ab dt num">{YMD}<br>{TM}</p>
<div class="ab col"><div>{spk(B[700])}{info(B[600])}</div><div>{prog(B[600])}</div><div>{appv(B[600])}</div></div>
<div class="ab foot">{logo(False)}<p class="c">{CONTACT}<span class="ai"><br>{AI}</span></p></div>""")

# ── p5 flat_illust: 위는 옅은 연두 바탕의 평면 삽화(같은 얼굴들 사이에서 조작본을 돋보기로 찾는다), 아래는 짙은 파랑 면
write(5, 'gothica1x', '모드 flat_illust / 같은 화면 다섯 중 조작본 하나를 돋보기로 / KIRD 연두 옅은 단계 + 파랑, 아래는 파랑 900 / 상단 삽화 + 하단 2단', f"""
.poster{{background:{B[900]};color:#fff}}.art{{left:0;top:0;width:1414px}}
.over{{left:86px;top:996px;font-size:26px;font-weight:800;color:{G[400]};letter-spacing:.02em}}
h1{{left:86px;top:1042px;font-family:"D";font-weight:800;font-size:90px;line-height:1.2;letter-spacing:-.04em;color:{G[500]}}}
.dt{{right:86px;top:1034px;text-align:right;font-family:"D";font-weight:800;font-size:128px;line-height:1;letter-spacing:-.03em}}
.tm{{right:86px;top:1172px;text-align:right;font-size:32px;font-weight:800;line-height:1.4}}
.cols{{left:86px;right:86px;top:1300px;display:grid;grid-template-columns:1.15fr 1fr;gap:56px}}.cols>div{{border-top:3px solid {G[500]};padding-top:22px}}.cols .inf{{margin-top:24px;font-size:23px}}.sp span{{color:{B[200]}}}.pg{{font-size:23px;row-gap:8px}}
.a{{left:86px;right:86px;top:1634px;border-top:1px solid rgba(193,220,241,.45);padding-top:20px}}.a .ap b{{display:inline;font-size:30px;margin-right:10px}}.a .ap{{font-size:22px}}
.foot{{{FOOT};bottom:48px;color:{B[200]}}}.foot .c{{font-size:21px}}
""", f"""<img class="ab art" src="assets/art.png" alt="">
<p class="ab over">{OVER}</p><h1 class="ab">{H1[0]}<br>{H1[1]}</h1>
<p class="ab dt num">{MD}</p><p class="ab tm num">2026 (목) {TM}</p>
<div class="ab cols"><div>{prog(G[400])}</div><div><p class="hd" style="color:{G[400]}">연사</p>{spk(B[200])}{info(G[400])}</div></div>
<div class="ab a">{app(G[400])}</div>
{foot(True)}""")

# ── p6 photo: 헤드폰을 쓰고 영상과 음성 파형을 살피는 연구자의 뒷모습. 색은 사진의 차가운 파랑 = 기관 파랑 계열
DK = B[950]            # 사진 아래를 검정이 아니라 기관 파랑의 가장 어두운 단계로 잇는다
rgb = ','.join(str(int(DK[i:i + 2], 16)) for i in (1, 3, 5))
write(6, 'pretendard', '모드 photo / 영상·음성을 살피는 연구자의 뒷모습 / 사진의 파랑이 기관 파랑 계열 / 사진은 생성 이미지', f"""
.poster{{background:{DK};color:#fff}}.ph{{left:0;top:0;width:1414px;height:1100px;object-fit:cover;object-position:50% 40%}}
.tint{{left:0;top:0;width:1414px;height:1102px;background:linear-gradient(180deg,rgba({rgb},.25) 0,rgba({rgb},.05) 30%,rgba({rgb},.3) 52%,rgba({rgb},.94) 76%,{DK} 100%)}}
.over{{left:86px;top:752px;font-size:26px;font-weight:800;color:{B[200]};letter-spacing:.02em}}
h1{{left:86px;top:800px;font-family:"D";font-weight:900;font-size:136px;line-height:1.14;letter-spacing:-.04em;text-shadow:0 6px 30px rgba(5,12,20,.7)}}h1 i{{display:block;font-style:normal;font-weight:500;font-size:66px;line-height:1.3;letter-spacing:-.03em}}
.tm{{left:86px;top:1082px;font-size:40px;font-weight:800;line-height:1.4;color:{G[400]}}}
.cols{{left:86px;right:86px;top:1186px;display:grid;grid-template-columns:1.15fr 1fr;gap:56px}}.cols>div{{border-top:3px solid {B[400]};padding-top:24px}}.cols .inf{{margin-top:26px}}.sp span{{color:{B[200]}}}
.a{{left:86px;right:86px;top:1560px;border-top:1px solid rgba(193,220,241,.45);padding-top:24px}}
.foot{{{FOOT};color:{B[200]}}}
""", f"""<img class="ab ph" src="assets/art.png" alt=""><div class="ab tint"></div>
<p class="ab over">{OVER}</p><h1 class="ab"><i>{H1[0]}</i>{H1[1]}</h1>
<p class="ab tm num">{YMD} {TM}</p>
<div class="ab cols"><div>{prog(B[300])}</div><div><p class="hd" style="color:{B[300]}">연사</p>{spk(B[200])}{info(B[300])}</div></div>
<div class="ab a">{app(G[400])}</div>
{foot(True)}""")
print('6 written')
