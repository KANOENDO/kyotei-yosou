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

print('レース単位: モデルの1号艇1着確率<しきい値 かつ 3連単確率>=p の目\n手法 | 1号艇< | 確率>= | 点 | R | 的中 | 平均確率%→的中% | 回収%(95%幅) | 最高配当3本を除く | 1-6月 | 7-11/17 | 11/18-12/31(選定に未使用) | 対象3場')
ym=np.array([k[0] for k in keys])
def ln(n,a,p,ex=None):
    T=M[n];W=T@F;s=(W[:,0]<a)
    if ex is not None:s&=ex
    G=(T>=p)&s[:,None];x=(G*pt).sum(1);y=G.sum(1).astype(float)
    if y.sum()<10:return
    X=np.bincount(day,x,nd);Y=np.bincount(day,y,nd);z=X[BT].sum(1)/np.maximum(1,Y[BT].sum(1));f=lambda m:f"{x[m].sum()/max(1,y[m].sum()):.0f}({int(y[m].sum())})";pays=np.sort(pt[G&(pt>0)])
    print(f"{NM[n]} | {a} | {p} | {int(y.sum())} | {(y>0).sum()} | {len(pays)} | {100*T[G].mean():.1f}→{100*len(pays)/y.sum():.1f} | {x.sum()/y.sum():.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}) | {(x.sum()-pays[-3:].sum())/y.sum():.1f} | {f(ym<'20260701')} | {f((ym>='20260701')&(ym<'20261118'))} | {f(new)} | {f(np.isin(v,['24','18','19']))}")
for n in('cur','add','gb','gb3','nn'):ln(n,.35,.1)
for a in(.25,.3,.4,.45):ln('cur',a,.1)
for p in(.06,.08,.12):ln('cur',.35,p)
W=M['cur']@F;s=W[:,0]<.35;G=(M['cur']>=.1)&s[:,None];print('\n当たりの配当(円)',np.sort(pt[G&(pt>0)]).astype(int)[::-1][:25]);i,j=np.where(G);import collections;print('場',collections.Counter(NV[v[q]] for q in i).most_common(8));print('頭の艇',collections.Counter(int(IA[q,0]+1) for q in j))
s2=(W.argmax(1)!=0);print('1号艇が本命でない',s2.sum())
