"""카드 차트용 시세 → data/px.json

luckyhan-app(수급 정리 앱)이 매일 모으는 전 종목 일별 시세(px/YYYYMMDD.json, {code:[시,고,저,종,거래량]})에서
리포트에 나온 종목만 골라 최근 DAYS 거래일 종가를 모은다. luckyhan-app은 읽기만 한다.
  python3 scripts/prices.py [luckyhan-app 경로]   (기본 ../luckyhan-app)
출력 {"asof": "YYYY-MM-DD", "dates": ["YYYYMMDD", ...], "c": {code: [종가 또는 null, ...]}}
코넥스 등 앱에 시세가 없는 종목은 빠진다(카드에 차트가 안 나옴).
앱 시세는 수정주가가 아니다. 무상증자·액면분할로 생긴 가격 단절은
  1) scripts/adjust.json {code: [[권리락일 YYYYMMDD, 비율, 메모]]}에 비율이 있으면 그 전 가격을 비율로 나눠 이어 붙이고
  2) 없는데 하루 ±30%(가격제한폭)를 넘는 움직임이 있으면 그 전 구간을 지워 단절 이후만 그린다(경고 출력).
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
    adj = json.load(open(os.path.join(ROOT, 'scripts', 'adjust.json'), encoding='utf-8'))
    for k, v in c.items():
        for d0, ratio, _ in adj.get(k, []):
            for i, d in enumerate(dates):
                if d < d0 and v[i]:
                    v[i] = round(v[i] / ratio)
        prev = None
        for i, x in enumerate(v):
            if x and prev and abs(x / prev - 1) > 0.305:
                print(f'주의: {k} {dates[i]} 하루 {round((x / prev - 1) * 100, 1)}% — 무상증자·분할 추정, 이전 구간 숨김(비율을 알면 scripts/adjust.json에 추가)')
                for j in range(i):
                    v[j] = None
            prev = x or prev
    c = {k: v for k, v in c.items() if any(v)}
    d = dates[-1]
    out = {'asof': f'{d[:4]}-{d[4:6]}-{d[6:]}', 'dates': dates, 'c': c}
    json.dump(out, open(os.path.join(ROOT, 'data', 'px.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(f'시세: data/px.json | {len(c)}/{len(codes)} 종목 | {dates[0]}~{d}')
    return out


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else None)
