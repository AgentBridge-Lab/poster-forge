#!/usr/bin/env python3
"""bin/fit.py 회귀: 지금까지 판정이 난 입력들을 세 골격으로 풀어, 고른 판이 판정과 같은 방향인지 본다.
사용: python3 bin/fit_regress.py
기대(verdict v15·v21·v23): 내용이 적은 입력(104자·167자)에서는 C(2단 정보)가 뽑히지 않아야 하고, 승인된 분량(약 320~340자)에서는 C 가 풀려야 한다.
내용은 공개용 표기(이름·소속 OO). 그림은 넣지 않고 조판 높이만 잰다."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit, density

FACE = '@font-face{font-family:"D";font-weight:800;src:url("file:///Users/ldh/Library/Fonts/Pretendard-ExtraBold.otf")}'
FOOT = '<span>문의 OOOO실 (000-000-0000)</span><span>주최 기관</span>'
CASES = {
    '정기 세미나 통보문': (dict(over='R&amp;D매니지먼트 사업 세미나', title=['AI 업무혁신 연구회 정기 세미나'], l2=[('12. 16.(수) 18:30–20:30', ''), ('UST 사이언스홀', '')],
                       l3=[dict(rows=[('주제 1', '비개발자의 AI 개발 실전기: AI 학습조직의 운영 자동화 및 서비스 개발', '이OO 선임연구원 · 한국OOOO연구원'), ('주제 2', '주제 미정', '백OO 교수 · OO대학교')])], foot_html=FOOT), '반려(빽빽한 골격)', 'C 아님'),
    '한-불 포럼 받은 글': (dict(over='The 5th Korea-France Space Forum', title=['제5차 한-불 우주 포럼'], sub='Expanding Horizons 지평을 넓히다',
                         l2=[('2025. 10. 27. (월) 09:00–20:00', 'October 27, 2025 (Mon)'), ('포시즌스호텔 서울', 'Four Seasons Hotel Seoul')],
                         l3=[dict(text='우주 자립성, 회복력 및 지속가능한 성장을 위한 한-불 대화', sub='Korea-France Dialogue for Space Autonomy, Resilience and Sustainable Growth')], foot_html=FOOT), '반려(빽빽한 골격)', 'C 아님'),
    'KIRD 웨비나': (dict(over='제00회 지식 웨비나', title=['딥페이크 탐지 기술의 현재와 미래'], l2=[('2026. 0. 0.(목) 15:00–17:00', ''), ('줌/Webex를 활용한 실시간 원격 세미나', '')],
                      l3=[dict(h='PROGRAM', rows=[('15:00–16:00', '생성형 AI와 딥페이크의 진화', ''), ('', '음성 딥페이크 탐지 기술', ''), ('', '영상 딥페이크 탐지 기술과 활용', ''), ('', '딥페이크 대응 기술의 미래와 연구개발 인사이트', ''), ('16:00–16:30', '사전질의 응답', ''), ('16:30–17:00', '참여자 토론 및 현장질의', '')]),
                          dict(h='연사', rows=[('', '정OO 교수', 'OO대학교'), ('', '조OO 책임연구원', '한국OOOO연구원')]),
                          dict(rows=[('대상', '산·학·연 과학기술분야 종사자', ''), ('참가비', '무료 (1시간 이상 수강 시 ‘참가증’ 발급)', '')]),
                          dict(h='신청방법', rows=[('1', '알파캠퍼스(www.alpha-campus.kr) 커뮤니티 – 세미나 신청', ''), ('2', '세미나 신청 시 ‘사전질문’ 작성(선택)', ''), ('3', '행사 당일 신청자에게 참여 링크 발송', '')])], foot_html=FOOT), '승인(빽빽한 골격)', 'C'),
    '누리호 포럼': (dict(over='우주정책포럼', title=['누리호 2차 발사의 의의와', '미래지향적 국가우주개발의 방향'], l2=[('2022. 0. 0.(화) 14:00–16:00', ''), ('서울 OO컨벤션센터 12층 OO홀', '')],
                     l3=[dict(text='항공우주와 미래사회, 정책적 수월성을 어떻게 확보할 것인가?'),
                         dict(rows=[('14:00–14:03', '개회', '사회자'), ('14:03–14:10', '환영사', '이OO 회장 (OO총연합회)'), ('14:10–14:30', '발제 1 · 누리호 2차 발사의 의의와 미래지향적 국가우주개발', '이OO 본부장 (OO연구원)'),
                                    ('14:30–14:50', '발제 2 · 미래지향적 우주개발 거버넌스 개편의 이슈와 쟁점', '안OO 팀장 (OO센터)'),
                                    ('14:50–15:50', '라운드테이블 토론', '좌장 이OO 기자 (OO일보) · 토론 방OO 교수, 권OO 교수, 한OO 부문장, 윤OO 교수, 김OO 연구위원, 김OO 실장'), ('15:50–16:00', '플로어', '질문에 대한 답변 및 토론')])], foot_html=FOOT), '승인(빽빽한 골격)', 'C'),
}
if __name__ == '__main__':
    bad = 0
    for nm, (c, verdict, expect) in CASES.items():
        d = os.path.join(fit.ROOT, 'out', '_fit'); os.makedirs(d, exist_ok=True)
        res, sk = fit.solve(d, c, dict(face=FACE, skeletons='ABC'))
        txt = ' '.join([c.get('over', ''), *c['title'], c.get('sub', '')] + [a + b for a, b in c['l2']] + [x.get('text', '') + x.get('sub', '') + x.get('h', '') + ''.join(''.join(r) for r in x.get('rows', [])) for x in c['l3']])
        n = density.measure(txt.replace('&amp;', '&'))[0]
        cols = '  '.join((f"{k} r={v['r']:+.1f}" if v['ok'] else f"{k} {v['why']}") for k, v in res.items())
        ok = (sk != 'C') if expect == 'C 아님' else (res['C']['ok'])
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {nm} ({n}자, 과거 판정 {verdict})  {cols}  → 선택 {sk}  [기대: {expect}]")
    sys.exit(1 if bad else 0)
