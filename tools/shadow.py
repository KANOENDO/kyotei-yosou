#!/usr/bin/env python3
"""比較用ルールの並行記録(仮想購入。実際の購入はしない)。本番の買い目(kyotei_log.csv)には影響しない。
  P10   : 3連単で、モデル確率10%以上の目をすべて100円ずつ。該当なしは見送り
  P10EV : P10 のうち「モデル確率 × 取得時オッズ」が1以上の目だけを100円ずつ
記録先: data/shadow_log.csv(predict_v2.py final --apply が自動で追記する。見送りも1行残す)
使い方: python3 tools/shadow.py verify YYYYMMDD   … 公式Kファイルから結果・払戻を転記し、本番ルールと同じレースで比べる
        python3 tools/shadow.py summary           … 累計だけを表示
"""
import sys, os, csv, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, 'data', 'shadow_log.csv')
HEAD = ['日付', '場', 'R', 'ルール', '買い目', '購入額', 'オッズ', '展示込み', 'オッズ取得時刻', '結果着順', '払戻額']
MIN_P, STAKE = 0.10, 100

def rules(top, odds):
    p10 = [(k, p, odds[k]) for k, p in top if p >= MIN_P and odds.get(k)]
    return {'P10': p10, 'P10EV': [x for x in p10 if x[1] * x[2] >= 1]}

def load():
    if not os.path.exists(LOG): return []
    with open(LOG, encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def save(rows):
    with open(LOG, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=HEAD, lineterminator='\n'); w.writeheader(); w.writerows(rows)

def record(date, venue, r, top, odds, full, now):
    """同じレース・ルールの行があれば置き換える。オッズが無いレースは記録しない(比較の対象外)"""
    if not odds: return '比較用ルール: 記録なし(オッズ取得不可)'
    rows = [x for x in load() if (x['日付'], x['場'], x['R']) != (date, venue, str(r))]; out = []
    for name, picks in rules(top, odds).items():
        bet = '/'.join(f'{k}({STAKE})' for k, _, _ in picks) or '見送り'
        rows.append(dict(zip(HEAD, [date, venue, str(r), name, bet, str(STAKE * len(picks)),
                                    '/'.join(str(o) for _, _, o in picks), 'はい' if full else 'いいえ', now, '', ''])))
        out.append(f'{name} {bet}')
    save(rows); return '比較用ルール(本番の買い目ではない): ' + ' | '.join(out)

def line(name, rs, races):
    b = [x for x in rs if int(x['購入額'] or 0) > 0 and x['結果着順']]
    if not b: return f'| {name} | {races} | 0 | - | - | - | - |'
    a = sum(int(x['購入額']) for x in b); p = sum(int(x['払戻額'] or 0) for x in b); h = sum(int(x['払戻額'] or 0) > 0 for x in b)
    return f'| {name} | {races} | {len(b)} | {h / len(b):.1%} | {a:,} | {p:,} | {p / a:.1%} |'

def table(title, sh):
    done = [x for x in sh if x['結果着順']]; keys = {(x['日付'], x['場'], x['R']) for x in done}
    print(f'#### 比較用ルール {title}(すべて仮想・同じレースで比較)')
    if not keys: print('対象なし'); return
    with open(os.path.join(ROOT, 'kyotei_log.csv'), encoding='utf-8-sig') as f:
        main = [x for x in csv.DictReader(f) if (x['日付'], x['場'], x['R']) in keys]
    print('| ルール | 対象R | 購入R | 的中率 | 購入額 | 払戻額 | 回収率 |\n|---|---|---|---|---|---|---|')
    print(line('本番', main, len(keys)))
    for n in ('P10', 'P10EV'): print(line(n, [x for x in done if x['ルール'] == n], len(keys)))

def verify(ymd):
    from verify import official, JCD
    date = f'{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}'; rows = load(); cache = {}
    for x in rows:
        if x['日付'] != date: continue
        if x['場'] not in cache: cache[x['場']] = official(ymd, JCD[x['場']])[0]
        got = cache[x['場']].get(int(x['R']))
        if not got: continue
        x['結果着順'] = got[0]
        x['払戻額'] = str(sum(got[1] * int(m) // 100 for k, m in re.findall(r'(\d-\d-\d)\((\d+)\)', x['買い目']) if k == got[0]))
    if rows: save(rows)
    table('前日', [x for x in rows if x['日付'] == date]); table('累計', rows)

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1] == 'verify': verify(sys.argv[2])
    elif sys.argv[1] == 'summary': table('累計', load())
