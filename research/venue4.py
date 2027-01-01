# 仮説「1号艇が弱い(荒れる)場のほうが回収率が高い」の検証。分け方は事前に固定:
#  A) 場を1号艇1着率で8場ずつ3組に分ける。率は2026年1〜6月で計算し、回収率は7〜12月で見る(逆も行い合算=分け方と評価に同じレースを使わない)
#  B) 場ごとの回収率が前半と後半で続くか(順位相関)   C) レース単位: モデルの1号艇1着確率で分ける
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ml_rep.py').read().split("L={n:-np.log")[0];import sys;sys.argv=['x']
src=src.replace("for k in('gb3','rf3','nn')","for k in('gb3','rf3','nn')");exec(src)
NV=dict(zip(['%02d'%i for i in range(1,25)],'桐生 戸田 江戸川 平和島 多摩川 浜名湖 蒲郡 常滑 津 三国 びわこ 住之江 尼崎 鳴門 丸亀 児島 宮島 徳山 下関 若松 芦屋 福岡 唐津 大村'.split()))
F=np.array([[t[0]==c for c in range(6)] for t in P6],float);F2=np.array([[c in t[:2] for c in range(6)] for t in P6],float)
v=np.array([k[1] for k in keys]);h=np.array([k[0]>='20260701' for k in keys]);one=(O[:,0]==0);r=np.arange(N);rng=np.random.default_rng(0);BT=rng.integers(0,nd,(2000,nd))
T=M['cur'];TN=M['nn'];w=T@F;p2=T@F2;top=np.zeros((N,120));np.put_along_axis(top,np.argsort(-T,1)[:,:5],1,1);g=T>=.1
# (払戻, 点数)
R={'5点':((top*pt).sum(1),np.full(N,5.)),'確率10%以上':((g*pt).sum(1),g.sum(1)*1.),'NN確率10%以上':(((TN>=.1)*pt).sum(1),(TN>=.1).sum(1)*1.),'単勝本命':(pw[r,w.argmax(1)],np.ones(N)),'複勝本命':(pp[r,p2.argmax(1)],np.ones(N)),'全120通り均等':(pt.sum(1),np.full(N,120.)),'1号艇単勝':(pw[:,0],np.ones(N)),'1号艇以外の本命だけ単勝':(pw[r,w.argmax(1)]*(w.argmax(1)>0),(w.argmax(1)>0)*1.)}
def rec(n,s):
    a,b=R[n];x=np.bincount(day[s],a[s],nd);y=np.bincount(day[s],b[s],nd);z=x[BT].sum(1)/np.maximum(1,y[BT].sum(1));return x.sum()/max(1,y.sum()),z,int(y.sum())


import csv
CO={}
for x in csv.DictReader(open(W+'Y/race_history.csv',encoding='utf-8-sig')):
    if x['進入'].isdigit():CO.setdefault((x['日付'],x['場'],int(x['R'])),{})[int(x['枠'])]=int(x['進入'])
TE={}
for k in keys:
    p=W+'bc/%s_%s_%02d_stt.txt'%k
    if os.path.exists(p):
        d={int(q.split('\t')[1]):int(q.split('\t')[0]) for q in open(p).read().rstrip().split('\n')[2:] if len(q.split('\t'))>3}
        if len(d)==6:TE[k]=d
cc=[CO.get(k,{}) for k in keys];nat=np.array([all(c.get(b)==b for b in range(1,7)) for c in cc]);b1=np.array([c.get(1,0) for c in cc])
has=np.array([k in TE for k in keys]);same=np.array([k in TE and TE[k]==c for k,c in zip(keys,cc)])
print('全体: 枠なり進入 %.1f%% / 1号艇が1コース %.1f%% / 展示データあり %d うち展示と本番の進入が同じ %.1f%%'%(100*nat.mean(),100*(b1==1).mean(),has.sum(),100*same[has].mean()))
ym=np.array([k[0] for k in keys])
def ln(lab,n,a,p,ex):
    T=M[n];w1=(T@F)[:,0];G=(T>=p)&((w1<a)&ex)[:,None];x=(G*pt).sum(1);y=G.sum(1).astype(float)
    if y.sum()<20:print(lab,NM[n],int(y.sum()),'点(少なすぎ)');return
    X=np.bincount(day,x,nd);Y=np.bincount(day,y,nd);z=X[BT].sum(1)/np.maximum(1,Y[BT].sum(1));h=(pt[G]>0).sum();pays=np.sort(pt[G])[::-1]
    f=lambda m:f"{x[m].sum()/max(1,y[m].sum()):.0f}({int(y[m].sum())})"
    print(f"{lab} | {NM[n]} | {int(y.sum())}点 {(y>0).sum()}R | {100*T[G].mean():.1f}→{100*h/y.sum():.1f}% | {x.sum()/y.sum():.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}) | 上位3本除く{(x.sum()-pays[:3].sum())/y.sum():.0f} | 前半{f(ym<'20260701')} 後半{f(ym>='20260701')}")
al=np.ones(N,bool)

L4={tuple(k) for k in json.load(open(W+'list3.json'))};I=np.array([i for i,k in enumerate(keys) if k in L4 and os.path.exists(W+'oddstf/%s_%s_%02d.json'%k)])
OD=[json.load(open(W+'oddstf/%s_%s_%02d.json'%keys[i])) for i in I];ow=np.array([[x or 0 for x in o['win']] for o in OD]);op=np.array([[(x or [0])[0] for x in o['plc']] for o in OD]);q=np.arange(len(I))
print('\n単勝・複勝の割安(固定基準) 手法 | 券種 | 条件 | 点 | 的中% | 回収%(95%幅)')
for n in('cur','nn'):
    for A,od,pay,gg,l in((F,ow,pw[I],.5,'単勝'),(F2,op,pp[I],.7,'複勝')):
        p=M[n][I]@A;j=p.argmax(1);k=(p[q,j]>=gg)&(p[q,j]*od[q,j]>=1)&(od[q,j]>0);val=pay[q,j]
        for lab,m in(('全部',al[I] if 'al' in globals() else np.ones(len(I),bool)),('枠なり進入',nat[I]),('進入が動いた',~nat[I]),('展示データあり',has[I]),(' 展示=本番の進入',same[I]),(' 展示≠本番の進入',(has&~same)[I])):
            x=val[k&m]
            if len(x)<8:print(NM[n],l,lab,len(x));continue
            z=x[rng.integers(0,len(x),(2000,len(x)))].mean(1);print(f"{NM[n]} | {l} | {lab} | {len(x)} | {100*(x>0).mean():.1f} | {x.mean():.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f})")
