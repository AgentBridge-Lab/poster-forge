#!/usr/bin/env python3
"""배색 DB 빌드: 공개 배색 데이터 3종 + 사용자 레퍼런스 → 역할 배정 + 대비 검증 → palettes.json
사용: python3 palettes/build.py
역할: ground(바탕) / main(큰 형태·제목 강조) / accent(소면적 강조) / ink(본문 글자)
통과 조건: ink:ground 대비 7 이상, main:ground 3 이상, accent:ground 2 이상, main·accent 가 서로 구분됨"""
import json,re,glob,os,colorsys
D=os.path.dirname(os.path.abspath(__file__)); S=os.path.join(D,'src')
def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def lum(h):
    c=[v/255 for v in rgb(h)]; c=[v/12.92 if v<=.03928 else ((v+.055)/1.055)**2.4 for v in c]
    return .2126*c[0]+.7152*c[1]+.0722*c[2]
def cr(a,b): la,lb=lum(a),lum(b); return (max(la,lb)+.05)/(min(la,lb)+.05)
def dist(a,b): return sum((x-y)**2 for x,y in zip(rgb(a),rgb(b)))**.5
def hls(h): r,g,b=[v/255 for v in rgb(h)]; return colorsys.rgb_to_hls(r,g,b)
def sat(h): return hls(h)[2]
def family(h):
    hh,l,s=hls(h)
    if s<.12 or l<.06 or l>.96: return 'neutral'
    d=hh*360
    for lim,name in ((20,'red'),(45,'orange'),(70,'yellow'),(160,'green'),(200,'teal'),(255,'blue'),(290,'violet'),(335,'pink'),(361,'red')):
        if d<lim: return name
WHITE,BLACK='#FFFFFF','#111111'
def assign(colors,ground):
    """ground 를 정했을 때 나머지 색에 역할을 배정. 조건 미달이면 None"""
    rest=[c for c in colors if c!=ground]
    if not rest: return None
    inks=sorted(rest+[WHITE,BLACK],key=lambda c:-cr(c,ground)); ink=inks[0]
    if cr(ink,ground)<7: return None
    cand=[c for c in rest if c!=ink and cr(c,ground)>=3 and sat(c)>=.25]
    if not cand: cand=[c for c in rest if cr(c,ground)>=3 and sat(c)>=.25]
    if not cand: return None
    main=max(cand,key=lambda c:sat(c)*min(cr(c,ground),6))
    acc=[c for c in rest if c not in(main,ink) and cr(c,ground)>=2 and dist(c,main)>70]
    accent=max(acc,key=sat) if acc else None
    return dict(ground=ground,main=main,accent=accent,ink=ink)
def entry(pid,source,name,colors,roles,evidence):
    g=roles['ground']
    used={roles.get(k) for k in('ground','main','accent','ink')}
    roles=dict(roles); roles['extra']=[c for c in colors if c not in used and dist(c,g)>45]   # 원 조합의 나머지 색: 보조 형태·아트용
    h,l,s=hls(g); sh=lambda dl:'#%02X%02X%02X'%tuple(round(v*255) for v in colorsys.hls_to_rgb(h,max(0,min(1,l+dl)),s))
    roles['ground2']=sh(-.10 if l>.2 else .09)                                                # 바탕 그라데이션용 명도 변형
    e=dict(id=pid,source=source,name=name,colors=colors,roles=roles,evidence=evidence,
      contrast={k:round(cr(roles[k],g),1) for k in('ink','main','accent') if roles.get(k)},
      tags=dict(ground='dark' if lum(g)<.18 else ('light' if lum(g)>.6 else 'mid'),ground_hue=family(g),main_hue=family(roles['main']),
                accent_hue=family(roles['accent']) if roles.get('accent') else None,
                ink_from_palette=roles['ink'] not in (WHITE,BLACK), vivid=sat(roles['main'])>.6))
    return e
out=[]
def variants(prefix,source,name,colors,evidence,grounds=None):
    colors=[c.upper() for c in colors]; seen=set()
    for g in (grounds or colors):
        r=assign(colors,g.upper())
        if not r: continue
        key=(r['ground'],r['main'])
        if key in seen: continue
        seen.add(key); kind='d' if lum(r['ground'])<.18 else ('l' if lum(r['ground'])>.6 else 'm')
        out.append(entry(f"{prefix}-{kind}{len([1 for k in seen])}",source,name,colors,r,evidence))
# 1) Sanzo Wada 배색 사전 (348 조합, MIT 데이터셋)
w=json.load(open(os.path.join(S,'wada_colors.json'))); comb={}
for c in w:
    for k in c['combinations']: comb.setdefault(k,[]).append((c['hex'],c['name']))
for k in sorted(comb):
    cs=comb[k]
    if len(cs)>=3: variants(f"wada{k:03d}",'wada',' / '.join(n for _,n in cs),[h for h,_ in cs],'사람이 고른 조합(1930년대 배색 사전). 역할 배정은 자동')
# 2) nice-color-palettes 상위 200 (ColourLovers 인기순, MIT)
for i,p in enumerate(json.load(open(os.path.join(S,'nice200.json')))):
    variants(f"nice{i+1:03d}",'nice-color-palettes',f"rank {i+1}",p,'커뮤니티 인기순 상위. 역할 배정은 자동')
# 3) chromotome (작가·작품에서 뽑은 배색, 바탕색 지정됨, MIT)
for f in sorted(glob.glob(os.path.join(S,'chromotome','*.js'))):
    t=open(f).read()
    for m in re.finditer(r"name:\s*'([^']+)',\s*colors:\s*\[([^\]]+)\](.*?)\}",t,re.S):
        cols=re.findall(r'#[0-9a-fA-F]{6}',m.group(2)); bg=re.search(r"background:\s*'(#[0-9a-fA-F]{6})'",m.group(3))
        if len(cols)<2: continue
        allc=cols+([bg.group(1)] if bg and bg.group(1).upper() not in [c.upper() for c in cols] else [])
        gs=([bg.group(1)] if bg else [])+[min(cols,key=lum)]
        variants('chr-'+m.group(1).replace('_','-'),'chromotome',m.group(1),allc,'작가가 바탕색까지 지정한 조합. 어두운 바탕 변형은 자동',grounds=gs)
# 4) 사용자가 준 좋은 레퍼런스 (수작업 배정. est=눈으로 추정한 값)
refs=json.load(open(os.path.join(D,'refs_palettes.json')))
for r in refs:
    out.append(entry(r['id'],'user-reference',r['name'],r['colors'],r['roles'],r['evidence']))
json.dump(out,open(os.path.join(D,'palettes.json'),'w'),ensure_ascii=False,indent=1)
from collections import Counter
print('색 개수 분포(원 조합):',dict(sorted(Counter(len(e['colors']) for e in out).items())))
print(len(out),'palettes',dict(Counter(e['source'] for e in out)),dict(Counter(e['tags']['ground'] for e in out)))
