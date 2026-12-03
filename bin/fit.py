#!/usr/bin/env python3
"""내용에 맞는 배치 풀이. 글자 수로 판을 고르지 않고, 골격 3종을 조정 비율 r 하나로 풀어 가장 무리 없이 풀리는 판을 고른다.
근거와 한계표: reports/포스터 정보 레이아웃 설계 원리.md  (verdict v25)
  골격 A 전면 그림 / B 제목·그림 띠·정보 / C 낮은 그림 띠 + 정보 2단
  r = -1(전부 하한) ~ 0(기준) ~ +1(전부 상한). 글자 크기·그림 높이·간격·여백이 r 에 맞춰 함께 늘고 준다.
  r=+1 에서도 판이 남으면 '내용 부족', r=-1 에서도 넘치면 '내용 과다'로 그 골격을 버린다. 남은 것 중 |r| 이 가장 작은 판을 고른다.
  남는 높이는 글자가 아니라 그림(A 는 글자 없는 그림 구간)이 받는다.
쓰는 법(조판 스크립트에서): import fit; res = fit.make(폴더, content, style)   → poster.html, fit.json
content = {over, title:[줄], sub, l2:[(큰 줄, 작은 줄)], l3:[{h, rows:[(시각·이름표, 본문, 덧말)]} | {text, sub}], foot_html}
style   = {bg, fg, acc, soft, face(@font-face css), align('left'|'center'), skeletons('AB'|'C'|'ABC'), art:{src, band:(y0,y1)}, tint:(r,g,b,세기) | None, extra_css}"""
import os, re, json, subprocess, html as H
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# 한계표: (하한, 기준, 상한) px. 간격 g1(제목 무리 뒤)·g(그룹 사이)는 L(= 세부 글자 크기 x 행간)의 배수
TABLE = {
    'A': dict(t=(130, 150, 170), d=(64, 72, 90), b=(36, 40, 48), s=(28, 30, 32), img=(500, 700, 1000), mx=(100, 110, 127), mt=(160, 170, 190), mb=(100, 110, 127), g1=(0, 0, 0), g=(1, 2, 3), lh=1.6),
    'B': dict(t=(124, 140, 160), d=(58, 64, 76), b=(32, 36, 42), s=(24, 28, 30), img=(560, 700, 900), mx=(80, 100, 110), mt=(96, 120, 132), mb=(80, 100, 110), g1=(2, 2, 3), g=(1, 2, 3), lh=1.6),
    'C': dict(t=(120, 124, 140), d=(56, 56, 64), b=(30, 30, 34), s=(24, 24, 26), img=(400, 440, 600), mx=(57, 64, 80), mt=(64, 80, 100), mb=(57, 64, 80), g1=(1, 2, 3), g=(1, 2, 3), lh=1.5),
}
RS = [round(-1 + i * .1, 1) for i in range(21)]


def at(v, r):
    lo, base, hi = v
    return base + r * (hi - base) if r >= 0 else base + r * (base - lo)


def vals(sk, r):
    T = TABLE[sk]; o = {k: at(T[k], r) for k in ('t', 'd', 'b', 's', 'img', 'mx', 'mt', 'mb')}
    o = {k: round(v) for k, v in o.items()}; L = o['b'] * T['lh']
    o['L'] = round(L, 1); o['g1'] = round(int(at(T['g1'], r)) * L); o['g'] = round(max(1, int(at(T['g'], r))) * L); o['lh'] = T['lh']
    return o


def css_vars(v):
    return ';'.join(f'--{k}:{v[k]}px' for k in ('t', 'd', 'b', 's', 'img', 'mx', 'mt', 'mb', 'L', 'g1', 'g')) + f';--lh:{v["lh"]}'


