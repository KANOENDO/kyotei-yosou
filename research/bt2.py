# 全7券種の比較。予想(確率)は同じまま、買い目だけを替える。sys.argv[1]=モデル名(cur/add)
import collections,pickle,itertools,numpy as np,glob,sys
W='/tmp/kyotei_research/';mn=sys.argv[1]
Q={s[0]:s for s in pickle.load(open(W+'ys2.pkl','rb'))};S=[];P=[]
for pat,f0 in(('wf_2026*.pkl',0),('new_*.pkl',1)):
    for f in sorted(glob.glob(W+pat)):
        k,o=pickle.load(open(f,'rb'));m=np.array([(x[0]>='20261118') if f0 else True for x in k])
        S+=[Q[x] for x,z in zip(k,m) if z];P.append(o[mn][m].astype('float32'))
P=np.concatenate(P);N=len(S);date=np.array([s[0][0] for s in S]);r=np.random.default_rng(0)
assert len({s[0] for s in S})==N
P6=list(itertools.permutations(range(6),3));IA=np.array(P6);c2=list(itertools.permutations(range(6),2));q2=list(itertools.combinations(range(6),2));q3=list(itertools.combinations(range(6),3));c1=[(i,) for i in range(6)]
hit={'win':lambda t,c:t[0]==c[0],'plc':lambda t,c:c[0] in t[:2],'ex':lambda t,c:t[:2]==c,'qn':lambda t,c:set(t[:2])==set(c),'wd':lambda t,c:set(c)<=set(t),'tri':lambda t,c:t==c,'trio':lambda t,c:set(t)==set(c)}
K=[('win','単勝',c1),('plc','複勝',c1),('ex','2連単',c2),('qn','2連複',q2),('wd','拡連複',q2),('trio','3連複',q3),('tri','3連単',P6)]
A={};R={}
for k,_,cs in K:
    A[k]=P@np.array([[hit[k](t,c) for c in cs] for t in P6],'float32');T=np.zeros((N,len(cs)),'float32');ix={c:i for i,c in enumerate(cs)}
    for n,s in enumerate(S):
        for c,p,_ in s[5].get(k,[]):
            z=tuple(int(x)-1 for x in c.split('-'));z=z if k in('ex','tri') else tuple(sorted(z))
            T[n,ix[z]]=p
        for f in s[6]:
            for c,i in ix.items():
                if f-1 in c:T[n,i]=100
    R[k]=T
e=[date<'20261001',(date>='20261001')&(date<='20261117'),date>='20261118'];print(mn,N,[int(x.sum()) for x in e])
print('払戻の欠け',{k:int((R[k].sum(1)==0).sum()) for k in R})
print('券種 案 | 買うR | 点/R | 的中% | 全体 | 95%幅 | 1-9月 | 10/1-11/17 | 11/18-12/31 | 1Rの払戻の標準偏差(賭け金比)')
big=A['win'].max(1)>=.75
def rep(n,k,B):
    st=100*B.sum(1);rt=(B*R[k]).sum(1);s=st>0
    if s.sum()<300:return
    a,b=st[s],rt[s];i=r.integers(0,len(a),(200,len(a)));x=b[i].sum(1)/a[i].sum(1);lo,hi=np.percentile(x,[2.5,97.5])*100
    g=[100*rt[z].sum()/max(1,st[z].sum()) for z in e]
    print(f'{n} | {s.sum()} | {B[s].sum(1).mean():.1f} | {100*(b>0).mean():.1f} | {100*b.sum()/a.sum():.1f} | {lo:.0f}-{hi:.0f} | '+' | '.join('%.1f'%z for z in g)+f' | {(b/a).std():.2f}')
def top(k,n,s=None):
    B=np.zeros_like(A[k]);np.put_along_axis(B,np.argsort(-A[k],1)[:,:n],1,1)
    if s is not None:B[~s]=0
    return B

day=np.array([s[0][0] for s in S]);ud,di=np.unique(day,return_inverse=True);print('案 | 回収% | 払戻上位0.1%のRを除く | 的中時に払戻100円の割合 | 的中時平均払戻 | 1日12R×1,000円: プラスの日% / 1日の損益の中央 / 30日の損益の5%-95%')
D=collections.defaultdict(list)
for n,s0 in enumerate(S):D[s0[0][:2]].append(n)
G2=[g for g in D.values() if len(g)>=10]
def ex(n,k,B):
    st=100*B.sum(1);rt=(B*R[k]).sum(1);m=st>0;a,b=st[m],rt[m];c=b<=np.quantile(b,.999);h=(B*R[k])[(B>0)&(R[k]>0)]
    pl=np.zeros(N);pl[m]=1000*(b/a-1);d=np.array([pl[g].sum() for g in G2]);z=d[r.integers(0,len(d),(5000,30))].sum(1)
    print(f"{n} | {100*b.sum()/a.sum():.1f} | {100*b[c].sum()/a[c].sum():.1f} | {100*(h==100).mean():.0f} | {h.mean():.0f} | {100*(d>0).mean():.0f} / {np.median(d):.0f} / {np.percentile(z,5):.0f}〜{np.percentile(z,95):.0f} | 平均購入R/日 {np.mean([m[g].sum() for g in G2]):.1f}")
ex('3連単 上位5点','tri',top('tri',5));ex('3連単 ≧10%','tri',(A['tri']>=.1)*np.float32(1));ex('3連複 上位3点','trio',top('trio',3));ex('2連複 ≧40%','qn',(A['qn']>=.4)*np.float32(1));ex('拡連複 ≧70%','wd',(A['wd']>=.7)*np.float32(1))
ex('単勝 上位1点','win',top('win',1));ex('単勝 ≧80%','win',(A['win']>=.8)*np.float32(1));ex('複勝 上位1点','plc',top('plc',1));ex('複勝 ≧90%','plc',(A['plc']>=.9)*np.float32(1))
