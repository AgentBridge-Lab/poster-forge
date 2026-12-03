#!/usr/bin/env python3
"""내용에 맞는 배치 풀이. 글자 수로 판을 고르지 않고, 골격 3종을 조정 비율 r 하나로 풀어 가장 무리 없이 풀리는 판을 고른다.
근거와 한계표: reports/포스터 정보 레이아웃 설계 원리.md  (verdict v25)
  골격 A 전면 그림 / B 제목·그림 띠·정보 / C 낮은 그림 띠 + 정보 2단
  골격 D 글자 조형(그래픽 강조 모드 전용, style skeletons 에 'D' 를 적었을 때만): 판 위쪽 절반이 크게 조립한 글자, 일시·장소는 그 글자의 빈 자리에 끼워 넣고(art.svg 안의 자리 요소), 아래에 제목과 정보 2단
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
    'D': dict(t=(120, 128, 150), d=(48, 56, 64), b=(30, 34, 40), s=(24, 26, 30), img=(700, 900, 1200), mx=(80, 86, 100), mt=(0, 0, 0), mb=(70, 80, 100), g1=(1, 1, 2), g=(1, 1, 2), lh=1.5),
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
.sk-D .flow{padding-top:0}.sk-D .imgbox{container-type:size}.sk-D .l3{column-count:2;column-gap:calc(var(--L)*1.6)}.sk-D .blk{break-inside:auto}.sk-D .slot{position:absolute}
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
    if sk == 'D':      # 글자 조형이 맨 위. 일시·장소(l2)는 조형 안의 자리에 넣는 것이 기본이고, content 에 d_l2=True 를 주면 제목 아래 흐름에 둔다
        return f'<div class="imgbox">{art_html}</div><div class="sp"></div><div class="tg">{tg}</div><div class="sp1"></div><div class="ig">' + (f'{l2}<div class="sp"></div>' if c.get('d_l2') else '') + f'{l3}</div><div class="sp"></div>{ft}'
    if sk == 'A':
        return f'<div class="tg">{tg}</div><div class="free"></div><div class="ig">{l2}' + (f'<div class="sp"></div>{l3}' if l3 else '') + f'</div><div class="sp"></div>{ft}'
    return (f'<div class="tg">{tg}</div><div class="sp1"></div><div class="imgbox">{art_html}</div><div class="sp"></div><div class="ig">{l2}' + (f'<div class="sp"></div>{l3}' if l3 else '') + f'</div><div class="sp"></div>{ft}')


MEASURE_JS = r"""<script>document.fonts.ready.then(function(){const out=[];document.querySelectorAll('.poster').forEach(p=>{const f=p.querySelector('.flow'),h1=p.querySelector('h1');
const hr=document.createRange();hr.selectNodeContents(h1);const lines=new Set([...hr.getClientRects()].map(r=>Math.round(r.top/8))).size;let over=0;f.querySelectorAll('h1,p,.row,.blk').forEach(e=>{if(e.scrollWidth>e.clientWidth+2)over++});
const R=e=>{const r=e.getBoundingClientRect(),o=p.getBoundingClientRect();return [Math.round(r.top-o.top),Math.round(r.bottom-o.top)]};
const o=p.getBoundingClientRect(),tx=[],w=document.createTreeWalker(f,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){if(!n.nodeValue.trim())continue;const g=document.createRange();g.selectNodeContents(n);for(const q of g.getClientRects()){if(q.width>4&&q.height>4)tx.push([Math.round(q.left-o.left),Math.round(q.top-o.top),Math.round(q.width),Math.round(q.height)])}}      /* 상자가 아니라 실제 글줄의 사각형 */
out.push({sk:p.dataset.sk,r:parseFloat(p.dataset.r),H:f.offsetHeight,lines:lines,over:over,tg:R(p.querySelector('.tg')),ig:R(p.querySelector('.ig')),box:R(p.querySelector('.free,.imgbox')),tx:tx})});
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
        tx = [[x, y + (left if y >= best['box'][0] else 0), w, h] for x, y, w, h in best['tx']]      # 남는 높이만큼 아래 글줄이 내려간다
        res[sk] = dict(ok=True, r=best['r'], H=best['H'], img=img, lines=best['lines'], tg=best['tg'], ig=best['ig'], box=best['box'], left=left, tx=tx)
    cand = [(abs(v['r']), 'ABCD'.index(k), k) for k, v in res.items() if v['ok']]
    return res, (min(cand)[2] if cand else None)


def quiet_place(im, tx, base, light_text):
    """그림을 좌우로 뒤집거나 위아래로 옮긴 후보 가운데, 글줄 아래가 가장 조용하고(명도 편차) 글자와 대비가 큰 배치를 고른다.
    생성 그림이 '여기는 비워 달라'는 지시를 다 지키지는 않기 때문에 둔 보정이다(spec/rich.yaml generate.zones)"""
    import statistics
    k = 4; g = im.convert('L'); g = g.resize((1414 // k, round(g.height * 1414 / g.width) // k)); best = None
    for flip in (False, True):
        gg = g.transpose(Image.FLIP_LEFT_RIGHT) if flip else g; px = gg.load()
        lo = max(-150, 2000 - round(im.height * 1414 / im.width) - base); hi = min(150, -base)      # 그림이 판을 다 덮는 범위 안에서만 옮긴다(벗어나면 위아래에 띠가 드러난다)
        for dy in range(lo, hi + 1, 20):
            top = (base + dy) / k; score = 0
            for x, y, w, h in tx:
                vals = [px[i, j] for j in range(max(0, int(y / k - top)), min(gg.height, int((y + h) / k - top) + 1), 2) for i in range(max(0, x // k), min(gg.width, (x + w) // k + 1), 2)]
                if len(vals) < 4:
                    continue
                sd = statistics.pstdev(vals); m = sum(vals) / len(vals); bad = (m / 255) if light_text else (1 - m / 255)      # 밝은 글자 아래가 밝으면, 짙은 글자 아래가 어두우면 불리
                score += (sd + 90 * bad) * (w * h) ** .5
            score += abs(dy) * 6 + (40 if flip else 0)      # 같은 값이면 덜 옮기고 덜 뒤집은 쪽
            if best is None or score < best[2]:
                best = (flip, dy, score)
    return best


def text_zones(fit):
    """글자가 놓이는 두 덩어리(제목 무리, 정보 무리)의 자리. 그림을 2:3 으로 생성해 판을 덮을 때의 그림 좌표(%)와, 그림 지시에 그대로 붙일 문장을 함께 낸다"""
    top0, bot0 = fit['box'][0], fit['box'][0] + fit['img']; ih = 1414 * 1.5; off = (ih - 2000) / 2; Z = {}
    for nm, rects in (('title', [t for t in fit['tx'] if t[1] < top0]), ('info', [t for t in fit['tx'] if t[1] >= top0])):
        if rects:
            x0 = min(t[0] for t in rects); x1 = max(t[0] + t[2] for t in rects); y0 = min(t[1] for t in rects); y1 = max(t[1] + t[3] for t in rects)
            Z[nm] = dict(px=[x0, y0, x1, y1], pct=[max(0, round(x0 / 14.14 - 3)), max(0, round((y0 + off) / ih * 100 - 2)), min(100, round(x1 / 14.14 + 4)), min(100, round((y1 + off) / ih * 100 + 2))])
    def say(z): a = z['pct']; return ("the full width" if (a[0] <= 8 and a[2] >= 90) else f"the left {a[2]}% of the width" if a[0] <= 8 else f"from {a[0]}% to {a[2]}% of the width") + f" between {a[1]}% and {a[3]}% of the height"
    mid = (round((top0 + off) / ih * 100 + 1), round((bot0 + off) / ih * 100 - 1)); zs = [z for z in Z.values()]; right = 100 - max(z['pct'][2] for z in zs)
    if right >= 12:
        where = f"in the right {max(18, right)}% column over the full height and in the middle band from {mid[0]}% to {mid[1]}% of the height"
    else:      # 한쪽 덩어리가 폭을 다 쓰면 그 옆은 비어 있지 않다. 가운데 띠와, 폭이 좁은 덩어리의 오른쪽만 쓴다
        side = [f"in the right {100 - z['pct'][2]}% column between {max(0, z['pct'][1] - 4)}% and {z['pct'][3]}% of the height" for z in zs if 100 - z['pct'][2] >= 16]
        where = f"in the middle band from {mid[0]}% to {mid[1]}% of the height over the full width" + ''.join(' and ' + x for x in side)
    Z['prompt'] = ("TEXT ZONES THAT MUST STAY CALM: " + '; '.join(f"zone {'AB'[i]} is {say(z)}" for i, z in enumerate(zs)) +
                   ". Inside these zones use only the smooth background gradient and very soft, blurred, low-contrast large shapes: no objects, no bright highlights, no lines, no dots, no sparkles there. "
                   f"Put all objects, bright shapes and small decorations elsewhere: {where}. No text, no letters, no logos.")
    return Z


def place_art(sk, fit, art, v):
    """그림 넣기. A: 그림 속 사물의 띠(band)가 글자 없는 구간의 가운데에 오게 세로로 옮긴다. B·C: 그림 띠 안에서 사물이 가운데 오게 잘라 보인다"""
    if not art:
        return '', ''
    if art.get('svg'):
        return '', art['svg']
    if not os.path.isfile(os.path.join(art['dir'], art['src'])):      # 조판을 먼저 풀고 그림은 나중에 만든다. 그림이 아직 없으면 비워 둔다
        return '', ''
    im = Image.open(os.path.join(art['dir'], art['src'])); W, Hh = im.size; y0, y1 = art.get('band', (0, 1)); cy = (y0 + y1) / 2
    if art.get('full'):      # 판 전체를 덮도록 디자인된 배경(글자가 그 위에 올라간다). 골격 B·C 에서는 그림 띠 자리가 글자 없는 창이 된다
        base = round((2000 - 1414 * Hh / W) / 2); flip, dy = False, art.get('dy', 0)
        if art.get('auto'):
            flip, dy, sc_ = quiet_place(im, fit['tx'], base, art.get('light_text', True)); art['_placed'] = dict(flip=flip, dy=dy, score=round(sc_, 1))
        return f'<img class="bgimg" src="{art["src"]}" alt="" style="top:{base + dy}px{";transform:scaleX(-1)" if flip else ""}">', ''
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
    res, sk = solve(d, c, style); overlay = bool((style.get('art') or {}).get('full'))
    line = ' / '.join(f"{k}: r={v['r']:+.1f} 그림 {v['img']}px" if v['ok'] else f"{k}: 탈락({v['why']})" for k, v in res.items())
    print(f"{name}: {line} → {'골격 ' + sk if sk else '풀이 없음'}")
    if not sk:
        json.dump(dict(chosen=None, overlay=overlay, skeletons={k: {a: b for a, b in v_.items() if a != 'tx'} for k, v_ in res.items()}), open(os.path.join(d, 'fit.json'), 'w'), ensure_ascii=False, indent=1)
        return res, None
    fit = res[sk]; v = vals(sk, fit['r']); art = dict(style.get('art') or {}, dir=d) if style.get('art') else None
    bg_img, box_img = place_art(sk, fit, art, v); al = style.get('align', 'left'); tint = ''
    if (sk == 'A' or overlay) and style.get('tint'):
        r_, g_, b_, a_ = style['tint']; t1 = fit['box'][0] + 140; t0 = fit['box'][0] + fit['img'] - 140
        tint = (f'<div class="tint" style="top:0;height:{t1}px;background:linear-gradient(180deg,rgba({r_},{g_},{b_},{a_}) 0,rgba({r_},{g_},{b_},{a_ * .8:.2f}) 62%,rgba({r_},{g_},{b_},0) 100%)"></div>'
                f'<div class="tint" style="top:{t0}px;height:{2000 - t0}px;background:linear-gradient(180deg,rgba({r_},{g_},{b_},0) 0,rgba({r_},{g_},{b_},{a_}) 34%,rgba({r_},{g_},{b_},{min(1, a_ * 1.1):.2f}) 100%)"></div>')
    page = (f'<!doctype html>\n<html lang="ko">\n<meta charset="utf-8">\n<title>{title}</title>\n<!-- bin/fit.py: 골격 {sk}, r={fit["r"]:+.1f}, 그림 {fit["img"]}px -->\n'
            f'<style>\n@page{{size:1414px 2000px;margin:0}}html,body{{width:1414px;height:2000px}}\n{style["face"]}\n{CSS}.poster{{background:{style["bg"]};color:{style["fg"]}}}{style.get("extra_css", "")}</style>\n'
            f'<div class="poster final sk-{sk} al-{al}" style="{css_vars(v)}">\n{bg_img}{tint}<div class="flow">{body(c, sk, box_img)}</div>\n</div>\n</html>\n')
    open(os.path.join(d, 'poster.html'), 'w', encoding='utf-8').write(page)
    json.dump(dict(chosen=sk, overlay=overlay, placed=(art or {}).get('_placed'), zones=text_zones(fit), skeletons={k: {a: b for a, b in v_.items() if a != 'tx'} for k, v_ in res.items()}), open(os.path.join(d, 'fit.json'), 'w'), ensure_ascii=False, indent=1)
    return res, sk
