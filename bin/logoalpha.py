#!/usr/bin/env python3
"""흰 배경으로만 제공되는 기관 로고(JPG 등)의 배경을 지워 투명 PNG 로 만든다. 로고의 모양과 색은 그대로 둔다.
사용: python3 bin/logoalpha.py <로고 이미지> <출력.png> [--white-from "#012B49"]
방법: 화소마다 '흰색에서 얼마나 먼가'를 재고, 둘레의 가장 짙은 색(로고의 본래 색)에 견준 비율을 불투명도로 쓴다.
      안쪽 화소는 원래 색을 그대로 두고, 가장자리(흰색과 섞인 화소)만 본래 색 + 부분 투명으로 바꿔 짙은 바탕에서 흰 테가 생기지 않게 한다.
--white-from: 짙은 바탕용 흰색판 만들기. 지정한 색에 가까운 부분만 흰색으로 바꾸고 나머지 색(예: 빨간 심벌)은 둔다.
      기관이 같은 구성의 흰색판을 공식으로 두고 있을 때만 쓴다(없는 변형을 지어내지 않는다). 공식 흰색판 파일을 구할 수 있으면 그것이 우선이다.
한계: 로고에 아주 옅은 색(연회색 글자 등)이 있으면 그 부분이 반투명해진다. 그런 로고는 [주의]를 낸다."""
import sys, argparse
from PIL import Image, ImageFilter, ImageChops


def run(src, dst, white_from=None):
    im = Image.open(src).convert('RGB'); W, H = im.size
    inv = ImageChops.invert(im); r, g, b = inv.split(); D = ImageChops.lighter(ImageChops.lighter(r, g), b)          # 흰색에서의 거리(0~255)
    E = Image.merge('RGB', [c.filter(ImageFilter.MinFilter(7)) for c in im.split()])                                  # 둘레의 가장 짙은 색 = 로고 본래 색
    Ei = ImageChops.invert(E); er, eg, eb = Ei.split(); DS = ImageChops.lighter(ImageChops.lighter(er, eg), eb)
    px, pe, pd, ps = im.load(), E.load(), D.load(), DS.load(); out = Image.new('RGBA', (W, H)); po = out.load(); light = solid = 0
    wf = tuple(int(white_from[i:i + 2], 16) for i in (1, 3, 5)) if white_from else None
    for y in range(H):
        for x in range(W):
            d, ds = pd[x, y], ps[x, y]
            if d < 6 or ds < 12:
                po[x, y] = (255, 255, 255, 0); continue
            a = min(1.0, d / ds); col = px[x, y] if a > .97 else pe[x, y]
            if a > .97:
                solid += 1; light += d < 70
            if wf and sum(abs(col[i] - wf[i]) for i in range(3)) < 150:
                col = (255, 255, 255)
            po[x, y] = (*col, round(a * 255))
    bb = out.getbbox(); pad = 6; out = out.crop((max(0, bb[0] - pad), max(0, bb[1] - pad), min(W, bb[2] + pad), min(H, bb[3] + pad))); out.save(dst)
    print(f"{dst}: {out.width}x{out.height}px, 불투명 화소 {solid}개" + (" (지정색을 흰색으로)" if wf else ""))
    if solid and light / solid > .15:
        print(f"      [주의] 옅은 색 부분이 {light / solid * 100:.0f}% 있다. 그 부분이 반투명해졌을 수 있으니 눈으로 확인할 것")


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--white-from')
    a = ap.parse_args(); run(a.src, a.dst, a.white_from)
