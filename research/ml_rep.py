# 3手法の比較。現行(cur)・追加版(add)・GB1着のみ(gb)・GB1〜3着・RF・NN、および参考として NN と GB3 の平均
import pickle,glob,json,os,itertools,sys,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';P6=list(itertools.permutations(range(6),3));IA=np.array(P6)
MS=[f'2026{m:02d}' for m in range(1,13)];K=[k for k in('gb3','rf3','nn') if all(os.path.exists(W+f'ml/{k}_{m}.pkl') for m in(sys.argv[1].split(',') if len(sys.argv)>1 else MS))]
if len(sys.argv)>1:MS=sys.argv[1].split(',')
Q={s[0]:s for s in pickle.load(open(W+'ys2.pkl','rb'))};keys=[];M={}
for m in MS:
    R={}
    for f in([W+f'wf_{m}.pkl',W+f'new_{m}.pkl'] if m=='202611' else [W+(f'new_{m}.pkl' if m=='202612' else f'wf_{m}.pkl')]):
        k,o=pickle.load(open(f,'rb'))
        for i,x in enumerate(k):R.setdefault(x,[o[n][i] for n in('cur','add','gb')])
    k0=None
    for n in K:
        k,P=pickle.load(open(W+f'ml/{n}_{m}.pkl','rb'));D=dict(zip(k,P));k0=k0 or [x for x in k if x in R];M.setdefault(n,[]).append(np.array([D[x] for x in k0]))
    for j,n in enumerate(('cur','add','gb')):M.setdefault(n,[]).append(np.array([R[x][j] for x in k0]))
    keys+=k0
M={n:np.concatenate(v).astype(float) for n,v in M.items()}
if 'nn' in M and 'gb3' in M:M['nn+gb3']=(M['nn']+M['gb3'])/2
S=[Q[k] for k in keys];N=len(S);O=np.array([s[4] for s in S]);ix={p:i for i,p in enumerate(P6)};ti=np.array([ix[tuple(o)] for o in O]);day=np.unique([k[0] for k in keys],return_inverse=True)[1];nd=day.max()+1;new=np.array([k[0]>='20261118' for k in keys])
pt=np.zeros((N,120),'float32');pw=np.zeros((N,6));pp=np.zeros((N,6))
for i,s in enumerate(S):
    for c,y,_ in s[5].get('tri',[]):pt[i,ix[tuple(int(x)-1 for x in c.split('-'))]]=y
    for c,y,_ in s[5].get('win',[]):pw[i,int(c)-1]=y
    for c,y,_ in s[5].get('plc',[]):pp[i,int(c)-1]=y
    for b in s[6]:pw[i,b-1]=pp[i,b-1]=100;pt[i,(IA==b-1).any(1)]=100
rng=np.random.default_rng(0);BT=rng.integers(0,nd,(1000,nd));ag=lambda v,s:np.bincount(day[s],v[s],nd)
def ratio(a,b,s):x,y=ag(a,s),ag(b,s);z=x[BT].sum(1)/np.maximum(y[BT].sum(1),1);return x.sum()/max(1,y.sum()),z
NM={'cur':'現行(11材料)','add':'現行方式+材料追加','gb':'GB(1着だけ)','gb3':'GB(1〜3着)','rf3':'ランダムフォレスト(1〜3着)','nn':'ニューラルネット(1〜3着)','nn+gb3':'参考:NNとGBの平均'}
L={n:-np.log(np.maximum(M[n][np.arange(N),ti],1e-9)) for n in M};one=np.ones(N)
F=np.array([[t[0]==c for c in range(6)] for t in P6],float);F2=np.array([[c in t[:2] for c in range(6)] for t in P6],float)
for lab,s in(('1/1〜11/17',~new),('11/18〜12/31',new),('全期間',new|~new)):
    if s.sum()<100:continue
    print(f'\n## {lab} {s.sum()}R\n手法 | 本命1着% | 3連単ll | addとの差(95%幅、−が良い) | 5点回収% | P10 点数・回収%(95%幅) | P10 curとの差(95%幅) | 単勝本命回収%')
    zc=None
    for n in NM:
        if n not in M:continue
        T=M[n];w=T@F;j=w.argmax(1);d,zd=ratio(L[n]-L['add'],one,s);top=np.zeros((N,120));np.put_along_axis(top,np.argsort(-T,1)[:,:5],1,1)
        g=T>=.1;r,z=ratio((g*pt).sum(1),g.sum(1).astype(float),s);rc,zc2=(r,z) if n=='cur' else zc;zc=zc or (r,z);q=lambda z:'%+.1f〜%+.1f'%tuple(np.percentile(z,(2.5,97.5)))
        print(f"{NM[n]} | {100*(j==O[:,0])[s].mean():.2f} | {L[n][s].mean():.4f} | {d:+.4f}({np.percentile(zd,2.5):+.4f}〜{np.percentile(zd,97.5):+.4f}) | {(top*pt).sum(1)[s].sum()/5/s.sum():.1f} | {int(g[s].sum())} {r:.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}) | {r-rc:+.1f}({q(z-zc2)}) | {pw[np.arange(N),j][s].mean():.1f}")
L4={tuple(k) for k in json.load(open(W+'list3.json'))};I=[i for i,k in enumerate(keys) if k in L4 and os.path.exists(W+'oddstf/%s_%s_%02d.json'%k)]
OD=[json.load(open(W+'oddstf/%s_%s_%02d.json'%keys[i])) for i in I];ow=np.array([[x or 0 for x in o['win']] for o in OD]);op=np.array([[(x or [0])[0] for x in o['plc']] for o in OD]);r=np.arange(len(I))
print(f'\n## 単勝・複勝の固定基準(締切時オッズで選んだ参考値) {len(I)}R\n手法 | 単勝 点・回収%(95%幅) | 複勝 点・回収%(95%幅)')
for n in NM:
    if n not in M:continue
    out=[]
    for A,od,pay,g in((F,ow,pw[I],.5),(F2,op,pp[I],.7)):
        p=M[n][I]@A;j=p.argmax(1);k=(p[r,j]>=g)&(p[r,j]*od[r,j]>=1)&(od[r,j]>0);v=pay[r,j][k];z=v[rng.integers(0,len(v),(2000,len(v)))].mean(1);out.append(f'{k.sum()} {v.mean():.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f})')
    print(NM[n],'|',' | '.join(out))