CSS = '''*{box-sizing:border-box;margin:0;padding:0}body{font-family:"Pretendard",sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;word-break:keep-all}
.poster{position:relative;width:1414px;overflow:hidden}.num{font-variant-numeric:tabular-nums lining-nums}
.flow{position:relative;display:flex;flex-direction:column;padding:var(--mt) var(--mx) var(--mb)}
h1{font-family:"D";font-weight:800;font-size:var(--t);line-height:1.2;letter-spacing:-.035em;text-wrap:balance}
.over{font-size:var(--b);font-weight:800;line-height:1.3;margin-bottom:calc(var(--L)*.3)}
.sub{font-family:"D";font-weight:800;font-size:var(--d);line-height:1.3;letter-spacing:-.02em;margin-top:var(--L)}
.l2 .m{font-family:"D";font-weight:800;font-size:var(--d);line-height:1.4;letter-spacing:-.02em}.l2 .e{font-size:var(--b);line-height:1.4;font-weight:600}.l2 .it+.it{margin-top:calc(var(--L)*.5)}
.l3{font-size:var(--b);line-height:var(--lh)}.blk+.blk{margin-top:var(--L)}.blk{break-inside:avoid}
.blk .h{font-size:var(--s);font-weight:800;letter-spacing:.08em;line-height:1.5;margin-bottom:calc(var(--L)*.3)}
.row{display:flex;gap:.8em;break-inside:avoid}.row .k{flex:none;font-weight:700;min-width:5.4em}.row .v{font-weight:700}.row .v i{font-style:normal;display:block;font-weight:500;font-size:var(--s);line-height:1.5}
.txt{font-weight:700}.txt span{display:block;font-weight:500;font-size:var(--s);line-height:1.5}
.ft{display:flex;align-items:center;justify-content:space-between;gap:40px;font-size:var(--s);line-height:1.5;font-weight:700}.ft .g{display:flex;align-items:center;gap:34px}.ft .lb{white-space:nowrap}
.sp1{height:var(--g1);flex:none}.sp{height:var(--g);flex:none}.tg,.ig,.ft{flex:none}
.free{height:var(--img);flex:none}.imgbox{height:var(--img);flex:none;margin:0 calc(var(--mx)*-1);overflow:hidden;position:relative}.imgbox img,.imgbox svg{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.sk-C .l3{column-count:2;column-gap:calc(var(--L)*2)}.sk-C .blk{break-inside:auto}
.al-center .tg,.al-center .l2,.al-center .txt{text-align:center}.al-center .ft{justify-content:center;gap:90px}
.final{height:2000px}.final .flow{height:2000px}.final .free,.final .imgbox{flex:1 1 var(--img);height:auto;min-height:0}
.bgimg{position:absolute;left:0;width:1414px}.tint{position:absolute;left:0;width:1414px}
'''


def body(c, sk, art_html=''):
    e = lambda s: s
    tg = (f'<p class="over">{e(c["over"])}</p>' if c.get('over') else '') + '<h1>' + '<br>'.join(c['title']) + '</h1>' + (f'<p class="sub">{e(c["sub"])}</p>' if c.get('sub') else '')
    l2 = '<div class="l2">' + ''.join(f'<div class="it"><p class="m num">{m}</p>' + (f'<p class="e num">{s}</p>' if s else '') + '</div>' for m, s in c['l2']) + '</div>'
    blks = []
    for b in c.get('l3', []):
        if 'text' in b:
            blks.append(f'<div class="blk txt">{b["text"]}' + (f'<span>{b["sub"]}</span>' if b.get('sub') else '') + '</div>')
        else:
            rows = ''.join(f'<div class="row"><span class="k num">{k}</span><span class="v">{v}' + (f'<i>{d}</i>' if d else '') + '</span></div>' for k, v, d in b['rows'])
            blks.append('<div class="blk">' + (f'<p class="h">{b["h"]}</p>' if b.get('h') else '') + rows + '</div>')
    l3 = f'<div class="l3">{"".join(blks)}</div>' if blks else ''
    ft = f'<div class="ft">{c["foot_html"]}</div>'
    if sk == 'A':
        return f'<div class="tg">{tg}</div><div class="free"></div><div class="ig">{l2}' + (f'<div class="sp"></div>{l3}' if l3 else '') + f'</div><div class="sp"></div>{ft}'
    return (f'<div class="tg">{tg}</div><div class="sp1"></div><div class="imgbox">{art_html}</div><div class="sp"></div><div class="ig">{l2}' + (f'<div class="sp"></div>{l3}' if l3 else '') + f'</div><div class="sp"></div>{ft}')


