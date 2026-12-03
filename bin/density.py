#!/usr/bin/env python3
"""포스터에 들어갈 내용의 양을 재서 내용량 단(S·M·L)을 정한다. 단에 따라 배치 골격이 달라진다(spec/layout.yaml).
사용: python3 bin/density.py <글 파일.txt | 조판 파일.html | 포스터 폴더> [...]
      echo "행사 개요 글" | python3 bin/density.py -
재는 것: 공백을 뺀 글자 수(영문·숫자는 2자를 1자로 친다. 한글 한 자와 영문 두 자의 폭이 비슷하다), 줄(블록) 수.
단의 경계는 지금까지의 판정에서 나왔다(spec/layout.yaml tiers.evidence): 빽빽한 골격에 넣었을 때 104자·167자는 반려, 282~382자는 승인."""
import sys, os, re, html

TIERS = [('S', 0, 220), ('M', 220, 450), ('L', 450, 10 ** 9)]


def text_of(path):
    if path == '-':
        return sys.stdin.read()
    if os.path.isdir(path):
        path = os.path.join(path, 'poster.html')
    s = open(path, encoding='utf-8', errors='ignore').read()
    if path.endswith('.html'):
        s = re.sub(r'<(style|script|title)\b.*?</\1>|<!--.*?-->', ' ', s, flags=re.S)
        s = re.sub(r'<[^>]*aria-hidden="true"[^>]*>.*?</p>', ' ', s, flags=re.S)      # 그림 역할의 큰 글자(data-art)는 내용이 아니다
        s = re.sub(r'<(br|/p|/div|/li|/h1|/span)[^>]*>', '\n', s); s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return s


def measure(s):
    lines = [l.strip() for l in s.split('\n') if l.strip()]
    ko = len(re.findall(r'[ㄱ-ㆎ가-힣一-鿿]', s)); lat = len(re.findall(r'[A-Za-z0-9]', s)); etc = len(re.findall(r'[^\sㄱ-ㆎ가-힣一-鿿A-Za-z0-9]', s))
    n = ko + (lat + etc) / 2
    tier = next(t for t, lo, hi in TIERS if lo <= n < hi)
    return round(n), len(lines), tier


if __name__ == '__main__':
    for p in sys.argv[1:] or ['-']:
        n, b, t = measure(text_of(p))
        print(f"{t}  {n:5d}자  {b:3d}줄  {p}")
