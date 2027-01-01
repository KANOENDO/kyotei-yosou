# 仮説「1号艇が弱い(荒れる)場のほうが回収率が高い」の検証。分け方は事前に固定:
#  A) 場を1号艇1着率で8場ずつ3組に分ける。率は2026年1〜6月で計算し、回収率は7〜12月で見る(逆も行い合算=分け方と評価に同じレースを使わない)
#  B) 場ごとの回収率が前半と後半で続くか(順位相関)   C) レース単位: モデルの1号艇1着確率で分ける
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ml_rep.py').read().split("L={n:-np.log")[0];import sys;sys.argv=['x']
src=src.replace("for k in('gb3','rf3','nn')","for k in('nn',)");exec(src)
NV=dict(zip(['%02d'%i for i in range(1,25)],'桐生 戸田 江戸川 平和島 多摩川 浜名湖 蒲郡 常滑 津 三国 びわこ 住之江 尼崎 鳴門 丸亀 児島 宮島 徳山 下関 若松 芦屋 福岡 唐津 大村'.split()))
F=np.array([[t[0]==c for c in range(6)] for t in P6],float);F2=np.array([[c in t[:2] for c in range(6)] for t in P6],float)
v=np.array([k[1] for k in keys]);h=np.array([k[0]>='20260701' for k in keys]);one=(O[:,0]==0);r=np.arange(N);rng=np.random.default_rng(0);BT=rng.integers(0,nd,(2000,nd))
T=M['cur'];TN=M['nn'];w=T@F;p2=T@F2;top=np.zeros((N,120));np.put_along_axis(top,np.argsort(-T,1)[:,:5],1,1);g=T>=.1
# (払戻, 点数)
R={'5点':((top*pt).sum(1),np.full(N,5.)),'確率10%以上':((g*pt).sum(1),g.sum(1)*1.),'NN確率10%以上':(((TN>=.1)*pt).sum(1),(TN>=.1).sum(1)*1.),'単勝本命':(pw[r,w.argmax(1)],np.ones(N)),'複勝本命':(pp[r,p2.argmax(1)],np.ones(N)),'全120通り均等':(pt.sum(1),np.full(N,120.)),'1号艇単勝':(pw[:,0],np.ones(N)),'1号艇以外の本命だけ単勝':(pw[r,w.argmax(1)]*(w.argmax(1)>0),(w.argmax(1)>0)*1.)}
def rec(n,s):
    a,b=R[n];x=np.bincount(day[s],a[s],nd);y=np.bincount(day[s],b[s],nd);z=x[BT].sum(1)/np.maximum(1,y[BT].sum(1));return x.sum()/max(1,y.sum()),z,int(y.sum())
def show(lab,G):
    print(f'\n## {lab}\n組 | R | 1号艇1着% | 本命1着% | 3連単の平均配当(中央) | '+' | '.join(R));Z={}
    for n,s in G:
        o=[]
        for m in R:
            x,z,c=rec(m,s);Z[n,m]=(x,z);o.append(f'{x:.1f}({np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f})')
        q=pt[s].max(1);print(f'{n} | {s.sum()} | {100*one[s].mean():.1f} | {100*(w.argmax(1)==O[:,0])[s].mean():.1f} | {q.mean():.0f}({np.median(q):.0f}) | '+' | '.join(o))
    a,b=G[0][0],G[-1][0];print(f'差 {b}−{a} | | | | | '+' | '.join('%+.1f(%+.1f〜%+.1f)'%(Z[b,m][0]-Z[a,m][0],*np.percentile(Z[b,m][1]-Z[a,m][1],(2.5,97.5))) for m in R))
V=sorted(set(v));grp=np.zeros(N,int)
for hh in(False,True):
    rt={x:one[(v==x)&(h!=hh)].mean() for x in V};od=sorted(V,key=lambda x:-rt[x])
    print('後半' if hh else '前半','の評価に使う組:',[' '.join(NV[x] for x in od[i:i+8]) for i in(0,8,16)])
    for i,x in enumerate(od):grp[(v==x)&(h==hh)]=i//8
show('A 場を1号艇1着率で3組',[('堅い8場',grp==0),('中間8場',grp==1),('荒れる8場',grp==2)])
mine=np.isin(v,['24','18','19']);show('今の対象3場とそれ以外',[('大村・徳山・下関',mine),('ほか21場',~mine)])
c1=w[:,0];show('C モデルの1号艇1着確率(レース単位)',[('65%以上',c1>=.65),('50-65%',(c1>=.5)&(c1<.65)),('35-50%',(c1>=.35)&(c1<.5)),('35%未満',c1<.35)])
from scipy.stats import spearmanr
print('\n## B 場ごと(1号艇1着率の高い順) 場 | R | 1号艇1着% | 5点 | 確率10%以上 | 単勝本命 | 複勝本命 | 中央配当')
for x in sorted(V,key=lambda x:-one[v==x].mean()):
    s=v==x;print(NV[x],'|',s.sum(),'|','%.1f'%(100*one[s].mean()),'|',' | '.join('%.1f(%.0f-%.0f)'%(rec(m,s)[0],*np.percentile(rec(m,s)[1],(2.5,97.5))) for m in('5点','確率10%以上','単勝本命','複勝本命')),'|','%.0f'%np.median(pt[s].max(1)))
for m in R:
    a=[rec(m,(v==x)&~h)[0] for x in V];b=[rec(m,(v==x)&h)[0] for x in V];l=[one[v==x].mean() for x in V];t=[rec(m,v==x)[0] for x in V]
    print(m,'前半と後半の順位相関 %.2f(p%.2f)'%spearmanr(a,b),'/ 1号艇1着率と回収率 %.2f(p%.2f)'%spearmanr(l,t))
