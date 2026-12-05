"""경쟁사·순위: scripts/rivals.json (종목코드 → {by, rank} 또는 {list})"""
import json, os
RIV = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rivals.json'), encoding='utf-8'))

def rivals_for(code, name, override=None):
    """(경쟁사 목록, 순위 dict 또는 None). content.json의 rivals/rank로 덮어쓸 수 있다."""
    e = override or RIV.get(code) or {}
    if isinstance(e, list):
        e = {'list': e}
    if e.get('rank'):
        me = lambda x: x == name or x.startswith(name + '(')
        pos = next((i for i, x in enumerate(e['rank']) if me(x)), None)
        if pos is None:
            print(f'주의: {name}({code}) 경쟁 순위에 자기 회사가 없음')
        return [x for x in e['rank'] if not me(x)], {'by': e['by'], 'list': e['rank'], 'self': pos}
    return e.get('list', []), None
