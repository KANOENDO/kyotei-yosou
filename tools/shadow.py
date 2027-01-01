#!/usr/bin/env python3
"""比較用ルールの並行記録(仮想購入。実際の購入はしない)。本番の買い目(kyotei_log.csv)には影響しない。
  P10   : 3連単で、モデル確率10%以上の目をすべて100円ずつ。該当なしは見送り
  P10EV : P10 のうち「モデル確率 × 取得時オッズ」が1以上の目だけを100円ずつ
  WIN   : 単勝で、1着確率が最も高い艇を1点100円(毎レース)
  WINEV : WIN のうち「確率50%以上」かつ「確率 × 単勝オッズが1以上」のときだけ
  PLC   : 複勝で、2着以内の確率が最も高い艇を1点100円(毎レース)
  PLCEV : PLC のうち「確率70%以上」かつ「確率 × 複勝オッズの下限が1以上」のときだけ
  WINEV12 : WINEV のうち「確率 × 単勝オッズ」が1.2以上のときだけ(2027-01-02 から)
  PLCEV12 : PLCEV のうち「確率 × 複勝オッズの下限」が1.2以上のときだけ(2027-01-02 から)
  OLD   : 一周タイム等の補正を使わない従来モデルで、本番と同じ買い方をした場合(2027-01-02 から)
  ※ 2027-01-02 から、OLD 以外の確率は一周タイム等の補正込み(掲載済みのときだけ)
  ※ 単勝・複勝の買い目は「単勝 1(100)」「複勝 1(100)」と書く。オッズは締切約12分前のもので、締切までに大きく動くことがある
記録先: data/shadow_log.csv(predict_v2.py final --apply が自動で追記する。見送りも1行残す)
使い方: python3 tools/shadow.py verify YYYYMMDD   … 公式Kファイルから結果・払戻を転記し、本番ルールと同じレースで比べる
        python3 tools/shadow.py summary           … 累計だけを表示
"""
import sys, os, csv, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, 'data', 'shadow_log.csv')
HEAD = ['日付', '場', 'R', 'ルール', '買い目', '購入額', 'オッズ', '展示込み', 'オッズ取得時刻', '結果着順', '払戻額']
MIN_P, STAKE = 0.10, 100
TF = ('WIN', 'WINEV', 'WINEV12', 'PLC', 'PLCEV', 'PLCEV12')

def rules(top, odds):
    p10 = [(k, p, odds[k]) for k, p in top if p >= MIN_P and odds.get(k)]
    return {'P10': p10, 'P10EV': [x for x in p10 if x[1] * x[2] >= 1]}

def parse_tf(h):
    """oddstf のページ → {'win': {艇: オッズ}, 'plc': {艇: [下限, 上限]}}。欠場などで数字でない艇は入れない"""
    v = re.findall(r'class="oddsPoint[^"]*">([^<]*)<', h); out = {'win': {}, 'plc': {}}
    if len(v) != 12: return {}
    for i, s in enumerate(v):
        try: n = [float(x) for x in s.split('-')]
        except ValueError: continue
        if i < 6: out['win'][str(i + 1)] = n[0]
        elif len(n) == 2: out['plc'][str(i - 5)] = n
    return out

def rules_tf(p1, p12, tf):
    """→ {ルール: [(艇, 確率, オッズ)]}。最有力艇のオッズが無い(0を含む)券種は記録しない"""
    out = {}; w = max(p1, key=p1.get); q = max(p12, key=p12.get); a = tf['win'].get(w); b = tf['plc'].get(q)
    if a: out['WIN'] = [(w, p1[w], a)]; out['WINEV'] = out['WIN'] if p1[w] >= 0.5 and p1[w] * a >= 1 else []; out['WINEV12'] = out['WINEV'] if p1[w] * a >= 1.2 else []
    if b and b[0]: out['PLC'] = [(q, p12[q], f'{b[0]}-{b[1]}')]; out['PLCEV'] = out['PLC'] if p12[q] >= 0.7 and p12[q] * b[0] >= 1 else []; out['PLCEV12'] = out['PLCEV'] if p12[q] * b[0] >= 1.2 else []
    return out

def record_tf(date, venue, r, p1, p12, tf, full, now):
    got = rules_tf(p1, p12, tf) if tf else {}
    if not got: return '比較用ルール(単勝・複勝): 記録なし(オッズ取得不可)'
    rows = [x for x in load() if not ((x['日付'], x['場'], x['R']) == (date, venue, str(r)) and x['ルール'] in TF)]; out = []
    for name, picks in got.items():
        bet = ('単勝 ' if name.startswith('WIN') else '複勝 ') + f'{picks[0][0]}({STAKE})' if picks else '見送り'
        rows.append(dict(zip(HEAD, [date, venue, str(r), name, bet, str(STAKE * len(picks)),
                                    str(picks[0][2]) if picks else '', 'はい' if full else 'いいえ', now, '', ''])))
        out.append(f'{name} {bet}' + (f'(確率{picks[0][1]:.0%}・オッズ{picks[0][2]})' if picks else ''))
    save(rows); return '比較用ルール(本番の買い目ではない): ' + ' | '.join(out)

