exec(open('/tmp/kyotei_research/base.py').read())
S0=pickle.load(open(W+'s.pkl','rb'));S0=[S0[i] for i in te];Ex=np.array([s[3] for s in S0]);T=full['tri'];mx=p1.max(1);fav=p1.argmax(1);rk=np.argsort(-p1,1);allr=np.ones(N,bool)
P6a=IA
def B_(f):
    B=np.zeros((N,120))
    for n in range(N):
        for i,t in enumerate(P6):
            if f(n,t):B[n,i]=1
    return B
print(H);t5=topk(T,5);rep('基準 上位5点','tri',t5)
print('-- 組み方')
w=t5*T;w=w/w.sum(1,keepdims=True)*5;rep('5点 確率比例配分','tri',w)
ex=full['ex'];e1=ex.argmax(1)
rep('1-2着固定・3着全流し4点','tri',B_(lambda n,t:(t[0],t[1])==c2[e1[n]]))
rep('1-2着折返し・3着全 8点','tri',B_(lambda n,t:{t[0],t[1]}==set(c2[e1[n]])))
rep('上位3艇BOX 6点','tri',B_(lambda n,t:set(t)==set(q3[full['trio'][n].argmax()])))
rep('本命を2着に置く 上位5','tri',topk(np.where(P6a[None,:,1]==fav[:,None],T,0),5))
rep('本命1着+本命2着 各3点','tri',np.minimum(1,topk(np.where(P6a[None,:,0]==fav[:,None],T,0),3)+topk(np.where(P6a[None,:,1]==fav[:,None],T,0),3)))
rep('6号艇を全消し 上位5','tri',topk(np.where((P6a==5).any(1),0,T),5))
def cum(c):
    o=np.argsort(-T,1);p=np.take_along_axis(T,o,1);k=(np.cumsum(p,1)-p)<c;B=np.zeros_like(T);np.put_along_axis(B,o,k*1.,1);return B
for c in(.2,.3,.4):rep(f'確率合計{c}まで可変点数','tri',cum(c))
for th in(.04,.06,.08,.1):
    B=(T>=th)*1.;rep(f'確率{th}以上の目だけ','tri',B);print('   平均点数%.1f'%B.sum(1)[B.sum(1)>0].mean())
print('-- レース選び(上位5点)')
rno=np.array([s[0][2] for s in S0]);c=Ex[:,:,0]
for a,b in((1,4),(5,8),(9,11),(12,12)):rep(f'{a}-{b}R','tri',t5,(rno>=a)&(rno<=b))
rep('1号艇A1','tri',t5,c[:,0]==3);rep('1号艇だけA1','tri',t5,(c[:,0]==3)&((c[:,1:]==3).sum(1)==0));rep('1号艇B級','tri',t5,c[:,0]<=1)
d=Ex[:,:,4];rep('1号艇が展示1位','tri',t5,(d[:,0]<=d.min(1))&(d.min(1)>0));rep('1号艇が展示1位かつ確率≧.65','tri',t5,(d[:,0]<=d.min(1))&(mx>=.65)&(fav==0))
gap=np.sort(p1,1)[:,-1]-np.sort(p1,1)[:,-2]
rep('1位と2位の確率差≧.6','tri',t5,gap>=.6)
con=-np.sort(-T,1)[:,:5].sum(1)*-1
for a,b in((0,.25),(.25,.35),(.35,.45),(.45,1)):rep(f'上位5点の確率合計{a}-{b}','tri',t5,(con>=a)&(con<b))
print('-- 券種の組合せ')
q=topk(full['qn'],2);t3=topk(T,3)
def mix(sel,n):
    r=(q*R['qn']).sum(1)+(t3*R['tri']).sum(1);print(f'{n} | {sel.sum()} | {100*(r[sel]>0).mean():.1f} | {100*r[sel].sum()/(500*sel.sum()):.1f}')
mix(allr,'2連複2点+3連単3点 全R');mix(mx>=.75,'同 本命≧.75')
