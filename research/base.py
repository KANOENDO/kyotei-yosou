import pickle,itertools,numpy as np,collections
W='/tmp/kyotei_research/'
S=pickle.load(open(W+'s.pkl','rb'));S=[s for s in S if s[1].shape[0]==6];te,M=pickle.load(open(W+'m.pkl','rb'));S=[S[i] for i in te]
P6=list(itertools.permutations(range(6),3));N=len(S);rng=np.random.default_rng(0)
date=np.array([s[0][0] for s in S]);jcd=np.array([s[0][1] for s in S]);late=date>='20261025';wind=np.array([s[7][0] for s in S])
# 各券種のreturnテーブル(100円あたり): 返還込み
def table(kind,combos,ordered):
    R=np.zeros((N,len(combos)));ix={c:i for i,c in enumerate(combos)}
    for n,s in enumerate(S):
        for c,p,_ in s[5].get(kind,[]):
            k=tuple(int(x)-1 for x in c.split('-'))
            if k in ix:R[n,ix[k]]=p
        for f in s[6]:
            for c,i in ix.items():
                if f-1 in c:R[n,i]=100
    return R
c2=list(itertools.permutations(range(6),2));q2=list(itertools.combinations(range(6),2));q3=list(itertools.combinations(range(6),3));c1=[(i,) for i in range(6)]
R=dict(tri=table('tri',P6,1),ex=table('ex',c2,1),qn=table('qn',q2,0),trio=table('trio',q3,0),win=table('win',c1,1))
IA=np.array(P6)
def agg(P):
    out={'tri':P};
    out['ex']=np.stack([P[:,(IA[:,0]==a)&(IA[:,1]==b)].sum(1) for a,b in c2],1)
    out['qn']=np.stack([out['ex'][:,c2.index((a,b))]+out['ex'][:,c2.index((b,a))] for a,b in q2],1)
    out['trio']=np.stack([P[:,[i for i,t in enumerate(P6) if set(t)==set(c)]].sum(1) for c in q3],1)
    out['win']=np.stack([P[:,IA[:,0]==a].sum(1) for a in range(6)],1);return out
def topk(p,k,mask=None):
    q=p.copy()
    if mask is not None:q[:,~mask]=-1
    i=np.argsort(-q,1)[:,:k];B=np.zeros_like(p);np.put_along_axis(B,i,1,1);return B
def rep(name,kind,B,sel=None):
    sel=np.ones(N,bool) if sel is None else sel
    st=(B*100).sum(1);rt=(B*R[kind]).sum(1);s=sel&(st>0);n=s.sum()
    if n<30:print(name,'| n<30');return
    a,b=st[s],rt[s];f=lambda m:100*rt[m&s].sum()/max(1,st[m&s].sum())
    bs=[];
    for _ in range(300):
        i=rng.integers(0,n,n);bs.append(100*b[i].sum()/a[i].sum())
    lo,hi=np.percentile(bs,[2.5,97.5])
    print(f'{name} | {n} | {100*(b>0).mean():.1f} | {100*b.sum()/a.sum():.1f} | {lo:.0f}-{hi:.0f} | {f(~late):.1f} | {f(late):.1f}')
H='案 | R数 | 的中% | 回収% | 95%幅 | 前半 | 後半'
A={k:agg(v) for k,v in M.items()}
full=A['特徴量追加(展示込み)'];cur=A['現行v2(展示込み)'];p1=full['win']
big={'大村':'24','徳山':'18','下関':'19'};my=np.isin(jcd,list(big.values()))
