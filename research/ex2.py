# fetch5.py 冒頭に固定した方法の判定
import re
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/venue.py').read().split("def show(")[0];exec(src)
D='/tmp/claude-0/s/269124381309/scratchpad/exp/';nm=['-'.join(str(a+1) for a in t) for t in P6];ix={k:i for i,k in enumerate(keys)}
EX=[(a,b) for a in range(6) for b in range(6) if a!=b];QN=[(a,b) for a in range(6) for b in range(a+1,6)]
# ページの並び: 2連単は行ごとに1着1〜6号艇の列 / 2連複は行ごとに左の艇1〜の三角形
oe=[(c,[x for x in range(6) if x!=c][r]) for r in range(5) for c in range(6)];oq=[(c,r+1) for r in range(5) for c in range(r+1)]
fl=lambda z:float(z) if re.fullmatch(r'[\d.]+',z) else 0.

R1=[];bad=0
for f in sorted(os.listdir(D+'odds2')):
    k=f[:-5].split('_');k=(k[0],k[1],int(k[2]))
    if k not in ix:continue
    o=[fl(z) for z in json.load(open(D+'odds2/'+f))];d=json.load(open(D+'odds/'+f));x=np.array([d.get(n,0) or 0 for n in nm],float)
    if not (x>0).all():continue
    m=1/x;m/=m.sum();i=ix[k];R1.append((i,m,dict(zip(oe,o[:30])),dict(zip(oq,o[30:]))))
print('レース',len(R1));
T=np.array([t[1] for t in R1]);cur=M['cur'][[t[0] for t in R1]];nn=M['nn'][[t[0] for t in R1]]
def agg(P,c,s):return np.array([sum(P[:,j] for j,t in enumerate(P6) if (t[:2]==c or (s and t[:2]==c[::-1]))) for c in (QN if s else EX)]).T
import pickle
Q={q[0]:q for q in pickle.load(open(D+'ys2.pkl','rb'))};ok=[0,0,0,0]
for i,m,e,q in R1:
    z=Q[keys[i]]
    for j,(kk,dd) in enumerate((('ex',e),('qn',q))):
        for c,p,_ in z[5].get(kk,[])[:1]:
            t=tuple(int(a)-1 for a in c.split('-'));t=t if kk=='ex' else tuple(sorted(t));ok[2*j]+=abs(dd[t]*100-p)<=10;ok[2*j+1]+=1
print('払戻とオッズの一致 2連単 %d/%d 2連複 %d/%d'%tuple(ok))
for lab,s,g in(('2連単',0,.05),('2連複',1,.10)):
    C=QN if s else EX;od=np.array([[t[3 if s else 2][c] for c in C] for t in R1]);win=np.array([[ (tuple(sorted(O[t[0]][:2])) if s else tuple(O[t[0]][:2]))==c for c in C] for t in R1])
    print(lab,'オッズ未取得の割合 %.3f'%(od==0).mean(),'逆数合計の中央 %.3f'%np.median((1/np.where(od>0,od,1e9)).sum(1)),'1番人気的中 %.1f%%'%(100*win[np.arange(len(R1)),np.where(od>0,od,1e9).argmin(1)].mean()))
    for n,P in(('3連単オッズ',T),('現行モデル',cur),('ニューラルネット',nn)):
        p=agg(P,None,0) if 0 else agg(P,0,s) if 0 else np.array([P[:,[j for j,t in enumerate(P6) if t[:2]==c or (s and t[:2]==c[::-1])]].sum(1) for c in C]).T
        for th in(1,1.1,1.2):
            G=(p>=g)&(p*od>=th);x=(G*win*od*100).sum(1);y=G.sum(1).astype(float)
            if y.sum()<10:print(lab,n,th,int(y.sum()),'点');continue
            b=rng.integers(0,len(R1),(2000,len(R1)));z=x[b].sum(1)/np.maximum(1,y[b].sum(1))
            print(f"{lab} | {n} | 割安度>={th} | {int(y.sum())}点 | 平均確率{100*p[G].mean():.1f}→的中{100*win[G].mean():.1f}% | 回収 {x.sum()/y.sum():.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f})")
