#!/usr/bin/env python3
"""포스터 측정 검사. 사람이 눈으로 찾던 문제를 렌더 결과에서 먼저 잡는다.
사용: python3 bin/check.py posters/<이름> [posters/<이름> ...]
검사: (1) 글자 아래 바탕이 복잡한가 = 그림 위에 글자가 올라갔는가  (2) 글자와 바탕의 대비
      (3) 최소 글자 크기  (4) 캔버스 가장자리 여백  (5) 글자끼리 겹침
방법: 글자 상자 좌표는 Chrome 에서 DOM 으로 읽고, 글자를 투명하게 한 렌더(바탕+그림만)에서 그 자리의 화소를 잰다."""
import sys, os, re, json, subprocess, statistics
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
JS = r"""<script>
(function(){const out=[];const w=document.createTreeWalker(document.querySelector('.poster'),NodeFilter.SHOW_TEXT);
let n;while(n=w.nextNode()){if(!n.nodeValue.trim())continue;const e=n.parentElement,cs=getComputedStyle(e);
 const r=document.createRange();r.selectNodeContents(n);
 for(const b of r.getClientRects()){if(b.width<3||b.height<3)continue;
  out.push({x:b.left,y:b.top,w:b.width,h:b.height,fs:parseFloat(cs.fontSize),fw:parseInt(cs.fontWeight)||400,
            color:cs.webkitTextFillColor&&cs.webkitTextFillColor!=='rgba(0, 0, 0, 0)'?cs.webkitTextFillColor:cs.color,
            clip:cs.webkitBackgroundClip==='text',blur:cs.filter.includes('blur'),t:n.nodeValue.trim().slice(0,14)});}}
const p=document.createElement('pre');p.id='__chk';p.textContent=JSON.stringify(out);document.body.appendChild(p);})();
</script>"""
HIDE = "<style>.poster *{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}</style>"


def lum(c):
    c = [v / 255 for v in c[:3]]
    c = [v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


def check(rel):
    d = os.path.join(ROOT, rel.rstrip('/'))
    name = os.path.basename(d)
    html = open(os.path.join(d, 'poster.html'), encoding='utf-8').read()
    tmp1, tmp2 = os.path.join(d, '_chk_dom.html'), os.path.join(d, '_chk_bg.html')
    open(tmp1, 'w', encoding='utf-8').write(html.replace('</html>', JS + '</html>'))
    open(tmp2, 'w', encoding='utf-8').write(html.replace('</style>', '</style>' + HIDE, 1))
    common = ["--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={ROOT}/out/.chrome-profile-chk-{name}",
              "--allow-file-access-from-files", "--hide-scrollbars", "--window-size=1414,2000", "--virtual-time-budget=3000"]
    dom = subprocess.run([CHROME, *common, "--dump-dom", "file://" + tmp1], capture_output=True, text=True).stdout
    bg_png = os.path.join(ROOT, 'out', f'{name}_bgonly.png')
    subprocess.run([CHROME, *common, f"--screenshot={bg_png}", "file://" + tmp2], capture_output=True)
    os.remove(tmp1); os.remove(tmp2)
    m = re.search(r'<pre id="__chk">(.*?)</pre>', dom, re.S)
    if not m:
        return name, [('ERROR', 'DOM 을 읽지 못함', '')], 0
    import html as H
    boxes = json.loads(H.unescape(m.group(1)))
    bg = Image.open(bg_png).convert('RGB')
    issues = []
    for b in boxes:
        if b['blur']:
            continue
        x0, y0, x1, y1 = int(b['x']), int(b['y']), int(b['x'] + b['w']), int(b['y'] + b['h'])
        if x0 < 56 or x1 > 1414 - 56 or y1 > 2000 - 36 or y0 < 36:
            issues.append(('여백', f"가장자리에 너무 가까움 ({x0},{y0})–({x1},{y1})", b['t']))
        if b['fs'] < 19:
            issues.append(('크기', f"글자 {b['fs']:.0f}px (최소 19)", b['t']))
        PADX, PADY = 22, 6            # 글자가 그림에 닿을 듯 붙은 경우도 잡기 위해 상자를 조금 넓혀서 잰다
        crop = bg.crop((max(0, x0 - PADX), max(0, y0 - PADY), min(1414, x1 + PADX), min(2000, y1 + PADY)))
        if crop.width < 2 or crop.height < 2:
            continue
        small = crop.resize((max(2, crop.width // 3), max(2, crop.height // 3)))
        px = [small.getpixel((i, j)) for j in range(small.height) for i in range(small.width)]
        # 긴 줄의 끝만 그림에 걸친 경우를 놓치지 않도록 가로 20칸(원본 60px) 단위로 잘라 가장 큰 편차를 쓴다
        sd = 0
        for s in range(0, small.width, 20):
            tile = [0.299 * r + 0.587 * g + 0.114 * bl for j in range(small.height) for r, g, bl in [small.getpixel((i, j)) for i in range(s, min(small.width, s + 20))]]
            if len(tile) > 8:
                sd = max(sd, statistics.pstdev(tile))
        if sd > 26:
            issues.append(('겹침', f"글자 아래나 바로 옆 바탕이 복잡함(명도 편차 {sd:.0f}). 그림과 겹치거나 닿았을 수 있음", b['t']))
        col = [int(float(v)) for v in re.findall(r'[\d.]+', b['color'])[:3]] or [255, 255, 255]
        if b['clip']:
            continue                                   # 그라데이션 채움 글자는 대비 계산 제외
        px.sort(key=lambda p: sum(p)); med = px[len(px) // 2]
        cr = contrast(col, med); big = b['fs'] >= 32 or (b['fs'] >= 24 and b['fw'] >= 700)
        need = 3.0 if big else 4.5
        if cr < need:
            issues.append(('대비', f"{cr:.1f}:1 (기준 {need}) 글자 {b['fs']:.0f}px", b['t']))
    # 글자끼리 겹침
    R = [(b['x'], b['y'], b['x'] + b['w'], b['y'] + b['h'], b['t']) for b in boxes]
    for i in range(len(R)):
        for j in range(i + 1, len(R)):
            a, c = R[i], R[j]
            ox, oy = min(a[2], c[2]) - max(a[0], c[0]), min(a[3], c[3]) - max(a[1], c[1])
            if ox > 6 and oy > 0.45 * min(a[3] - a[1], c[3] - c[1]):
                issues.append(('글자겹침', "두 글자 상자가 겹침", f"{a[4]} / {c[4]}"))
    return name, issues, len(boxes)


if __name__ == '__main__':
    total = 0
    for rel in sys.argv[1:]:
        name, issues, n = check(rel)
        kinds = {}
        for k, _, _ in issues:
            kinds[k] = kinds.get(k, 0) + 1
        print(f"{'PASS' if not issues else 'FAIL'}  {name}  글자 상자 {n}개  " + (' '.join(f'{k} {v}' for k, v in kinds.items()) if issues else ''))
        seen = set()
        for k, msg, t in issues:
            key = (k, t)
            if key in seen:
                continue
            seen.add(key)
            print(f"      [{k}] {t!r}: {msg}")
        total += len(issues)
    sys.exit(1 if total else 0)
