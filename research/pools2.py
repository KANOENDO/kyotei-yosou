# 3連単の締切時オッズから逆算した確率と、各券種の市場(0.75/オッズ)・モデルの誤差を同じレースで比較
b=open('/tmp/claude-0/s/269124381309/scratchpad/exp/bt.py').read().split("print('払戻の欠け'")[0]
import sys,json,os;sys.argv=['x','cur'];exec(b)
nm=['-'.join(str(a+1) for a in t) for t in P6];I=[];X3=[]
for i,s in enumerate(S):
    p='/tmp/claude-0/s/269124381309/scratchpad/exp/odds/%s_%s_%02d.json'%tuple(s[0])
    if os.path.exists(p):
        d=json.load(open(p));x=np.array([d.get(n,0) or 0 for n in nm],float)
        if (x>0).all():I.append(i);X3.append(1/x)
I=np.array(I);T3=np.array(X3);T3/=T3.sum(1,keepdims=True);g=np.random.default_rng(0);print('R',len(I))
for k,n,cs in K[:1]+K[2:4]+K[5:6]:
    B=T3@np.array([[hit[k](t,c) for c in cs] for t in P6],float);X=R[k][I];w=X.argmax(1);a=np.arange(len(I));o=X[a,w]/100;ok=(X>0).sum(1)==1
    lm=-np.log(np.minimum(.75/np.maximum(o,1e-9),.97));l3=-np.log(B[a,w]);lp=-np.log(np.maximum(A[k][I][a,w],1e-9));d=(l3-lm)[ok];q=np.percentile(d[g.integers(0,len(d),(1000,len(d)))].mean(1),(2.5,97.5))
    print(f"{n} | 市場 {lm[ok].mean():.3f} | 3連単オッズから逆算 {l3[ok].mean():.3f} | モデル {lp[ok].mean():.3f} | 逆算−市場 {d.mean():+.3f}({q[0]:+.3f}〜{q[1]:+.3f})")
