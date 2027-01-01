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
print('## A 人気順位別(3連単を全Rで1点買い=市場の癖)\n人気 | 的中% | 回収%')
for lo,hi in[(1,1),(2,3),(4,6),(7,10),(11,20),(21,40),(41,80),(81,120)]:
    x=[(p,r) for s in S for c,p,r in s[5]['tri']];h=[p for p,r in x if lo<=r<=hi];print(f'{lo}-{hi} | {100*len(h)/N:.1f} | {sum(h)/N/(hi-lo+1):.1f}')
print('\n## B 券種×点数(追加モデル)\n'+H)
for kind,ks in[('win',[1]),('ex',[1,2,3,5]),('qn',[1,2,3]),('trio',[1,2,3,5]),('tri',[1,3,5,6,8,12,20,30])]:
    for k in ks:rep(f'{kind} 上位{k}点',kind,topk(full[kind],k))
print('\n## C モデル比較(3連単上位5点)\n'+H)
for n in A:rep(n,'tri',topk(A[n]['tri'],5))
print('\n## D 1号艇頭固定\n'+H)
h1=IA[:,0]==0;B1=topk(full['tri'],5,h1)
rep('モデル自由 上位5','tri',topk(full['tri'],5));rep('1頭固定+2,3着モデル5点','tri',B1)
def fm(b,c):
    B=np.zeros((N,120))
    for i,t in enumerate(P6):
        if t[0]==0 and t[1]+1 in b and t[2]+1 in c:B[:,i]=1
    return B
rep('固定 1-23-234 4点','tri',fm((2,3),(2,3,4)));rep('固定 1-234-234 6点','tri',fm((2,3,4),(2,3,4)));rep('固定 1-全-全 20点','tri',fm((2,3,4,5,6),(2,3,4,5,6)))
rep('1号艇 単勝','win',topk(np.tile([1.,0,0,0,0,0],(N,1)),1))
for t in(.5,.6,.7,.8):rep(f'1頭固定5点 1号艇確率≧{t}','tri',B1,p1[:,0]>=t)
for a,b in((0,.3),(.3,.4),(.4,.5),(.5,.6)):rep(f'1頭固定5点 1号艇確率{a}-{b}','tri',B1,(p1[:,0]>=a)&(p1[:,0]<b))
print('\n## E 1号艇を外す(1号艇が弱い時、1以外の頭5点)\n'+H)
for t in(.3,.35,.4,.45,.5):rep(f'1号艇確率<{t} 1以外頭5点','tri',topk(full['tri'],5,~h1),p1[:,0]<t)
print('\n## F 場別\n'+H)
for n,j in big.items():
    s=jcd==j;print(n,'1号艇1着率 %.1f%%'%(100*np.mean([S[i][4][0]==0 for i in np.where(s)[0]])))
    rep(n+' 1頭固定5点','tri',B1,s);rep(n+' モデル自由5点','tri',topk(full['tri'],5),s)
rep('3場合計 1頭固定','tri',B1,my);rep('3場合計 自由','tri',topk(full['tri'],5),my)
print('\n場 1着率 と 1頭固定5点回収率')
for j in sorted(set(jcd)):
    s=jcd==j;print(j,s.sum(),'%.1f'%(100*np.mean([S[i][4][0]==0 for i in np.where(s)[0]])),'%.1f'%(100*(B1*R['tri'])[s].sum()/(B1[s].sum()*100)),end=' / ')
print('\n\n## G 自信度・風で絞る(自由5点)\n'+H)
mx=p1.max(1)
for a,b in((0,.45),(.45,.55),(.55,.65),(.65,.75),(.75,1)):rep(f'本命確率{a}-{b}','tri',topk(full['tri'],5),(mx>=a)&(mx<b))
for a,b in((0,2),(3,4),(5,20)):rep(f'風{a}-{b}m','tri',topk(full['tri'],5),(wind>=a)&(wind<=b))
print('\n## H 人気の穴寄り: 本命頭で確率6-15位だけ買う\n'+H)
for a,b in((1,5),(6,10),(11,15),(16,30)):rep(f'確率{a}-{b}位','tri',topk(full['tri'],b)-topk(full['tri'],a-1) if a>1 else topk(full['tri'],b))
