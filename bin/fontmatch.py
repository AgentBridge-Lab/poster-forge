#!/usr/bin/env python3
"""기관에 전용 서체가 없을 때, 로고타입(로고의 글자 부분)과 가장 닮은 서체를 가진 서체 가운데서 측정으로 고른다.
사용: python3 bin/fontmatch.py <로고 이미지> "<로고에 적힌 글자>" [--out out/_fontmatch.png]
방법: 로고에서 무채색의 짙은 화소(글자)만 남기고, 후보 서체로 같은 글자를 찍어 같은 상자에 맞춘 뒤 겹치는 정도(IoU)를 잰다.
      잉크 비율(획 굵기), 가로세로 비도 함께 보여 준다. 사람이 고르는 것이 아니라 에이전트가 이 결과로 정한다(spec/brand.yaml type)."""
import sys, os, glob, argparse, colorsys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser('~/Library/Fonts')
LOW = 0.65       # 이보다 낮으면 '닮은 서체 없음'으로 본다. KIRD 로고타입 1위가 0.80, 같은 글자를 명조로 찍으면 0.3~0.4


def candidates():
    c = []
    for f in sorted(glob.glob(HOME + '/Pretendard-*.otf') + glob.glob(HOME + '/Paperlogy-*.ttf') + glob.glob(ROOT + '/fonts/*/*.ttf')):
        nm = os.path.splitext(os.path.basename(f))[0]
        if '[wght]' in nm:
            for w in (400, 600, 800):
                c.append((f"{nm.replace('[wght]', '')}-{w}", f, w))
        else:
            c.append((nm, f, None))
    return c


def rasterize_svg(path):
    """SVG 로고는 Chrome 으로 흰 바탕에 크게 찍어 PNG 로 만든다"""
    import subprocess, re
    d = open(path, errors='ignore').read(); vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', d); w, h = (float(vb.group(1)), float(vb.group(2))) if vb else (400, 100)
    W = 2000; Hh = round(W * h / w); tmp = os.path.join(ROOT, 'out', '_fontmatch_src'); os.makedirs(os.path.dirname(tmp), exist_ok=True)
    open(tmp + '.html', 'w').write(f'<body style="margin:0;background:#fff"><img src="file://{os.path.abspath(path)}" style="width:{W}px;height:{Hh}px;display:block"></body>')
    subprocess.run(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={ROOT}/out/.chrome-profile-misc",
                    "--allow-file-access-from-files", "--hide-scrollbars", f"--window-size={W},{Hh}", f"--screenshot={tmp}.png", f"file://{tmp}.html"], capture_output=True)
    return tmp + '.png'


def ink_from_logo(path):
    """글자만 남긴다: 무채색(채도 낮음)이고 짙은 화소. 색이 있는 심벌은 빠진다"""
    if path.lower().endswith('.svg'):
        path = rasterize_svg(path)
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg.convert('RGB')
    m = Image.new('L', im.size, 0); px = im.load(); mp = m.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = px[x, y]; h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            if v < .45 and s < .35:
                mp[x, y] = 255
    return m.crop(m.getbbox())


def ink_from_font(f, w, text, H=400):
    font = ImageFont.truetype(f, H)
    if w:
        font.set_variation_by_axes([w])
    box = font.getbbox(text); im = Image.new('L', (box[2] + 40, box[3] + 40), 0); ImageDraw.Draw(im).text((20, 20), text, font=font, fill=255)
    return im.crop(im.getbbox())


def norm(m, size=(900, 110)):
    return m.resize(size, Image.LANCZOS).point(lambda v: 255 if v > 110 else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('logo'); ap.add_argument('text'); ap.add_argument('--out', default=os.path.join(ROOT, 'out', '_fontmatch.png'))
    a = ap.parse_args(); L = ink_from_logo(a.logo); la = L.width / L.height; Ln = norm(L); lb = Ln.tobytes(); lr = lb.count(b'\xff') / len(lb); rows = []
    for nm, f, w in candidates():
        try:
            m = ink_from_font(f, w, a.text)
        except Exception:
            continue
        n = norm(m); nb = n.tobytes(); inter = sum(1 for p, q in zip(lb, nb) if p and q); union = sum(1 for p, q in zip(lb, nb) if p or q)
        rows.append((inter / union, nm, nb.count(b'\xff') / len(nb), m.width / m.height, n))
    rows.sort(key=lambda r: -r[0])
    print(f"로고타입: 잉크 비율 {lr:.3f}, 가로세로 비 {la:.2f}")
    for iou, nm, ink, asp, _ in rows:
        print(f"  {iou:.3f}  {nm:28s} 잉크 {ink:.3f} ({(ink / lr - 1) * 100:+.0f}%)  가로세로 비 {asp:.2f} ({(asp / la - 1) * 100:+.0f}%)")
    top = rows[:6]; sh = Image.new('L', (940, 20 + 130 * (len(top) + 1)), 255); sh.paste(Image.eval(Ln, lambda v: 255 - v), (20, 20))
    for i, r in enumerate(top):
        sh.paste(Image.eval(r[4], lambda v: 255 - v), (20, 20 + 130 * (i + 1)))
    sh.save(a.out); print('견본:', a.out, '(맨 위가 로고타입, 아래로 닮은 순서)')
    if rows[0][0] < LOW:
        print(f"[주의] 가장 닮은 서체의 겹침이 {rows[0][0]:.2f} 로 낮다(기준 {LOW}). 로고타입이 따로 그린 도안이라 닮은 서체가 없다는 뜻이다. "
              "이 결과로 제목 서체를 정하지 말고 기관 홈페이지 본문 서체(없으면 Pretendard)를 Bold 이상으로 쓴다")
