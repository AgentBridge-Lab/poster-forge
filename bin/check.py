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
/* 웹폰트가 다 불러와진 뒤에 잰다. 그전에 재면 대체 서체 폭으로 측정돼 겹침을 놓친다(verdict v13) */
document.fonts.ready.then(function(){const out=[];const w=document.createTreeWalker(document.querySelector('.poster'),NodeFilter.SHOW_TEXT);
let n;while(n=w.nextNode()){if(!n.nodeValue.trim())continue;const e=n.parentElement,cs=getComputedStyle(e);if(e.closest('[data-art]'))continue;   /* 그림 역할의 글자 조형(일부러 잘라 낸 큰 글자)은 검사 제외 */
 const r=document.createRange();r.selectNodeContents(n);
 for(const b of r.getClientRects()){if(b.width<3||b.height<3)continue;
  out.push({x:b.left,y:b.top,w:b.width,h:b.height,fs:parseFloat(cs.fontSize),fw:parseInt(cs.fontWeight)||400,
            color:cs.webkitTextFillColor&&cs.webkitTextFillColor!=='rgba(0, 0, 0, 0)'?cs.webkitTextFillColor:cs.color,
            clip:cs.webkitBackgroundClip==='text',blur:cs.filter.includes('blur'),h1:!!e.closest('h1'),t:n.nodeValue.trim().slice(0,14)});}}
const p=document.createElement('pre');p.id='__chk';p.textContent=JSON.stringify(out);document.body.appendChild(p);});
</script>"""
HIDE = "<style>.poster *:not([data-art]):not([data-art] *){color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important}</style>"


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
    # 뭉개지는 제목 서체 (획이 굵고 속공간이 좁아 ㄹ·ㅂ 같은 글자가 메워짐. verdict v8, v12)
    for bad, nm in (('blackhansans', 'Black Han Sans'), ('bagelfatone', 'Bagel Fat One'), ('gasoekone', 'Gasoek One')):
        if bad in html.lower():
            issues.append(('서체', f"{nm} 은 큰 제목에서 획이 뭉개져 보임. Gothic A1·Pretendard·Paperlogy·Hahmlet 로 교체", ''))
    # 세로 빈 띠: 글자도 그림도 없는 높이 240px 이상의 띠 (아래 여백 과다, 글자가 가운데에만 몰림. verdict v12)
    rows = sorted((b['y'], b['y'] + b['h']) for b in boxes)
    edges = [(0, 86)] + rows + [(2000 - 60, 2000)]
    cur = edges[0][1]
    for y0, y1 in edges[1:]:
        if y0 - cur >= 240:
            band = bg.crop((60, int(cur) + 10, 1354, int(y0) - 10)).resize((120, max(2, int((y0 - cur) / 12))))
            vals = [0.299 * r + 0.587 * g + 0.114 * bl for r, g, bl in [band.getpixel((i, j)) for j in range(band.height) for i in range(band.width)]]
            if statistics.pstdev(vals) < 14:
                issues.append(('빈띠', f"y {int(cur)}–{int(y0)} ({int(y0 - cur)}px) 에 글자도 그림도 없음. 블록을 다시 배분", ''))
        cur = max(cur, y1)
    # 제목과 다음 글 사이 간격: 제목 글자 크기의 35% 이상 (제목과 내용이 붙어 보임. verdict v12)
    h1 = [b for b in boxes if b.get('h1')]
    if h1:
        hb = max(b['y'] + b['h'] for b in h1); hx0 = min(b['x'] for b in h1); hx1 = max(b['x'] + b['w'] for b in h1); fs = max(b['fs'] for b in h1)
        below = [b for b in boxes if not b.get('h1') and b['y'] >= hb - 4 and b['x'] < hx1 and b['x'] + b['w'] > hx0]
        if below:
            nb = min(below, key=lambda b: b['y'])
            # 글자 상자에는 줄 높이의 위아래 여유가 들어 있어 실제 간격보다 작게 잡힌다
            gap = nb['y'] - hb + (h1[-1]['h'] - fs) / 2 + (nb['h'] - nb['fs']) / 2
            if gap < 0.35 * fs:
                issues.append(('간격', f"제목과 다음 글 사이 {gap:.0f}px (제목 글자 {fs:.0f}px 의 35% = {0.35 * fs:.0f}px 이상 필요)", nb['t']))
    # 로고: 조판 파일에 로고 이미지가 하나도 없으면 알린다(가려 적은 공개용 예시는 예외라 FAIL 로 세지 않음)
    if 'assets/logos/' not in html:
        print(f"      [주의] {name}: 개최기관 로고가 없음. bin/fetchlogo.py 로 공식 홈페이지에서 받았는지, 못 구한 이유를 보고했는지 확인")
    # 글자끼리 겹침
    # 줄 높이의 여유를 빼고 글자 크기(em) 높이로 줄인 상자끼리 비교한다. 2px 이상 겹치면 FAIL
    # (verdict v13: 제목 둘째 줄 끝 글자가 오른쪽 시간 글자와 겹친 것을 이전 기준이 놓쳤다)
    R = [(b['x'], b['y'] + (b['h'] - b['fs']) / 2, b['x'] + b['w'], b['y'] + (b['h'] + b['fs']) / 2, b['t']) for b in boxes]
    for i in range(len(R)):
        for j in range(i + 1, len(R)):
            a, c = R[i], R[j]
            ox, oy = min(a[2], c[2]) - max(a[0], c[0]), min(a[3], c[3]) - max(a[1], c[1])
            if ox <= 2 and oy > 2 and ox > -28 and (boxes[i].get('h1') != boxes[j].get('h1')):
                issues.append(('글자근접', f"제목 글자와 다른 글자가 같은 높이에서 {-ox:.0f}px 거리로 붙어 있음(28px 이상 띄울 것)", f"{a[4]} / {c[4]}"))
            if ox > 2 and oy > 2:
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
