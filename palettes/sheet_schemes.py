#!/usr/bin/env python3
"""계열 배색 견본 시트: python3 palettes/sheet_schemes.py <out이름> [id ...]  (생략 시 레퍼런스 8개 + 형별 대표 16개)"""
import json,sys,os,subprocess
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S=json.load(open(os.path.join(R,'palettes','schemes.json'))); by={s['id']:s for s in S}
name=sys.argv[1]; ids=sys.argv[2:] or [s['id'] for s in S if not s['id'].startswith('tw-')]+['tw-blue-light','tw-teal-light','tw-emerald-light','tw-violet-light','tw-orange-light','tw-rose-light',
 'tw-cyan-blend','tw-emerald-blend','tw-indigo-blend','tw-amber-blend','tw-pink-blend','tw-lime-blend','tw-blue-dark','tw-teal-dark','tw-violet-dark','tw-rose-dark']
cards=''
for i,pid in enumerate(ids):
    s=by[pid]; g=s['ground_stops']; a=s['art_tones']; r=s['ramp']
    cards+=f'''<div class="c"><div class="p" style="background:linear-gradient(180deg,{g[0]} 0,{g[1]} 50%,{g[2]} 100%)">
<b class="t" style="text-shadow:0 4px 16px {s['shadow']}66">누리호 2차 발사의<br>의의와 방향</b><span class="d" style="text-shadow:0 4px 16px {s['shadow']}66">6.28</span>
<div class="a"><i style="background:linear-gradient(160deg,{a[0]},{a[2]});box-shadow:0 18px 30px {s['shadow']}55"></i><i class="b" style="background:linear-gradient(160deg,{a[1]},{r[3]});box-shadow:0 14px 24px {s['shadow']}55"></i><i class="k" style="background:{s['accent']}"></i></div>
<div class="pn" style="color:{s['deep']};box-shadow:0 10px 26px {s['shadow']}44"><b>발제 1</b> <span style="color:{r[6]}">14:10–14:30</span><br>이준 본부장 (한국항공우주연구원)</div></div>
<div class="e">{''.join(f'<i style="background:{c}"></i>' for c in r)}</div><p class="n">{i+1}. {s['name']}</p><p class="h">{pid}</p></div>'''
html=f'''<!doctype html><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}body{{width:1640px;background:#DDD;font-family:Pretendard,sans-serif;padding:20px;color:#fff}}
.g{{display:grid;grid-template-columns:repeat(4,1fr);gap:20px}}.p{{position:relative;height:520px;padding:26px;overflow:hidden}}
.t{{display:block;font-size:34px;font-weight:900;line-height:1.2;letter-spacing:-.02em}}.d{{position:absolute;right:24px;top:118px;font-size:66px;font-weight:900;letter-spacing:-.03em}}
.a{{position:absolute;left:0;right:0;top:206px;height:170px}}.a i{{position:absolute;left:92px;top:14px;width:150px;height:150px;border-radius:50%}}
.a .b{{left:190px;top:56px;width:120px;height:104px;border-radius:26px}}.a .k{{left:282px;top:30px;width:34px;height:34px;border-radius:50%}}
.pn{{position:absolute;left:24px;right:24px;bottom:24px;background:rgba(255,255,255,.95);border-radius:18px;padding:14px 18px;font-size:17px;line-height:1.5}}.pn b{{font-size:22px;font-weight:800}}
.e{{display:flex;height:22px}}.e i{{flex:1}}.n{{margin-top:8px;font-size:19px;font-weight:800;color:#111}}.h{{font-size:14px;color:#444}}
</style><div class="g">{cards}</div>'''
hp=os.path.join(R,'out',name+'.html'); open(hp,'w').write(html); rows=-(-len(ids)//4)
subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome","--headless=new","--disable-gpu","--no-first-run",f"--user-data-dir={R}/out/.chrome-profile-sheet","--hide-scrollbars",f"--window-size=1640,{40+rows*626}",f"--screenshot={R}/out/{name}.png","file://"+hp],stderr=subprocess.DEVNULL,check=True)
