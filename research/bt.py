# 全7券種の比較。予想(確率)は同じまま、買い目だけを替える。sys.argv[1]=モデル名(cur/add)
import pickle,itertools,numpy as np,glob,sys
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
G={'win':(1,[.5,.6,.7,.8]),'plc':(1,[.7,.8,.9]),'ex':(4,[.15,.2,.25,.3,.4]),'qn':(3,[.2,.3,.4,.5]),'wd':(3,[.4,.5,.6,.7]),'trio':(5,[.1,.15,.2,.25,.3]),'tri':(5,[.06,.08,.1,.12,.15])}
for k,nm,_ in K:
    for n in range(1,G[k][0]+1):
        if k in('tri','trio') and n in(2,4):continue
        rep(f'{nm} 上位{n}点',k,top(k,n))
    for t in G[k][1]:rep(f'{nm} 確率≧{t:.0%}',k,(A[k]>=t)*np.float32(1))
    rep(f'{nm} 本命75%以上のRで上位1点',k,top(k,1,big))
