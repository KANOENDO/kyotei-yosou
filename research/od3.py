import sys;sys.path.insert(0,'/home/user/kyotei-yosou/tools')
s=open('/tmp/kyotei_research/od2.py').read()
exec(s[:s.index("print('経過")])
from predict_v2 import choose
for nm in('cur','add'):
    T=A[nm]['tri'];ev=T*X
    for th in(.08,.1):
        cell(f'{nm} 確率≧{th}',T>=th)
        for a,b2 in((0,.8),(.8,1),(1,9)):cell(f'   EV{a}-{b2}',(T>=th)&(ev>=a)&(ev<b2))
print('-- 取りガミ回避ルール(現行モデル・1R1000円)')
T=A['cur']['tri'];nm=['-'.join(str(x+1) for x in t) for t in P6];rs=np.where(h)[0]
def ev_(n,f):
    st=[];rt=[]
    for q in rs:
        B=f(q);st.append(sum(B.values()));rt.append(sum(m/100*win[q,i] for i,m in B.items()))
    st=np.array(st);rt=np.array(rt);u=st>0;bs=[]
    for _ in range(1000):
        i=rng.integers(0,len(rs),len(rs));bs.append(100*rt[i].sum()/st[i].sum())
    print(f'{n} | R{u.sum()} | 的中{100*(rt[u]>0).mean():.1f} | 取りガミ{100*((rt>0)&(rt<st))[u].mean():.1f} | 回収{100*rt.sum()/st.sum():.1f} ({np.percentile(bs,2.5):.0f}-{np.percentile(bs,97.5):.0f})');return st,rt
def cho(q):
    o=np.argsort(-T[q])[:20];return {nm.index(k):m for k,p,_,m in choose([(nm[i],T[q,i]) for i in o],{nm[i]:X[q,i] for i in o if X[q,i]>0})}
def eq(k):return lambda q:{i:1000/k for i in np.argsort(-T[q])[:k]}
a=ev_('現行ルール(1500円基準)',cho);c=ev_('均等5点(基準なし)',eq(5));ev_('均等4点',eq(4))
def th(t,g=0):
    def f(q):
        return {i:100 for i in np.where(T[q]>=t)[0]}
    return f
ev_('確率≧8% 各100円',th(.08));ev_('確率≧10% 各100円',th(.1))
d=[];
for _ in range(1000):
    i=rng.integers(0,len(rs),len(rs));d.append(100*a[1][i].sum()/a[0][i].sum()-100*c[1][i].sum()/c[0][i].sum())
print('差(現行-均等5) %.1f'%np.mean(d),np.percentile(d,[2.5,97.5]))
