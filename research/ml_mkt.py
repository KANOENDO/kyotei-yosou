# 締切時オッズ(市場)と各モデルの比較、市場と合わせたときの効果。合わせ方(対数の重み2つ)は上半期で決め、下半期で評価(逆も)
import sys,io,contextlib
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ml_rep.py').read().split("rng=np.random.default_rng(0);BT")[0];sys.argv=['x'];exec(src);NM=eval([l for l in open(W+'ml_rep.py') if l.startswith('NM=')][0][3:])
from scipy.optimize import minimize
nm=['-'.join(str(a+1) for a in t) for t in P6];I=[];X=[]
for i,k in enumerate(keys):
    p=W+'odds/%s_%s_%02d.json'%k
    if os.path.exists(p):
        d=json.load(open(p));x=np.array([d.get(n,0) or 0 for n in nm],float)
        if (x>0).all():I.append(i);X.append(x)
I=np.array(I);X=np.array(X);mk=1/X;mk/=mk.sum(1,keepdims=True);y=ti[I];r=np.arange(len(I));pay=pt[I];half=np.array([keys[i][0]<'20260701' for i in I]);rng=np.random.default_rng(0)
def boot(v):return np.percentile(v[rng.integers(0,len(v),(2000,len(v)))].mean(1),(2.5,97.5))
lm=-np.log(mk[r,y]);print('レース',len(I),'市場(締切時オッズ)の3連単ll %.4f'%lm.mean());print('手法 | 単独ll | 市場と合わせたll | 市場単独との差(95%幅) | モデルの重み/市場の重み | 合成確率×オッズ≧1 点・回収%(95%幅) | 同点数比較:確率上位で1Rあたり0.46点 回収%')
for n in M:
    Lp=np.log(np.maximum(M[n][I],1e-9));Lk=np.log(mk);P=np.zeros_like(mk);ws=[]
    for a,b in((half,~half),(~half,half)):
        def f(w):
            z=w[0]*Lp[a]+w[1]*Lk[a];z-=z.max(1,keepdims=True);q=np.exp(z);return -(z[np.arange(a.sum()),y[a]]-np.log(q.sum(1))).mean()
        w=minimize(f,[.3,.7],method='Nelder-Mead',options=dict(xatol=.003,fatol=1e-6)).x;ws.append(w);z=w[0]*Lp[b]+w[1]*Lk[b];z=np.exp(z-z.max(1,keepdims=True));P[b]=z/z.sum(1,keepdims=True)
    lc=-np.log(P[r,y]);d=lc-lm;g=P*X>=1;q=boot(d);T=M[n][I];th=np.sort(T.ravel())[-int(.46*len(I))];top=T>=th
    # 点ごとの払戻、レース単位で再抽出
    a_=(g*pay).sum(1);b_=g.sum(1);bi=rng.integers(0,len(I),(1000,len(I)));zz=a_[bi].sum(1)/np.maximum(1,b_[bi].sum(1))
    print(f"{NM[n]} | {-np.log(np.maximum(T[r,y],1e-9)).mean():.4f} | {lc.mean():.4f} | {d.mean():+.4f}({q[0]:+.4f}〜{q[1]:+.4f}) | "+' '.join('%.2f/%.2f'%tuple(w) for w in ws)+f" | {b_.sum()} {a_.sum()/max(1,b_.sum()):.1f}({np.percentile(zz,2.5):.0f}-{np.percentile(zz,97.5):.0f}) | {(top*pay).sum()/top.sum():.1f}")
