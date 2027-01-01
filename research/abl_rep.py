import pickle,glob,itertools,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';P6=list(itertools.permutations(range(6),3));ix={p:i for i,p in enumerate(P6)};F=np.array([[q[0]==c for c in range(6)] for q in P6],float)
S=[s for s in pickle.load(open(W+'ys2.pkl','rb')) if s[1].shape[0]==6 and s[0][0]>'20260831'];N=len(S);O=np.array([s[4] for s in S]);ti=np.array([ix[tuple(o)] for o in O]);r=np.arange(N)
day=np.unique([s[0][0] for s in S],return_inverse=True)[1];nd=day.max()+1;rng=np.random.default_rng(0);BT=rng.integers(0,nd,(2000,nd));cn=np.bincount(day)
pt=np.zeros((N,120))
for i,s in enumerate(S):
    for c,y,_ in s[5].get('tri',[]):pt[i,ix[tuple(int(x)-1 for x in c.split('-'))]]=y
    for b in s[6]:pt[i,(np.array(P6)==b-1).any(1)]=100
def ci(d):x=np.bincount(day,d,nd);return np.percentile(x[BT].sum(1)/cn[BT].sum(1),(2.5,97.5))
def rr(T):g=T>=.1;a=np.bincount(day,(g*pt).sum(1),nd);b=np.bincount(day,g.sum(1),nd);return 100*0+a.sum()/b.sum(),a[BT].sum(1)/b[BT].sum(1)
for k,nm in(('cur','今の方式'),('nn','ニューラルネット')):
    R=[pickle.load(open(f,'rb')) for f in sorted(glob.glob(W+f'abl/{k}_*.pkl'))]
    if not R or not R[0][0].startswith('なし'):continue
    b=R[0][1].astype(float);lb=-np.log(b[r,ti]);l1=-np.log((b@F)[r,O[:,0]]);a1=((b@F).argmax(1)==O[:,0]);R0,Z0=rr(b)
    print(f'## {nm} {N}R | 全部使ったとき: 3連単誤差 {lb.mean():.4f} 1着誤差 {l1.mean():.4f} 本命1着 {100*a1.mean():.2f}% P10回収 {R0:.1f}%\n外した材料 | 3連単誤差の変化(95%幅、＋は悪化) | 1着誤差の変化(95%幅) | 本命1着率の変化(pt) | P10回収率の変化(pt、95%幅)')
    L=[]
    for n,T in R[1:]:
        T=T.astype(float);d=-np.log(T[r,ti])-lb;d1=-np.log((T@F)[r,O[:,0]])-l1;q,q1=ci(d),ci(d1);x,z=rr(T);zz=np.percentile(z-Z0,(2.5,97.5))
        L.append((n.startswith('〔'),-d.mean(),f'{n} | {d.mean():+.4f}({q[0]:+.4f}〜{q[1]:+.4f}) | {d1.mean():+.4f}({q1[0]:+.4f}〜{q1[1]:+.4f}) | {100*(((T@F).argmax(1)==O[:,0]).mean()-a1.mean()):+.2f} | {x-R0:+.1f}({zz[0]:+.1f}〜{zz[1]:+.1f})'))
    for z in sorted(L):print(z[2])
