#!/usr/bin/env python3
"""기관 브랜드 키트(brands/<기관>/brand.json)를 읽어 포스터에 쓸 색 단계를 만든다.
사용: python3 bin/brand.py <기관>   → brands/<기관>/ramp.json, out/_brand_<기관>.png (견본)
기관색 하나를 같은 색상(hue)의 밝기 11단계로 편다. 바탕과 그래픽을 한 계열로 맞추는 규칙(craft.yaml harmony)은 그대로 두고 계열의 기준만 기관색으로 바꾼다."""
import sys, os, json, colorsys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEPS = [(50, .965), (100, .925), (200, .85), (300, .75), (400, .63), (500, .52), (600, .40), (700, .32), (800, .245), (900, .18), (950, .12)]


def ramp(hx):
    """기관색을 그 밝기에 가장 가까운 칸에 그대로 두고, 나머지 칸을 같은 색상으로 채운다.
    기관색이 중간 밝기(0.42~0.62)면 500 칸에 둔다. 아주 어둡거나 밝은 기관색(KARI Green Blue, Royal Gray)은 제 밝기의 칸에 둬야 단계가 뒤집히지 않는다"""
    r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    base = 500 if abs(l - .52) <= .1 else min(STEPS, key=lambda t: abs(t[1] - l))[0]
    out = {}
    for k, L in STEPS:
        if k == base:
            out[k] = hx.upper(); continue
        if L < l:
            S = s * .92                                        # 어두운 단계는 채도를 조금 낮춰 탁해지지 않게
        else:
            S = s * (1 - .45 * (L - l) / (1 - l)) if s > .8 else s   # 채도가 아주 높은 기관색은 밝은 단계가 형광색이 되지 않게 낮춘다
        out[k] = '#%02X%02X%02X' % tuple(round(v * 255) for v in colorsys.hls_to_rgb(h, L, S))
    return out


def load(slug):
    return json.load(open(os.path.join(ROOT, 'brands', slug, 'brand.json'), encoding='utf-8'))


def hue(hx):
    r, g, b = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return colorsys.rgb_to_hsv(r, g, b)[0] * 360


if __name__ == '__main__':
    slug = sys.argv[1]; b = load(slug)
    ramps = {k: ramp(v['hex']) for k, v in b['colors'].items() if isinstance(v, dict) and k != 'text'}
    json.dump(ramps, open(os.path.join(ROOT, 'brands', slug, 'ramp.json'), 'w'), indent=1)
    W = 1100; im = Image.new('RGB', (W, 110 * len(ramps) + 10), '#FFFFFF'); d = ImageDraw.Draw(im)
    for i, (k, rp) in enumerate(ramps.items()):
        for j, (st, hx) in enumerate(rp.items()):
            d.rectangle((10 + j * 98, 10 + i * 110, 10 + j * 98 + 94, 100 + i * 110), fill=hx)
        print(k, ' '.join(f'{st}:{hx}' for st, hx in rp.items()))
    os.makedirs(os.path.join(ROOT, 'out'), exist_ok=True); im.save(os.path.join(ROOT, 'out', f'_brand_{slug}.png'))
