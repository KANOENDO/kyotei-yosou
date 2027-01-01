# 単勝: 市場(単勝の締切時オッズ)の確率とモデルの確率を対数で混ぜる(Benter方式)。重みは半年で決め、別の半年で評価。基準は割安度(合成確率×オッズ)のしきい値ごとに全部表示
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/lab.py').read().split("def line(")[0].replace("print('R',len(I))","");exec(src)
from scipy.optimize import minimize
ok=(O1>0).sum(1)>=5;I=I[ok];O1=O1[ok];W1=W1[ok];y=O[I][:,0];a=np.arange(len(I));half=np.array([keys[i][0]<'20260701' for i in I])
mk=np.where(O1>0,1/np.where(O1>0,O1,1),1e-4);mk/=mk.sum(1,keepdims=True);ll=lambda P:-np.log(np.maximum(P[a,y],1e-9)).mean()
print('R',len(I),'市場だけ %.4f'%ll(mk))
def rep(n,m,hc=1.):
    x=(m*W1).sum(1)*hc;c=m.sum(1).astype(float);b=rng.integers(0,len(I),(2000,len(I)));z=x[b].sum(1)/np.maximum(1,c[b].sum(1));v=(m&(W1>0)).sum()
    print(f"  {n} | 点 {int(c.sum())} | 的中 {100*v/max(1,c.sum()):.1f}% | 回収 {x.sum()/max(1,c.sum()):.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}) | 1割下がると {.9*x.sum()/max(1,c.sum()):.1f}")
for n in('cur','nn'):
    p=M[n][I]@F;P=np.zeros_like(p);ws=[]
    for s,t in((half,~half),(~half,half)):
        def f(w,s=s):
            z=w[0]*np.log(p[s]+1e-9)+w[1]*np.log(mk[s]);z-=z.max(1,keepdims=True);q=np.exp(z);q/=q.sum(1,keepdims=True);return -np.log(q[np.arange(s.sum()),y[s]]+1e-12).mean()
        w=minimize(f,[.5,.5],method='Nelder-Mead').x;ws.append(w.round(2));z=w[0]*np.log(p[t]+1e-9)+w[1]*np.log(mk[t]);z=np.exp(z-z.max(1,keepdims=True));P[t]=z/z.sum(1,keepdims=True)
    print(NM[n],'モデルだけ %.4f 混ぜた %.4f'%(ll(p),ll(P)),'重み モデル/市場',[list(w) for w in ws])
    for nm_,Q in(('モデルだけ',p),('混ぜた',P)):
        for th in(1,1.1,1.2,1.3):rep(f'{nm_} 割安度>={th} 確率20%以上の全艇',(Q*O1>=th)&(Q>=.2))
        for th in(1,1.1,1.2,1.3):rep(f'{nm_} 割安度>={th} 本命だけ50%以上',(Q*O1>=th)&(Q>=.5))
