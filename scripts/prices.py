"""카드 차트용 시세 → data/px.json

luckyhan-app(수급 정리 앱)이 매일 모으는 전 종목 일별 시세(px/YYYYMMDD.json, {code:[시,고,저,종,거래량]})에서
리포트에 나온 종목만 골라 최근 DAYS 거래일 종가를 모은다. luckyhan-app은 읽기만 한다.
  python3 scripts/prices.py [luckyhan-app 경로]   (기본 ../luckyhan-app)
출력 {"asof": "YYYY-MM-DD", "dates": ["YYYYMMDD", ...], "c": {code: [종가 또는 null, ...]}}
코넥스 등 앱에 시세가 없는 종목은 빠진다(카드에 차트가 안 나옴).
"""
import json, os, sys, glob

DAYS = 120
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')


def build(app=None):
    app = app or os.path.join(ROOT, '..', 'luckyhan-app')
    files = sorted(glob.glob(os.path.join(app, 'px', '[0-9]' * 8 + '.json')))[-DAYS:]
    if not files:
        print('시세 없음: luckyhan-app/px를 찾지 못해 data/px.json을 그대로 둠')
        return None
    codes = set()
    for f in glob.glob(os.path.join(ROOT, 'data', '[0-9]*.json')):
        for s in json.load(open(f, encoding='utf-8')).get('stocks', []):
            codes.add(s['code'])
    dates, c = [], {k: [] for k in codes}
    for f in files:
        day = json.load(open(f, encoding='utf-8'))
        dates.append(os.path.basename(f)[:8])
        for k in codes:
            v = day.get(k)
            c[k].append(int(v[3]) if v and v[3] else None)
    c = {k: v for k, v in c.items() if any(v)}
    d = dates[-1]
    out = {'asof': f'{d[:4]}-{d[4:6]}-{d[6:]}', 'dates': dates, 'c': c}
    json.dump(out, open(os.path.join(ROOT, 'data', 'px.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'시세: data/px.json | {len(c)}/{len(codes)} 종목 | {dates[0]}~{d}')
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
