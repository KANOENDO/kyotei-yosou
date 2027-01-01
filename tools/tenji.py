#!/usr/bin/env python3
"""一周(半周)・まわり足・直線タイムによる補正(2027-01-02 から確定の回で使用)。
  データ: BOATCAST のオリジナル展示データ(1レース1回だけ取得)。締切前は未掲載や「--.--」のことがある
  計算: 各タイムの「出走艇の平均との差」(±2秒まで。半周は2倍)を標準偏差で割り、着順の段階ごとの重みを掛けて選ばれやすさに足す
  未掲載の項目は0(補正なし)。一周(半周)が未掲載のときは、まわり足・直線だけで決めた重みを使う。重みは 2026年の5,000レースで決めた data/tenji_weights.json(計算と検証は作業ブランチの research/fit_tenji.py と results/tenji_effect.txt)
"""
import os, re, json, subprocess
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')

def parse(t):
    """→ {'項目': [...], 'タイム': {艇: [一周, まわり足, 直線]}}(数字でない値は None)。読めなければ None"""
    if not t.startswith('data='): return None
    ls = [x.split('\t') for x in t[5:].replace('\r', '').split('\n')]; items = None; out = {}
    for c in ls:
        h = [re.sub(r'\s', '', x) for x in c]   # 見出しは「一　周」のように空白入り
        if not items and 'まわり足' in h: items = [x for x in h if x in ('一周', '半周ラップ', 'まわり足', '直線')]; continue
        if items and c[0].strip() in '123456' and len(c[0].strip()) == 1:
            v = []
            for s in c[-len(items):]:
                try: f = float(s); v.append(f if f > 0 else None)
                except ValueError: v.append(None)
            out[int(c[0])] = (v + [None] * 3)[:3]
    return {'項目': items, 'タイム': out} if items and out else None

def fetch(ymd, jcd, r):
    u = f'https://race.boatcast.jp/txt/{jcd}/bc_oriten_{ymd}_{jcd}_{int(r):02d}.txt'
    p = subprocess.run(['curl', '-sS', '-f', '--max-time', '20', u], capture_output=True)
    return parse(p.stdout.decode('utf-8', 'replace')) if p.returncode == 0 else None

def adjust(tz, wk):
    """wk: 枠番の並び → (段階3 × 艇数 の加点, 使った項目名)。使えるタイムが無ければ (None, [])"""
    if not tz: return None, []
    M = json.load(open(os.path.join(BASE, 'tenji_weights.json'), encoding='utf-8')); add = [[0.0] * len(wk) for _ in range(3)]; used = []
    lap = sum((tz['タイム'].get(w) or [None])[0] is not None for w in wk) >= 2; W = M['W' if lap else 'W_一周なし']
    for j in range(3):
        v = [(tz['タイム'].get(w) or [None] * 3)[j] for w in wk]; ok = [x for x in v if x is not None]
        if len(ok) < 2: continue
        m = sum(ok) / len(ok); k = 2 if j == 0 and tz['項目'][0] == '半周ラップ' else 1; used.append(tz['項目'][j])
        for i, x in enumerate(v):
            if x is None: continue
            z = max(-2.0, min(2.0, (x - m) * k)) / M['sd'][j]
            for s in range(3): add[s][i] += W[s][j] * z
    return (add, used) if used else (None, [])