MEASURE_JS = r"""<script>document.fonts.ready.then(function(){const out=[];document.querySelectorAll('.poster').forEach(p=>{const f=p.querySelector('.flow'),h1=p.querySelector('h1');
const lines=new Set([...h1.getClientRects()].map(r=>Math.round(r.top))).size;let over=0;f.querySelectorAll('h1,p,.row,.blk').forEach(e=>{if(e.scrollWidth>e.clientWidth+2)over++});
const R=e=>{const r=e.getBoundingClientRect(),o=p.getBoundingClientRect();return [Math.round(r.top-o.top),Math.round(r.bottom-o.top)]};
out.push({sk:p.dataset.sk,r:parseFloat(p.dataset.r),H:f.offsetHeight,lines:lines,over:over,tg:R(p.querySelector('.tg')),ig:R(p.querySelector('.ig')),box:R(p.querySelector('.free,.imgbox'))})});
const e=document.createElement('pre');e.id='__fit';e.textContent=JSON.stringify(out);document.body.appendChild(e)})</script>"""


def chrome_dom(path, name):
    return subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={ROOT}/out/.chrome-profile-fit-{name}", "--allow-file-access-from-files",
                           "--hide-scrollbars", "--window-size=1414,2000", "--virtual-time-budget=4000", "--dump-dom", "file://" + path], capture_output=True, text=True).stdout


def solve(d, c, style):
    """골격마다 r 21개를 한 번의 렌더로 재고, 판에 들어가는 가장 큰 r 을 고른다"""
    name = os.path.basename(d); al = style.get('align', 'left'); res = {}
    parts = [f'<!doctype html><html lang="ko"><meta charset="utf-8"><style>{style["face"]}\n{CSS}{style.get("extra_css", "")}</style>']
    for sk in style.get('skeletons', 'ABC'):
        for r in RS:
            parts.append(f'<div class="poster sk-{sk} al-{al}" data-sk="{sk}" data-r="{r}" style="{css_vars(vals(sk, r))}"><div class="flow">{body(c, sk)}</div></div>')
    tmp = os.path.join(d, '_fit_measure.html'); open(tmp, 'w', encoding='utf-8').write(''.join(parts) + MEASURE_JS + '</html>')
    dom = chrome_dom(tmp, name); os.remove(tmp)
    m = re.search(r'<pre id="__fit">(.*?)</pre>', dom, re.S); data = json.loads(H.unescape(m.group(1)))
    for sk in style.get('skeletons', 'ABC'):
        rows = sorted([x for x in data if x['sk'] == sk], key=lambda x: x['r']); T = TABLE[sk]
        ok = [x for x in rows if x['H'] <= 2000 and x['over'] == 0 and x['lines'] <= 3]
        if not ok:
            why = '내용 과다' if rows[0]['H'] > 2000 else ('가로 넘침' if rows[0]['over'] else '제목 4줄 이상')
            res[sk] = dict(ok=False, why=why, H_min=rows[0]['H']); continue
        best = ok[-1]; left = 2000 - best['H']; img = vals(sk, best['r'])['img'] + left
        if img > T['img'][2] * 1.05:
            res[sk] = dict(ok=False, why='내용 부족', r=best['r'], img=img, img_max=T['img'][2]); continue
        res[sk] = dict(ok=True, r=best['r'], H=best['H'], img=img, lines=best['lines'], tg=best['tg'], ig=best['ig'], box=best['box'], left=left)
    cand = [(abs(v['r']), 'ABC'.index(k), k) for k, v in res.items() if v['ok']]
    return res, (min(cand)[2] if cand else None)


