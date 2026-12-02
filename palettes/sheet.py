#!/usr/bin/env python3
"""배색 견본 시트: python3 palettes/sheet.py <out이름> <id> <id> ...  → out/<이름>.png
id 를 생략하면 자동 추천(바탕 색상·명도가 서로 다른 16개)"""
import json,sys,os,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=json.load(open(os.path.join(R,'palettes','palettes.json'))); by={p['id']:p for p in P}
name=sys.argv[1]; ids=sys.argv[2:]
if not ids:
    def ok(p): t=p['tags']; return p['roles'].get('accent') and t['ground']!='mid' and p['contrast']['main']>=3.5 and t['ground_hue']!=t['main_hue']
    picks=[p for p in P if p['source']=='user-reference' and p['id'] in('ref-g06-ntis','ref-g16-si30','ref-g20-tta','ref-g19-healthcare')]
    for src,n in(('chromotome',6),('wada',6)):
        seen=set((p['tags']['ground'],p['tags']['ground_hue'],p['tags']['main_hue']) for p in picks); c=0
        for p in P:
            if p['source']!=src or not ok(p): continue
            k=(p['tags']['ground'],p['tags']['ground_hue'],p['tags']['main_hue'])
            if k in seen or any(q['tags']['ground_hue']==k[1] and q['tags']['ground']==k[0] for q in picks[-n:] if q['source']==src): continue
            seen.add(k); picks.append(p); c+=1
            if c==n: break
    ids=[p['id'] for p in picks]
cards=''
for i,pid in enumerate(ids):
    p=by[pid]; r=p['roles']; a=r.get('accent') or r['main']
    cards+=f'''<div class="c"><div class="p" style="background:{r['ground']};color:{r['ink']}">
<div class="s" style="background:{r['main']}"></div><div class="s2" style="background:{a}"></div>
<b class="t">누리호 2차 발사의<br>의의와 방향</b><span class="d" style="color:{a}">6.28</span>
<span class="x">14:10–14:30 <b style="color:{r['main']}">발제 1</b><br>이준 본부장 (한국항공우주연구원)</span></div>
<p class="n">{i+1}. {pid}</p><p class="h">{r['ground']} {r['main']} {a} {r['ink']}</p></div>'''
    ex=''.join(f'<i style="background:{c}"></i>' for c in [r['ground2']]+r.get('extra',[]))
    cards=cards.replace('<span class="x">'+chr(1),'') if False else cards[:cards.rfind('<p class="n">')]+f'<div class="e">{ex}</div>'+cards[cards.rfind('<p class="n">'):]
html=f'''<!doctype html><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1640px;background:#DDD;font-family:Pretendard,sans-serif;padding:20px}}
.g{{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}}.p{{position:relative;height:500px;padding:28px;overflow:hidden}}
.s{{position:absolute;left:0;top:0;width:62%;height:150px}}.s2{{position:absolute;right:28px;top:44px;width:74px;height:74px;border-radius:50%}}
.t{{position:absolute;left:28px;top:186px;font-size:36px;font-weight:900;line-height:1.2;letter-spacing:-.02em}}
.d{{position:absolute;left:26px;top:290px;font-size:86px;font-weight:900;letter-spacing:-.03em}}
.x{{position:absolute;left:28px;bottom:26px;font-size:19px;line-height:1.5}}.x b{{font-weight:800}}
.e{{display:flex;height:34px}}.e i{{flex:1}}.e i:first-child{{flex:0 0 25%}}
.n{{margin-top:8px;font-size:20px;font-weight:800;color:#111}}.h{{font-size:15px;color:#444;font-variant-numeric:tabular-nums}}
</style><div class="g">{cards}</div>'''
os.makedirs(os.path.join(R,'out'),exist_ok=True); hp=os.path.join(R,'out',name+'.html'); open(hp,'w').write(html)
rows=-(-len(ids)//4); H=40+rows*624
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","--headless=new","--disable-gpu","--no-first-run",f"--user-data-dir={R}/out/.chrome-profile-sheet","--hide-scrollbars",f"--window-size=1640,{H}",f"--screenshot={R}/out/{name}.png","file://"+hp],stderr=subprocess.DEVNULL,check=True)
print(' '.join(ids))
