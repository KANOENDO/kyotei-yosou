# 過去の確定ログ(reports)に書かれた確定時オッズと、締切時オッズの比較
import re,glob,csv,json,os,sys,numpy as np
OD=sys.argv[1];J={'大村':'24','徳山':'18','下関':'19'};V={};RES={}
for x in csv.DictReader(open('kyotei_log.csv',encoding='utf-8-sig')):V[x['日付']]=J.get(x['場']);RES[(x['日付'],int(x['R']))]=x
rows=[];miss=set();seen=set()
for p in sorted(glob.glob('reports/kyotei_*.md')):
    y=p[-11:-3];d=f'{y[:4]}-{y[4:6]}-{y[6:]}';t=open(p,encoding='utf-8').read();i=t.find('## 確定ログ')
    if i<0:continue
    hm=None
    for b in re.split(r'\n(?=###? )',t[i:]):
        z=re.match(r'## 確定ログ\s*(\d+):(\d\d)',b)
        if z:hm=int(z[1])*60+int(z[2])
        m=re.search(r'^### (?:\S+\s*?)??(\d{1,2})R\D*?(\d+):(\d\d)',b,re.M)
        if not m:continue
        r=int(m[1]);dl=int(m[2])*60+int(m[3]);q=re.search(r'オッズ(?:取得|更新)[^\n]{0,16}?(\d+):(\d\d)',b);lead=dl-int(q[1])*60-int(q[2]) if q else dl-hm if hm else None
        o={}
        for k,v in re.findall(r'(?<![\d-])(\d-\d-\d)(?:\(\d+\))?\s*(?:オッズ)?\s*(\d+\.\d+)(?!%)',b)+re.findall(r'\| (\d-\d-\d) \| \d+ \|(?: [\d.]+% \|)? ([\d.]+) \|',b):o.setdefault(k,float(v))
        bet=RES.get((d,r),{}).get('買い目','');o={k:v for k,v in o.items() if k+'(' in bet}
        f=f'{OD}/{y}_{V.get(d)}_{r:02d}.json'
        if not o or lead is None or lead<0 or (d,r) in seen:continue
        if not os.path.exists(f):miss.add((d,r));continue
        seen.add((d,r));c=json.load(open(f))
        rows+=[(d,r,k,lead,v,c[k],RES[(d,r)]['結果着順']==k) for k,v in o.items() if c.get(k)]
if __name__=='__main__':
    L=np.array([x[3] for x in rows]);a=np.array([x[4] for x in rows]);c=np.array([x[5] for x in rows]);h=np.array([x[6] for x in rows]);q=c/a
    print('レース',len(seen),'点',len(rows),'締切時オッズなし',len(miss),'確定から締切まで(分) 中央',np.median(L),'範囲',np.percentile(L,[5,95]))
    print('区分 | 点 | 締切時÷確定時の中央 | 10-90%点 | 2割以上低下 | 2割以上上昇 | 平均比')
    def s(n,m):
        if m.sum()>=20:z=q[m];print(f'{n} | {m.sum()} | {np.median(z):.2f} | {np.percentile(z,10):.2f}-{np.percentile(z,90):.2f} | {100*(z<=.8).mean():.0f}% | {100*(z>=1.2).mean():.0f}% | {z.mean():.2f}')
    s('全体',L>-99)
    for lo,hi in((0,8),(8,12),(12,16),(16,25),(25,99)):s(f'{lo}〜{hi}分前',(L>=lo)&(L<hi))
    for lo,hi in((0,10),(10,20),(20,40),(40,999)):s(f'確定時{lo}〜{hi}倍',(a>=lo)&(a<hi))
    for x,y in(('20261015','20261031'),('20261101','20261117')):s(x+'〜',np.array([x<=w[0].replace('-','')<=y for w in rows]))
    s('的中した目',h);s('外れた目',~h)
    d=sorted({x[0] for x in rows});rng=np.random.default_rng(0);by={w:q[[x[0]==w for x in rows]] for w in d}
    b=[np.median(np.concatenate([by[w] for w in rng.choice(d,len(d))])) for _ in range(500)];print('中央の95%幅(日単位)',np.percentile(b,[2.5,97.5]).round(3),'日数',len(d))
    e=1/q;print('確定時に割安(期待値1)でも締切時に1以上を保つのに必要な確定時の期待値: 半数 %.2f / 8割 %.2f'%(np.median(e),np.percentile(e,80)))
