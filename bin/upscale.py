#!/usr/bin/env python3
"""확정된 시안을 인쇄 크기로 키운다. 글자·로고(SVG)는 벡터라 그대로 두고, 생성 그림(래스터)만 확대해 인쇄용 PDF·PNG 를 만든다.
사용: python3 bin/upscale.py posters/<이름> [--size a2] [--dpi 300] [--bleed] [--engine auto|realesrgan|lanczos]
결과: out/<이름>_print.pdf (글자는 벡터, 그림은 확대본)  out/<이름>_print.png (--dpi 해상도)  <포스터>/assets/*_print.png (확대한 그림)
엔진: realesrgan = realesrgan-ncnn-vulkan (PATH 또는 tools/realesrgan/ 에 있을 때. bin/install_upscaler.sh 로 설치)
      lanczos    = Pillow 보간 + 약한 선명화. 새 세부를 만들지 않으므로 화소 계단만 없앤다
판정: 인쇄 크기에서 그림의 유효 해상도가 150ppi 이상이면 PASS (spec/craft.yaml print.raster_ppi)"""
import sys, os, re, json, shutil, subprocess, argparse, html as H
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SIZES = {'a1': (594, 841), 'a2': (420, 594), 'a3': (297, 420), 'a4': (210, 297), 'b2': (515, 728)}   # mm
NEED_PPI = 150
warn = []
JS = r"""<script>document.fonts.ready.then(function(){const o=[...document.querySelectorAll('.poster img')].map(i=>{const r=i.getBoundingClientRect();
return {src:i.getAttribute('src'),w:r.width,h:r.height,nw:i.naturalWidth,nh:i.naturalHeight,fit:getComputedStyle(i).objectFit}});
const p=document.createElement('pre');p.id='__img';p.textContent=JSON.stringify(o);document.body.appendChild(p);});</script>"""


def find_engine(want):
    if want == 'lanczos':
        return 'lanczos', None
    for c in (shutil.which('realesrgan-ncnn-vulkan'), os.path.join(ROOT, 'tools', 'realesrgan', 'realesrgan-ncnn-vulkan')):
        if c and os.path.isfile(c):
            return 'realesrgan', c
    if want == 'realesrgan':
        sys.exit("realesrgan-ncnn-vulkan 을 찾지 못함. bin/install_upscaler.sh 로 설치하거나 --engine lanczos 를 쓴다")
    return 'lanczos', None


def upscale(src, dst, scale, engine, exe):
    if engine == 'realesrgan':
        r = subprocess.run([exe, '-i', src, '-o', dst, '-n', 'realesrgan-x4plus', '-s', '4', '-m', os.path.join(os.path.dirname(exe), 'models')], capture_output=True, text=True)
        if r.returncode or not os.path.isfile(dst):
            sys.exit(f"realesrgan 실패: {r.stderr[-400:]}")
        return
    im = Image.open(src).convert('RGB')
    im.resize((im.width * scale, im.height * scale), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2)).save(dst)


def chrome(name, *args):
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={ROOT}/out/.chrome-profile-print-{name}",
                    "--allow-file-access-from-files", "--hide-scrollbars", "--virtual-time-budget=4000", *args], capture_output=True, text=True)


