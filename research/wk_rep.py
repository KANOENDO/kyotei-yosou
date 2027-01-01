# 特徴量の比較: 当てやすさ(logloss)と回収率。同じレースどうしの差で比べる
import pickle,glob,json,os,itertools,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';Q={s[0]:s for s in pickle.load(open(W+'ys2.pkl','rb'))}
P6=list(itertools.permutations(range(6),3));F=np.array([[t[0]==c for c in range(6)] for t in P6],'float32');S2=np.array([[c in t[:2] for c in range(6)] for t in P6],'float32');ix={'-'.join(str(x+1) for x in t):i for i,t in enumerate(P6)}
K=[];P={}
for f in sorted(glob.glob(W+'wk_2026*.pkl')):
    k,o=pickle.load(open(f,'rb'));K+=k
    for n in o:P.setdefault(n,[]).append(o[n])
P={n:np.concatenate(v) for n,v in P.items()};N=len(K);r=np.arange(N);d=np.array([k[0] for k in K])
T=np.zeros((N,120));WN=np.zeros((N,6));PL=np.zeros((N,6));ti=np.zeros(N,int);OW=np.zeros((N,6));OP=np.zeros((N,6));has=np.zeros(N,bool)
for i,k in enumerate(K):
    s=Q[k];ti[i]=P6.index(tuple(s[4]))
    for c,y,_ in s[5]['tri']:T[i,ix[c]]=y
    for c,y,_ in s[5].get('win',[]):WN[i,int(c)-1]=y
    for c,y,_ in s[5].get('plc',[]):PL[i,int(c)-1]=y
    for b in s[6]:
        WN[i,b-1]=PL[i,b-1]=100
        for j,t in enumerate(P6):
            if b-1 in t:T[i,j]=100
    p=W+'oddstf/%s_%s_%02d.json'%k
    if os.path.exists(p):
        o=json.load(open(p));has[i]=1;OW[i]=[x or 0 for x in o['win']];OP[i]=[(x or [0])[0] for x in o['plc']]
print('R',N,min(d),max(d),'単複オッズあり',has.sum());rng=np.random.default_rng(0);bt=rng.integers(0,N,(300,N));L={};Z={}
for n,p in P.items():
    w=p@F;q=p@S2;jw=w.argmax(1);jq=q.argmax(1);L[n]=-np.log(p[r,ti]);B=p>=.1;t5=np.argsort(-p,1)[:,:5]
    Z[n]={'5点':(np.full(N,5.),T[r[:,None],t5].sum(1)),'P10':(B.sum(1)*1.,(B*T).sum(1)),'単勝':(np.ones(N),WN[r,jw]),'複勝':(np.ones(N),PL[r,jq])}
    a=has&(w[r,jw]>=.5)&(w[r,jw]*OW[r,jw]>=1);b=has&(q[r,jq]>=.7)&(q[r,jq]*OP[r,jq]>=1);Z[n]['単勝割安']=(a*1.,a*WN[r,jw]);Z[n]['複勝割安']=(b*1.,b*PL[r,jq])
    base='改良' if n.startswith('改良') else '現行';z=L[base]-L[n];hit=w[r,ti//20]
    print(f'{n} | logloss {L[n].mean():.4f} 改善{z.mean():+.4f}±{1.96*z.std()/N**.5:.4f} | 1着的中 {100*(jw==np.array(P6)[ti,0]).mean():.2f}% | '+' '.join(f'{k} {b.sum()/a.sum():.1f}'+(f'({int(a.sum())}点)' if k in('P10','単勝割安','複勝割安') else '') for k,(a,b) in Z[n].items()))
print('回収率の差(基準のモデルとの差、95%幅)')
for n in P:
    base='改良' if n.startswith('改良') else '現行'
    if n==base:continue
    o=[]
    for k in Z[n]:
        (a,b),(c,e)=Z[n][k],Z[base][k];x=b[bt].sum(1)/a[bt].sum(1)-e[bt].sum(1)/c[bt].sum(1);o.append(f'{k} {b.sum()/a.sum()-e.sum()/c.sum():+.1f}({np.percentile(x,2.5):+.1f}〜{np.percentile(x,97.5):+.1f})')
    print(n,'|',' '.join(o))
print('時期別 P10回収率');
for n in P:
    a,b=Z[n]['P10'];print(n,[round(b[m].sum()/a[m].sum(),1) for m in (d<'20260401',(d>='20260401')&(d<'20260701'),(d>='20260701')&(d<'20261001'),d>='20261001')])
