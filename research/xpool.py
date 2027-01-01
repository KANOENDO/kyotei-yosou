# 3連単の締切時オッズから逆算した単勝・2着内確率で、単勝・複勝の割安を選ぶ。基準は既存の固定基準と同じ(単勝p>=50%,複勝p>=70%, p×オッズ(下限)>=1, 1R1点)。結果を見る前に固定
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/venue.py').read().split("def show(")[0];exec(src)
nm=['-'.join(str(a+1) for a in t) for t in P6];I=[];X=[];W1=[];P1=[]
for i,k in enumerate(keys):
    p=W_+'odds/%s_%s_%02d.json'%k if False else '/tmp/claude-0/s/269124381309/scratchpad/exp/odds/%s_%s_%02d.json'%k;q=p.replace('/odds/','/oddstf/')
    if os.path.exists(p) and os.path.exists(q):
        d=json.load(open(p));x=np.array([d.get(n,0) or 0 for n in nm],float);o=json.load(open(q))
        if (x>0).all():I.append(i);X.append(x);W1.append([z or 0 for z in o['win']]);P1.append([(z or [0])[0] for z in o['plc']])
print('レース',len(I))
if len(I)>100:
    I=np.array(I);mk=1/np.array(X);mk/=mk.sum(1,keepdims=True);q=np.arange(len(I));W1=np.array(W1);P1=np.array(P1)
    for n,T in(('3連単オッズ',mk),('現行モデル',M['cur'][I]),('両方の平均(対数)',None)):
        if T is None:T=np.sqrt(mk*M['cur'][I]);T=T/T.sum(1,keepdims=True)
        for A,od,pay,g,l in((F,W1,pw[I],.5,'単勝'),(F2,P1,pp[I],.7,'複勝')):
            p=T@A;j=p.argmax(1);v=pay[q,j];k=(p[q,j]>=g)&(p[q,j]*od[q,j]>=1)
            z=v[k][rng.integers(0,max(1,k.sum()),(2000,k.sum()))].mean(1) if k.sum()>5 else [0]
            print(n,l,'毎R %.1f'%v.mean(),'| 割安',k.sum(),'点 平均p%.1f 的中%.1f 回収%.1f(%.0f-%.0f)'%(100*p[q,j][k].mean(),100*(v[k]>0).mean(),v[k].mean(),*np.percentile(z,(2.5,97.5))) if k.sum() else '0')