def run(rel, a):
    d = os.path.join(ROOT, rel.rstrip('/')); name = os.path.basename(d)
    html = open(os.path.join(d, 'poster.html'), encoding='utf-8').read()
    Wmm, Hmm = SIZES[a.size]; bleed = 3 if a.bleed else 0
    PW, PH = Wmm + 2 * bleed, Hmm + 2 * bleed                     # 쪽 크기(mm). 재단 여백을 넣으면 판 전체를 그만큼 키워 바탕이 재단선 밖까지 나가게 한다
    mm = 96 / 25.4; zoom = PW * mm / 1414; dy = (PH * mm - 2000 * zoom) / 2
    # 1) 그림마다 화면에 놓인 크기를 읽는다
    tmp = os.path.join(d, '_print_dom.html'); open(tmp, 'w', encoding='utf-8').write(html.replace('</html>', JS + '</html>'))
    dom = subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={ROOT}/out/.chrome-profile-print-{name}", "--allow-file-access-from-files",
                          "--window-size=1414,2000", "--virtual-time-budget=4000", "--dump-dom", "file://" + tmp], capture_output=True, text=True).stdout
    os.remove(tmp); m = re.search(r'<pre id="__img">(.*?)</pre>', dom, re.S)
    imgs = [g for g in json.loads(H.unescape(m.group(1))) if re.search(r'\.(png|jpe?g|webp)$', g['src'], re.I)] if m else []
    engine, exe = find_engine(a.engine); ok = True; out_html = html
    print(f"{name}: {a.size.upper()} {Wmm}x{Hmm}mm" + (f" + 재단 여백 {bleed}mm" if bleed else "") + f", 엔진 {engine}")
    if not imgs:
        print("      래스터 그림 없음. 글자와 도형이 모두 벡터라 그대로 인쇄 크기로 출력")
    for g in imgs:
        s = max(g['w'] / g['nw'], g['h'] / g['nh']) if g['fit'] == 'cover' else g['w'] / g['nw']       # 그림 화소 하나가 차지하는 CSS px
        ppi0 = 1414 / (PW / 25.4) / s                                                                     # 인쇄 크기에서의 유효 해상도
        if not g['src'].startswith('assets/'):                                                            # 로고 등 바깥 파일은 건드리지 않고 알리기만
            if ppi0 < NEED_PPI:
                print(f"      [주의] {g['src']}: 유효 {ppi0:.0f}ppi. 벡터(SVG) 로고로 바꾸는 것을 권함");
            continue
        src = os.path.join(d, g['src']); stem, _ = os.path.splitext(g['src']); dst_rel = stem + '_print.png'; dst = os.path.join(d, dst_rel)
        scale = 4 if engine == 'realesrgan' else min(4, max(2, -(-NEED_PPI * 2 // int(ppi0))))            # 보간은 필요한 만큼만(2~4배)
        upscale(src, dst, scale, engine, exe)
        k = Image.open(dst).width / g['nw']; ppi1 = ppi0 * k; good = ppi1 >= NEED_PPI; ok &= good
        if engine == 'lanczos' and ppi0 < NEED_PPI:      # 보간은 화소 수만 늘린다. 통과로 세지 않고 따로 알린다
            warn.append(name)
            print(f"      {g['src']}: {g['nw']}x{g['nh']}px, 유효 {ppi0:.0f}ppi → 보간 {k:.0f}배 (화소 수 {ppi1:.0f}ppi, 세부는 {ppi0:.0f}ppi 수준) [주의] 가까이서 보면 흐릴 수 있음. AI 확대 엔진 권장")
        else:
            print(f"      {g['src']}: {g['nw']}x{g['nh']}px, 유효 {ppi0:.0f}ppi → {k:.0f}배 → {ppi1:.0f}ppi (기준 {NEED_PPI}) {'PASS' if good else 'FAIL'}")
        out_html = out_html.replace(f'"{g["src"]}"', f'"{dst_rel}"')
    # 2) 인쇄 크기 쪽 설정을 덧붙인 조판 파일
    css = (f"<style>@page{{size:{PW}mm {PH}mm;margin:0}}html,body{{width:{PW}mm!important;height:{PH}mm!important;overflow:hidden;margin:0}}"
           f".poster{{zoom:{zoom:.5f};margin-top:{dy / zoom:.2f}px}}</style>")
    ph = os.path.join(d, 'poster_print.html'); open(ph, 'w', encoding='utf-8').write(out_html.replace('</html>', css + '</html>'))
    pdf, png = os.path.join(ROOT, 'out', f'{name}_print.pdf'), os.path.join(ROOT, 'out', f'{name}_print.png')
    chrome(name, "--no-pdf-header-footer", f"--print-to-pdf={pdf}", "file://" + ph)
    wpx, hpx = round(PW * mm), round(PH * mm)
    chrome(name, f"--window-size={wpx},{hpx}", f"--force-device-scale-factor={a.dpi / 96:.4f}", f"--screenshot={png}", "file://" + ph)
    # 3) 결과 확인: PDF 쪽 크기, PNG 화소 수
    box = re.search(rb'/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)', open(pdf, 'rb').read())
    pw, phh = (float(box.group(1)) / 72 * 25.4, float(box.group(2)) / 72 * 25.4) if box else (0, 0)
    size_ok = abs(pw - PW) < 1 and abs(phh - PH) < 1; ok &= size_ok
    im = Image.open(png); print(f"      PDF 쪽 크기 {pw:.1f}x{phh:.1f}mm {'PASS' if size_ok else 'FAIL'} / PNG {im.width}x{im.height}px ({a.dpi}dpi)")
    print(f"      → out/{name}_print.pdf, out/{name}_print.png")
    return ok


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('posters', nargs='+'); ap.add_argument('--size', default='a2', choices=SIZES)
    ap.add_argument('--dpi', type=int, default=300); ap.add_argument('--bleed', action='store_true'); ap.add_argument('--engine', default='auto', choices=['auto', 'realesrgan', 'lanczos'])
    a = ap.parse_args(); res = [run(p, a) for p in a.posters]
    print('FAIL' if not all(res) else ('주의 (보간 확대: ' + ', '.join(sorted(set(warn))) + ')' if warn else 'PASS')); sys.exit(0 if all(res) else 1)
