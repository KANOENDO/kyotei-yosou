# 固定基準の判定: 確率≧10% かつ 確率×締切時オッズ≧1。new=無作為抽出の全国(発見に使った3場分は除く) / old=発見に使った3場分
import sys,json,glob,os,pickle,itertools,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';mode=sys.argv[1]
L={tuple(k) for k in json.load(open(W+'list2.json'))};P6=list(itertools.permutations(range(1,7),3));nm=['-'.join(map(str,t)) for t in P6]
Q={s[0]:s for s in pickle.load(open(W+'ys.pkl','rb'))};D={'cur':[],'add':[]};races=0;ok=[0,0]
rng=np.random.default_rng(0)
for f in sorted(glob.glob(W+'wf_2026*.pkl')):
    ks,o=pickle.load(open(f,'rb'))
    for i,k in enumerate(ks):
        if (k in L)!=(mode=='new'):continue
        p=W+'odds/%s_%s_%02d.json'%k
        if not os.path.exists(p):continue
        od=json.load(open(p));x=np.array([od.get(n,0) for n in nm]);races+=1;s=Q[k];w=np.zeros(120)
        for c,y,_ in s[5].get('tri',[]):
            w[nm.index(c)]=y;ok[1]+=1;ok[0]+=abs(x[nm.index(c)]*100-y)<=max(10,.005*y)
        for b in s[6]:
            for j,t in enumerate(P6):
                if b in t:w[j]=100
        for m in D:
            for j in np.where((o[m][i]>=.1)&(x>0))[0]:D[m].append((races,o[m][i][j],x[j],w[j],int(k[0]),k[1]))
print(mode,'レース',races,'払戻一致 %.3f'%(ok[0]/max(1,ok[1])))
for m in D:
    a=np.array([x[:5] for x in D[m]],float);ev=a[:,1]*a[:,2];print('##',m,'| 点 | R | 的中% | 平均確率% | 回収% | 95%幅')
    def c(n,s):
        b=a[s]
        if len(b)<20:print(n,len(b));return
        u,ix=np.unique(b[:,0],return_inverse=True);pay=np.bincount(ix,b[:,3]);n1=np.bincount(ix);z=[]
        for _ in range(1000):
            i=rng.integers(0,len(u),len(u));z.append(pay[i].sum()/n1[i].sum())
        print(f'{n} | {len(b)} | {len(u)} | {100*(b[:,3]>0).mean():.1f} | {100*b[:,1].mean():.1f} | {b[:,3].mean():.1f} | {np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}')
    c('確率≧10% 全部',ev>-1);c('★EV≧1(固定基準)',ev>=1)
    for lo,hi in((0,.6),(.6,.8),(.8,1),(1,1.2),(1.2,9)):c(f'  EV{lo}-{hi}',(ev>=lo)&(ev<hi))
    c('  ★ 1-6月',(ev>=1)&(a[:,4]<20260701));c('  ★ 7-11月',(ev>=1)&(a[:,4]>=20260701))