def payouts_tf(ymd, jcd):
    """公式Kファイルの単勝・複勝 → {R: {'単勝': {艇: 払戻}, '複勝': {艇: 払戻}}}"""
    t = open(os.path.join(ROOT, 'data', 'K', f'K{ymd[2:]}.TXT'), 'rb').read().decode('cp932', 'replace')
    i = t.find(f'{jcd}KBGN'); j = t.find(f'{jcd}KEND', i); out = {}; r = None
    for line in (t[i:j if j > 0 else len(t)].splitlines() if i >= 0 else []):
        m = re.match(r'^\s{2,4}(\d{1,2})R\s{3,}\S', line)
        if m and 'H' in line: r = int(m[1]); continue
        m = re.match(r'^\s+(単勝|複勝)\s+(.*)$', line)
        if m and r: out.setdefault(r, {}).setdefault(m[1], {}).update({w: int(y) for w, y in re.findall(r'(?<!\d)([1-6])\s+(\d{2,})', m[2])})
    return out

def load():
    if not os.path.exists(LOG): return []
    with open(LOG, encoding='utf-8-sig') as f: return list(csv.DictReader(f))

def save(rows):
    with open(LOG, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=HEAD, lineterminator='\n'); w.writeheader(); w.writerows(rows)

def record(date, venue, r, top, odds, full, now, old=None):
    """同じレース・ルールの行があれば置き換える。オッズが無いレースは記録しない(比較の対象外)"""
    if not odds: return '比較用ルール: 記録なし(オッズ取得不可)'
    rows = [x for x in load() if (x['日付'], x['場'], x['R']) != (date, venue, str(r)) or x['ルール'] in TF]; out = []
    for name, picks in rules(top, odds).items():
        bet = '/'.join(f'{k}({STAKE})' for k, _, _ in picks) or '見送り'
        rows.append(dict(zip(HEAD, [date, venue, str(r), name, bet, str(STAKE * len(picks)),
                                    '/'.join(str(o) for _, _, o in picks), 'はい' if full else 'いいえ', now, '', ''])))
        out.append(f'{name} {bet}')
    if old is not None:   # old: 従来モデルの買い目 [[買い目, 確率, オッズ, 金額]]
        bet = '/'.join(f'{k}({m})' for k, _, _, m in old) or '見送り'
        rows.append(dict(zip(HEAD, [date, venue, str(r), 'OLD', bet, str(sum(m for *_, m in old)),
                                    '/'.join(str(o) for _, _, o, _ in old), 'はい' if full else 'いいえ', now, '', ''])))
        out.append(f'OLD {bet}')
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
    for n in ('OLD', 'P10', 'P10EV') + TF:
        rs = [x for x in done if x['ルール'] == n]
        if rs: print(line({'WIN': 'WIN(単勝)', 'PLC': 'PLC(複勝)', 'OLD': 'OLD(従来モデル)'}.get(n, n), rs, len(rs)))

def verify(ymd):
    from verify import official, JCD
    date = f'{ymd[:4]}-{ymd[4:6]}-{ymd[6:]}'; rows = load(); cache = {}; ctf = {}
    for x in rows:
        if x['日付'] != date: continue
        if x['場'] not in cache: cache[x['場']] = official(ymd, JCD[x['場']])[0]; ctf[x['場']] = payouts_tf(ymd, JCD[x['場']])
        got = cache[x['場']].get(int(x['R']))
        if not got: continue
        x['結果着順'] = got[0]
        m = re.match(r'(単勝|複勝) (\d)\((\d+)\)', x['買い目'])
        if m:
            x['払戻額'] = str(ctf[x['場']].get(int(x['R']), {}).get(m[1], {}).get(m[2], 0) * int(m[3]) // 100); continue
        x['払戻額'] = str(sum(got[1] * int(m) // 100 for k, m in re.findall(r'(\d-\d-\d)\((\d+)\)', x['買い目']) if k == got[0]))
    if rows: save(rows)
    table('前日', [x for x in rows if x['日付'] == date]); table('累計', rows)
    try:   # 確定時と締切時のオッズのずれ。失敗しても検証は続ける
        import odds_drift; odds_drift.main(ymd)
    except Exception as e: print(f'オッズのずれ: 集計失敗({e})')

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if sys.argv[1] == 'verify': verify(sys.argv[2])
    elif sys.argv[1] == 'summary': table('累計', load())
