exec(open('/tmp/kyotei_research/base.py').read())
import os,json
T=full['tri'];OD=np.full((N,120),np.nan)
for n,s in enumerate(S):
    p=W+'odds/%s_%s_%02d.json'%s[0]
    if os.path.exists(p):
        try:o=json.load(open(p))
        except Exception:continue
        for i,t in enumerate(P6):OD[n,i]=o.get('-'.join(str(x+1) for x in t),np.nan)
h=~np.isnan(OD).all(1);print('オッズあり',h.sum())
X=np.nan_to_num(OD);ok=X>0;win=R['tri']
# 照合: 的中目のオッズ×100=払戻
d=[(X[n,P6.index(tuple(S[n][4]))]*100,S[n][5]['tri'][0][1]) for n in np.where(h)[0]];print('払戻一致',np.mean([abs(a-b)<=10 for a,b in d]))
mk=np.where(ok,1/np.maximum(X,1),0);mk/=np.maximum(mk.sum(1,keepdims=True),1e-9)
def cell(n,B):
    B=B&ok&h[:,None];k=B.sum();r=win[B];
    races=np.where(B.any(1))[0];st=B.sum(1)[races]*100;rt=(B*win).sum(1)[races]
    bs=[];
    for _ in range(500):
        i=rng.integers(0,len(races),len(races));bs.append(100*rt[i].sum()/st[i].sum())
    print(f'{n} | 目{k} R{len(races)} | 平均確率{100*T[B].mean():.1f} 市場{100*mk[B].mean():.1f} 実的中{100*(r>0).mean():.1f} | オッズ中央{np.median(X[B]):.1f} | 回収{r.sum()/k:.1f} ({np.percentile(bs,2.5):.0f}-{np.percentile(bs,97.5):.0f})')
print('-- 確率帯')
for a,b in((0,.01),(.01,.02),(.02,.04),(.04,.08),(.08,1)):cell(f'確率{a}-{b}',(T>=a)&(T<b))
ev=T*X
print('-- 期待値帯(確率×オッズ) 確率2%以上')
for a,b in((0,.6),(.6,.8),(.8,1),(1,1.3),(1.3,9)):cell(f'EV{a}-{b}',(T>=.02)&(ev>=a)&(ev<b))
print('-- 確率8%以上 × 期待値')
for a,b in((0,.8),(.8,1),(1,9)):cell(f'EV{a}-{b}',(T>=.08)&(ev>=a)&(ev<b))
print('-- 混合確率')
r=np.where(h)[0];ti=np.array([P6.index(tuple(S[n][4])) for n in r])
for w in(0,.2,.4,.6,1):
    q=np.power(np.maximum(T[r],1e-9),w)*np.power(np.maximum(mk[r],1e-9),1-w);q/=q.sum(1,keepdims=True);print('モデル比率',w,'logloss %.4f'%-np.log(q[np.arange(len(r)),ti]).mean())
