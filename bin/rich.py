#!/usr/bin/env python3
"""판 전체 그래픽 방식(spec/rich.yaml)의 부품과 그림 지시 도우미.
사용: python3 bin/rich.py zones posters/<이름>      → 그 포스터의 글자 자리 문장(그림 지시 끝에 그대로 붙인다)
      조판 스크립트에서: import rich; extra_css = rich.parts(...) [+ rich.PANEL]
순서: (1) bin/fit.py 로 그림 없이 조판(A 골격, art=dict(src=..., full=True, auto=True)) (2) rich.py zones 로 글자 자리 문장을 얻음
      (3) spec/rich.yaml variants 의 지시문 + 그 문장으로 그림 생성(bin/genart.sh) (4) 다시 조판 (5) bin/check.py 가 가독 기준으로 검사"""
import sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PANEL = '.ig{background:rgba(255,255,255,.7);border-radius:30px;padding:40px 44px 34px;box-shadow:0 18px 50px rgba(60,40,20,.14)}'      # 밝은 바탕에서 정보를 올리는 반투명 판(포스터에 하나)


def parts(acc, key_fg, rule, soft, h1_fill, date):
    """정보 부품과 제목 처리: 머리글 앞 강조 막대, 그라데이션 제목, 강조색 일시, 이름표 알약, 가는 줄 표
    acc 강조색 / key_fg 알약 안 글자색 / rule 표의 줄 색 / soft 덧말 색 / h1_fill 제목 채움(CSS 그라데이션) / date 일시 색"""
    return (f'.over{{letter-spacing:.04em;color:{acc}}}.over::before{{content:"";display:inline-block;width:60px;height:7px;border-radius:9px;background:{acc};margin-right:18px;vertical-align:middle;position:relative;top:-3px}}'
            f'h1{{background:{h1_fill};-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}'
            f'.l2 .it:first-child .m{{color:{date}}}'
            f'.l3{{border-top:2px solid {rule}}}.row{{padding:calc(var(--L)*.42) 0;border-bottom:1px solid {rule};gap:1.2em;align-items:flex-start}}'
            f'.row .k{{min-width:6.2em;text-align:center;background:{acc};color:{key_fg};border-radius:99px;padding:.12em 0 .16em;font-size:var(--s);font-weight:800;margin-top:.18em}}.row .v i{{color:{soft}}}')


def zones(rel):
    return json.load(open(os.path.join(ROOT, rel.rstrip('/'), 'fit.json'), encoding='utf-8'))['zones']


if __name__ == '__main__':
    if len(sys.argv) >= 3 and sys.argv[1] == 'zones':
        for rel in sys.argv[2:]:
            z = zones(rel); print(f"{os.path.basename(rel.rstrip('/'))}: 제목 {z.get('title', {}).get('pct')} 정보 {z.get('info', {}).get('pct')} (그림 좌표 %, x0 y0 x1 y1)\n{z['prompt']}\n")
    else:
        print(__doc__)