def place_art(sk, fit, art, v):
    """그림 넣기. A: 그림 속 사물의 띠(band)가 글자 없는 구간의 가운데에 오게 세로로 옮긴다. B·C: 그림 띠 안에서 사물이 가운데 오게 잘라 보인다"""
    if not art:
        return '', ''
    if art.get('svg'):
        return '', art['svg']
    im = Image.open(os.path.join(art['dir'], art['src'])); W, Hh = im.size; y0, y1 = art.get('band', (0, 1)); cy = (y0 + y1) / 2
    if sk == 'A':
        top0, bot0 = fit['box'][0], fit['box'][0] + fit['img']          # 글자 없는 구간(남는 높이를 받은 뒤)
        # 생성된 사물이 구간보다 크면 그림을 줄인다(0.8배까지). 줄이면 가장자리가 드러나므로 사방을 바탕으로 풀어 준다
        sc = min(1, max(.8, (bot0 - top0) * .97 / ((y1 - y0) * 1414 * Hh / W))); w = round(1414 * sc); ih = w * Hh / W
        top = round((top0 + bot0) / 2 - cy * ih); top = min(0, max(top, round(2000 - ih))) if (sc == 1 and ih >= 2000) else top
        mask = '' if sc == 1 else (';-webkit-mask-image:linear-gradient(90deg,transparent 0,#000 9%,#000 91%,transparent 100%),linear-gradient(180deg,transparent 0,#000 5%,#000 95%,transparent 100%);'
                                   '-webkit-mask-composite:source-in;mask-composite:intersect')
        return f'<img class="bgimg" src="{art["src"]}" alt="" style="top:{top}px;left:{(1414 - w) // 2}px;width:{w}px{mask}">', ''
    ih = 1414 * Hh / W
    bh = fit['img']; p = 0 if ih <= bh else min(1, max(0, (cy * ih - bh / 2) / (ih - bh)))
    return '', f'<img src="{art["src"]}" alt="" style="object-position:50% {p * 100:.1f}%">'


def make(rel, c, style, title='poster'):
    d = os.path.join(ROOT, rel.rstrip('/')); name = os.path.basename(d); os.makedirs(d, exist_ok=True)
    res, sk = solve(d, c, style); json.dump(dict(chosen=sk, skeletons=res), open(os.path.join(d, 'fit.json'), 'w'), ensure_ascii=False, indent=1)
    line = ' / '.join(f"{k}: r={v['r']:+.1f} 그림 {v['img']}px" if v['ok'] else f"{k}: 탈락({v['why']})" for k, v in res.items())
    print(f"{name}: {line} → {'골격 ' + sk if sk else '풀이 없음'}")
    if not sk:
        return res, None
    fit = res[sk]; v = vals(sk, fit['r']); art = dict(style.get('art') or {}, dir=d) if style.get('art') else None
    bg_img, box_img = place_art(sk, fit, art, v); al = style.get('align', 'left'); tint = ''
    if sk == 'A' and style.get('tint'):
        r_, g_, b_, a_ = style['tint']; t1 = fit['box'][0] + 140; t0 = fit['box'][0] + fit['img'] - 140
        tint = (f'<div class="tint" style="top:0;height:{t1}px;background:linear-gradient(180deg,rgba({r_},{g_},{b_},{a_}) 0,rgba({r_},{g_},{b_},{a_ * .8:.2f}) 62%,rgba({r_},{g_},{b_},0) 100%)"></div>'
                f'<div class="tint" style="top:{t0}px;height:{2000 - t0}px;background:linear-gradient(180deg,rgba({r_},{g_},{b_},0) 0,rgba({r_},{g_},{b_},{a_}) 34%,rgba({r_},{g_},{b_},{min(1, a_ * 1.1):.2f}) 100%)"></div>')
    page = (f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>{title}</title>\n<!-- bin/fit.py: 골격 {sk}, r={fit["r"]:+.1f}, 그림 {fit["img"]}px -->\n'
            f'<style>\n@page{{size:1414px 2000px;margin:0}}html,body{{width:1414px;height:2000px}}\n{style["face"]}\n{CSS}.poster{{background:{style["bg"]};color:{style["fg"]}}}{style.get("extra_css", "")}</style>\n'
            f'<div class="poster final sk-{sk} al-{al}" style="{css_vars(v)}">\n{bg_img}{tint}<div class="flow">{body(c, sk, box_img)}</div>\n</div>\n</html>\n')
    open(os.path.join(d, 'poster.html'), 'w', encoding='utf-8').write(page)
    return res, sk
