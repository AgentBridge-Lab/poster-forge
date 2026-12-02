#!/usr/bin/env python3
"""계열 배색 DB: 한 색상 계열의 단계 + 바탕 그라데이션 지점 + 강조 1색  → palettes/schemes.json
사용: python3 palettes/build_schemes.py
출처: (1) 사용자 레퍼런스 측정값·승인 시안  (2) Tailwind CSS 색 단계표(사람이 조정한 11단계, MIT)에서 규칙으로 조합
형: light(같은 계열 500→200, g04형) / blend(인접 계열 400→400, g03형) / dark(950→800+빛, g02형)"""
import re,json,os
D=os.path.dirname(os.path.abspath(__file__))
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lum(h):
    c=[v/255 for v in rgb(h)]; c=[v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4 for v in c]; return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b): la,lb=lum(a),lum(b); return round((max(la,lb)+.05)/(min(la,lb)+.05),1)
t=open(os.path.join(D,'src','tailwind_colors.js')).read(); TW={}
for m in re.finditer(r"(\w+): \{([^}]+)\}",t):
    st=dict((int(a),b.upper()) for a,b in re.findall(r"(\d+): '(#[0-9a-fA-F]{6})'",m.group(2)))
    if len(st)==11: TW[m.group(1)]=st
WHEEL=['red','orange','amber','yellow','lime','green','emerald','teal','cyan','sky','blue','indigo','violet','purple','fuchsia','pink','rose']
KO=dict(red='빨강',orange='주황',amber='호박',yellow='노랑',lime='연두',green='녹색',emerald='에메랄드',teal='청록',cyan='시안',sky='하늘',blue='파랑',indigo='남색',violet='보라',purple='자주',fuchsia='자홍',pink='분홍',rose='장미')
def accent_for(i): return TW[WHEEL[(i+8)%17]][400]      # 색상환 반대편의 400 단계. 소면적에만
out=[]
def add(pid,name,kind,family,stops,ramp,art,accent,ink,deep,evidence):
    out.append(dict(id=pid,name=name,kind=kind,family=family,ground_stops=stops,ramp=ramp,art_tones=art,accent=accent,ink_on_ground=ink,deep=deep,
        panel='#FFFFFF',shadow=deep,evidence=evidence,
        contrast=dict(ink_vs_ground_top=cr(ink,stops[0]),ink_vs_ground_bottom=cr(ink,stops[-1]),deep_vs_panel=cr(deep,'#FFFFFF')),
        note='흰 글자 대비가 3 미만이면 큰 글자에만 흰색을 쓰고 작은 글자는 deep 색 또는 흰 판 위에' if min(cr(ink,stops[0]),cr(ink,stops[-1]))<3 else ''))
# (1) 사용자 레퍼런스·승인 시안
M=json.load(open(os.path.join(D,'src','ref_gradients_measured.json')))
REF=[('ref-g04-ceed','CEED 컨퍼런스','light',['sky','blue'],[M['g04']['stops'][0],M['g04']['stops'][1],M['g04']['stops'][2]],'sky','#F59E0B','#FFFFFF','#12306B','측정값. 사용자 레퍼런스'),
     ('ref-g03-sipf','서울연구원 정책포럼','blend',['teal','green'],[M['g03']['stops'][0],M['g03']['stops'][2],M['g03']['stops'][3]],'teal','#E0603F','#FFFFFF','#0F4A45','측정값. 사용자 레퍼런스'),
     ('ref-g02-hubtalk','허브토크데이','dark',['blue','cyan'],[M['g02']['stops'][0],M['g02']['stops'][3],M['g02']['stops'][4]],'cyan','#24E3FB','#FFFFFF','#001837','측정값. 사용자 레퍼런스'),
     ('ref-g09-incheon','인천 미래기술 트렌드','blend',['sky','teal'],[M['g09']['stops'][0],M['g09']['stops'][1],M['g09']['stops'][3]],'cyan','#A7F3D0','#FFFFFF','#0C3A55','측정값. 사용자 레퍼런스'),
     ('ref-g08-dgfez','DGFEZ 세미나','dark',['indigo','blue'],['#2B2F8A',M['g08']['stops'][1],M['g08']['stops'][0]],'indigo','#7DD3FC','#FFFFFF','#1B1F5E','측정값(상단 색은 est). 사용자 레퍼런스'),
     ('ref-g12-quantum4','서울퀀텀플랫폼포럼 4회','dark',['indigo','violet'],[M['g12']['stops'][1],M['g12']['stops'][0],M['g12']['stops'][4]],'sky','#6FC3F5','#FFFFFF','#11081B','측정값. 사용자 레퍼런스'),
     ('ok-a4-launch','우주정책포럼 A4(사용자 승인)','light',['blue','sky'],['#529AD4','#6BADDE','#A3DCFC'],'sky','#E8742C','#FFFFFF','#12306B','verdict v6 에서 승인된 시안'),
     ('ok-c4-table','우주정책포럼 C4(사용자 승인)','blend',['teal','green'],['#61C1BF','#6EC090','#7BCB8F'],'teal','#E0603F','#FFFFFF','#0F4A45','verdict v6 에서 승인된 시안')]
for pid,name,kind,fam,stops,rk,acc,ink,deep,ev in REF:
    r=TW[rk]; add(pid,name,kind,fam,stops,[r[k] for k in (50,100,200,300,400,500,600,700,800,900)],[r[50],r[100],r[200]],acc,ink,deep,ev)
# (2) 단계표에서 규칙으로 조합
for i,h in enumerate(WHEEL):
    r=TW[h]; n=TW[WHEEL[(i+1)%17]]; ramp=[r[k] for k in (50,100,200,300,400,500,600,700,800,900)]
    add(f'tw-{h}-light',f'{KO[h]} 밝은 그라데이션','light',[h],[r[500],r[400],r[200]],ramp,['#FFFFFF',r[50],r[100]],accent_for(i),'#FFFFFF',r[900],'색 단계는 사람이 조정한 표, 조합 규칙은 g04 를 본뜬 자동 생성')
    add(f'tw-{h}-blend',f'{KO[h]}→{KO[WHEEL[(i+1)%17]]} 인접 그라데이션','blend',[h,WHEEL[(i+1)%17]],[r[400],n[400],n[300]],ramp,['#FFFFFF',r[50],n[100]],accent_for(i),'#FFFFFF',r[900],'색 단계는 사람이 조정한 표, 조합 규칙은 g03 을 본뜬 자동 생성')
    add(f'tw-{h}-dark',f'{KO[h]} 어두운 그라데이션','dark',[h],[r[950],r[900],r[700]],ramp,[r[200],r[300],r[400]],n[300],'#FFFFFF',r[950],'색 단계는 사람이 조정한 표, 조합 규칙은 g02 를 본뜬 자동 생성')
json.dump(out,open(os.path.join(D,'schemes.json'),'w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(out),'schemes',dict(Counter(s['kind'] for s in out)),'| 흰 글자 대비 3 미만:',sum(1 for s in out if s['note']))
