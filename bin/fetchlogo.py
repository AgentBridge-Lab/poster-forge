#!/usr/bin/env python3
"""기관 공식 홈페이지에서 CI(로고) 후보를 찾아 내려받는다.
사용: python3 bin/fetchlogo.py <슬러그> <공식 홈페이지 URL> [CI 소개 페이지 URL ...]
결과: assets/logos/<슬러그>/cand_N.<ext> 와 source.json(출처 URL 기록).
      최종 선택은 사람이 눈으로 확인한 뒤 logo.<ext> 로 복사한다.
원칙: 공식 도메인에서만 받는다(제3자 사이트·검색 이미지의 로고는 쓰지 않는다).
      인증서 검증은 끄지 않는다. 색을 바꾸거나 변형하지 않는다."""
import sys, re, os, json, urllib.request, urllib.parse

slug, home = sys.argv[1], sys.argv[2]
extra = sys.argv[3:]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = os.path.join(ROOT, 'assets', 'logos', slug)
os.makedirs(out, exist_ok=True)


def get(u, binary=False):
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (Macintosh) poster-layout-tool'})
    with urllib.request.urlopen(req, timeout=25) as r:
        d = r.read()
        return d if binary else d.decode(r.headers.get_content_charset() or 'utf-8', 'replace')


host = urllib.parse.urlparse(home).netloc.split(':')[0]
parts = host.split('.')
base = '.'.join(parts[-3:]) if host.endswith('.kr') and len(parts) >= 3 else '.'.join(parts[-2:])

cands, ci_links = [], []
for pg in [home] + extra:
    try:
        h = get(pg)
        # 첫 화면이 소개 영상·이동 페이지인 사이트: location.href 로 넘기는 본문 페이지를 한 번 따라간다
        jump = re.search(r"location\.href\s*=\s*['\"]([^'\"]+)['\"]", h)
        if jump and len(h) < 6000:
            pg = urllib.parse.urljoin(pg, jump.group(1))
            print('본문 페이지로 이동:', pg)
            h = get(pg)
    except Exception as e:
        print('열기 실패', pg, e)
        continue
    for m in re.finditer(r'<img\b[^>]*>', h, re.I):
        tag = m.group(0)
        src = re.search(r'\bsrc=["\']([^"\']+)', tag)
        if not src:
            continue
        s, low, score = src.group(1), (h[max(0, m.start() - 220):m.start()] + tag).lower(), 0   # 앞쪽 감싸는 요소(id=logo 등)까지 본다
        if re.search(r'logo|(^|[^a-z])ci([^a-z]|$)|symbol|emblem', low):
            score += 3
        if re.search(r'header|gnb|top', low):
            score += 1
        if re.search(r'footer|foot|btn|icon|banner|sns|mark_|wa_|qr', low):
            score -= 2
        if s.lower().split('?')[0].endswith('.svg'):
            score += 1
        if score > 0:
            cands.append((score, urllib.parse.urljoin(pg, s), pg))
    for m in re.finditer(r'<a\b[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', h, re.I | re.S):
        txt = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        if re.search(r'\bCI\b|기관\s*상징|심볼|로고', txt) and len(txt) < 30:
            ci_links.append((txt, urllib.parse.urljoin(pg, m.group(1))))
    for m in re.finditer(r'href=["\']([^"\']+\.(?:ai|eps|zip|png|jpg|svg))["\']', h, re.I):
        if re.search(r'ci|logo|symbol', m.group(1), re.I):
            cands.append((4, urllib.parse.urljoin(pg, m.group(1)), pg))

seen, saved = set(), []
for score, u, pg in sorted(cands, key=lambda x: -x[0]):
    if u in seen or len(saved) >= 6:
        continue
    seen.add(u)
    if base not in urllib.parse.urlparse(u).netloc and score < 3:   # 공식 도메인 밖 파일은 공식 페이지의 로고 요소에 쓰인 것만(사이트 제작 서비스 CDN 대응)
        continue
    ext = os.path.splitext(urllib.parse.urlparse(u).path)[1].lower() or '.png'
    if ext not in ('.png', '.jpg', '.jpeg', '.svg', '.gif', '.webp'):
        print('수동 확인 필요(원본 파일):', u)
        continue
    try:
        d = get(u, True)
    except Exception as e:
        print('받기 실패', u, e)
        continue
    fn = f'cand_{len(saved) + 1}{ext}'
    with open(os.path.join(out, fn), 'wb') as f:
        f.write(d)
    saved.append(dict(file=fn, url=u, found_on=pg, score=score, bytes=len(d)))

links = [dict(text=t, url=u) for t, u in dict.fromkeys(ci_links)][:8]
with open(os.path.join(out, 'source.json'), 'w') as f:
    json.dump(dict(slug=slug, home=home, candidates=saved, ci_page_links=links), f, ensure_ascii=False, indent=1)
for s in saved:
    print(s['file'], s['score'], s['bytes'], s['url'])
for l in links:
    print('CI 관련 링크:', l['text'], l['url'])
if not saved:
    print('후보 없음')
