#!/usr/bin/env python3
"""確定時(締切約12分前)のオッズと締切時オッズのずれの記録(検証用。本番の買い目には影響しない)。
使い方: python3 tools/odds_drift.py YYYYMMDD   (shadow.py verify が翌朝に自動で呼ぶ)
  data/odds/ の各レースのファイルに、公式の締切時オッズを「締切時」として書き足し、前日と累計を集計する。
  ずれ = 締切時オッズ ÷ 確定時オッズ(1未満なら、締切までに配当が下がった)
"""
import sys, os, json, glob, statistics as st
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OD = os.path.join(ROOT, 'data', 'odds')

def add_close(p):
    from predict_v2 import get, parse_odds
    from shadow import parse_tf
    d = json.load(open(p, encoding='utf-8'))
    if '締切時' in d: return True
    ymd = d['date'].replace('-', ''); o, u = parse_odds(get('odds3t', d['r'], d['jcd'], ymd))
    if not o or u != '締切時オッズ': return False      # 締切時と確認できないオッズは使わない
    h = get('oddstf', d['r'], d['jcd'], ymd); d['締切時'] = {'odds': o, 'oddstf': parse_tf(h) if '締切時オッズ' in h else {}}
    with open(p + '.tmp', 'w', encoding='utf-8') as f: json.dump(d, f, ensure_ascii=False)
    os.replace(p + '.tmp', p); return True

def pairs(d):
    """→ [(区分, 確率, 確定時オッズ, 締切時オッズ)]。複勝は下限"""
    c = d.get('締切時')
    if not c: return []
    out = []; a, b = d['odds'], c['odds']
    for k, p in d.get('top', []):
        if a.get(k) and b.get(k):
            out.append(('3連単 確率上位20点', p, a[k], b[k]))
            if p >= 0.10: out.append(('3連単 確率10%以上', p, a[k], b[k]))
    t, u = d.get('oddstf') or {}, c.get('oddstf') or {}
    if t and u:
        w = max(d['p1_final'], key=d['p1_final'].get)
        if t['win'].get(w) and u['win'].get(w): out.append(('単勝 本命', d['p1_final'][w], t['win'][w], u['win'][w]))
        q = max(d['複勝率'], key=d['複勝率'].get)
        if t['plc'].get(q, [0])[0] and u['plc'].get(q, [0])[0]: out.append(('複勝 最有力(下限)', d['複勝率'][q], t['plc'][q][0], u['plc'][q][0]))
    return out

def table(title, files):
    ds = [json.load(open(p, encoding='utf-8')) for p in files]; rows = [x for d in ds for x in pairs(d)]
    print(f"#### オッズのずれ {title}(確定時→締切時・{sum('締切時' in d for d in ds)}レース)")
    if not rows: print('対象なし'); return
    print('| 区分 | 点数 | ずれの中央値 | 2割以上低下 | 確定時に割安(確率×オッズ≧1) | うち締切時も割安 |\n|---|---|---|---|---|---|')
    for g in dict.fromkeys(x[0] for x in rows):
        z = [x for x in rows if x[0] == g]; q = [x[3] / x[2] for x in z]; v = [x for x in z if x[1] * x[2] >= 1]
        keep = sum(x[1] * x[3] >= 1 for x in v)
        print(f"| {g} | {len(z)} | {st.median(q):.2f}倍 | {sum(y <= 0.8 for y in q) / len(q):.0%} | {len(v)} | {f'{keep}({keep / len(v):.0%})' if v else '-'} |")

def main(ymd):
    day = sorted(glob.glob(os.path.join(OD, f'{ymd}_*.json')))
    with ThreadPoolExecutor(4) as e: ok = list(e.map(add_close, day))
    if day and not all(ok): print(f'締切時オッズを取得できなかったレース: {ok.count(False)}件(集計から除外)')
    table('前日', day); table('累計', sorted(glob.glob(os.path.join(OD, '*.json'))))

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); main(sys.argv[1])
