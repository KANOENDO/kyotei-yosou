# 単勝の締切時オッズ帯ごとの回収率(4,000R) と、自分の購入による払戻の下がり方
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/venue.py').read().split("def show(")[0];exec(src)
I=[];O1=[];PL=[]
for i,k in enumerate(keys):
    p='/tmp/claude-0/s/269124381309/scratchpad/exp/oddstf/%s_%s_%02d.json'%k
    if os.path.exists(p):
        o=json.load(open(p));I.append(i);O1.append([z or 0 for z in o['win']]);PL.append([(z or [0])[0] for z in o['plc']])
I=np.array(I);O1=np.array(O1);PL=np.array(PL);W1=pw[I];Pp=pp[I];print('R',len(I))
def line(n,m,pay):
    x=(m*pay).sum(1);y=m.sum(1).astype(float);b=rng.integers(0,len(I),(2000,len(I)));z=x[b].sum(1)/np.maximum(1,y[b].sum(1));v=np.sort(pay[m&(pay>0)])[::-1]
    print(n,'| 点',int(y.sum()),'| 的中',len(v),'| 回収 %.1f(%.0f-%.0f)'%(x.sum()/max(1,y.sum()),*np.percentile(z,(2.5,97.5))),'| 最高3本を除く %.1f'%((x.sum()-v[:3].sum())/max(1,y.sum())))
for a,b in((1,1.3),(1.3,1.6),(1.6,2),(2,3),(3,5),(5,10),(10,20),(20,40),(40,76.5),(76.5,1e9),(100,1e9)):line(f'単勝 {a}-{b}倍',(O1>=a)&(O1<b),W1)
line('単勝 オッズ0(票なし)',O1==0,W1)
for a,b in((1,1.1),(1.1,1.3),(1.3,1.6),(1.6,2),(2,3),(3,5),(5,10),(10,1e9)):line(f'複勝下限 {a}-{b}倍',(PL>=a)&(PL<b),Pp)
