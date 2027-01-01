# 単勝・複勝の判定(基準は取得前に固定)。締切時オッズ。cur=主、add=次。4,000R未満では結果を出さず、件数と払戻の一致だけを出す
# WINEV: 1着確率が最大の1艇、確率≧50%かつ確率×オッズ≧1 / PLCEV: 2着内確率が最大の1艇、確率≧70%かつ確率×オッズ下限≧1
import json,glob,os,pickle,itertools,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/'
L={tuple(k) for k in json.load(open(W+'list3.json'))};Q={s[0]:s for s in pickle.load(open(W+'ys2.pkl','rb'))}
P6=list(itertools.permutations(range(6),3));F=np.array([[t[0]==c for c in range(6)] for t in P6],float);S=np.array([[c in t[:2] for c in range(6)] for t in P6],float)
rows={};seen=set();ok={'win':[0,0],'plc':[0,0]};rng=np.random.default_rng(0)
for f in sorted(glob.glob(W+'wf_2026*.pkl'))+sorted(glob.glob(W+'new_*.pkl')):
    ks,o=pickle.load(open(f,'rb'))
    for i,k in enumerate(ks):
        p=W+'oddstf/%s_%s_%02d.json'%k
        if k not in L or k in seen or ('new_' in f and k[0]<'20261118') or not os.path.exists(p):continue
        seen.add(k);od=json.load(open(p));s=Q[k];pay={}
        odds={'win':[x or 0 for x in od['win']],'plc':[(x or [0])[0] for x in od['plc']]}
        for t in('win','plc'):
            w=np.zeros(6)
            for c,y,_ in s[5].get(t,[]):
                j=int(c)-1;w[j]=y;ok[t][1]+=1;q=od[t][j]
                ok[t][0]+=bool(q) and (abs(q*100-y)<=1 if t=='win' else q[0]*100-1<=y<=q[1]*100+1)
            for b in s[6]:w[b-1]=100
            pay[t]=w
        for m in('cur','add'):
            for t,M in(('win',F),('plc',S)):
                pr=np.asarray(o[m][i],float)@M;j=int(pr.argmax())
                if odds[t][j]:rows.setdefault((m,t),[]).append((pr[j],odds[t][j],pay[t][j],int(k[0])))
print('レース',len(seen),'払戻一致',{t:'%.3f'%(a/max(1,b)) for t,(a,b) in ok.items()},{k:len(v) for k,v in rows.items()})
if len(seen)<4000:raise SystemExit('未完了のため結果は出しません')
for (m,t),v in rows.items():
    a=np.array(v,float);ev=a[:,0]*a[:,1];g=.5 if t=='win' else .7;print('##',m,{'win':'単勝','plc':'複勝'}[t],'| 点 | 的中% | 平均確率% | 平均オッズ | 回収% | 95%幅')
    def c(n,s):
        b=a[s]
        if len(b)<20:print(n,'|',len(b));return
        z=b[rng.integers(0,len(b),(2000,len(b))),2].mean(1)
        print(f'{n} | {len(b)} | {100*(b[:,2]>0).mean():.1f} | {100*b[:,0].mean():.1f} | {b[:,1].mean():.2f} | {b[:,2].mean():.1f} | {np.percentile(z,2.5):.0f}-{np.percentile(z,97.5):.0f}')
    c('毎レース1点',ev>-1);c(f'確率≧{g:.0%}',a[:,0]>=g);B=(a[:,0]>=g)&(ev>=1);c('★固定基準',B)
    for lo,hi in((0,.8),(.8,.9),(.9,1),(1,1.1),(1.1,1.3),(1.3,9)):c(f'  確率≧{g:.0%} 期待値{lo}-{hi}',(a[:,0]>=g)&(ev>=lo)&(ev<hi))
    c('  ★ 1-6月',B&(a[:,3]<20260701));c('  ★ 7-12月',B&(a[:,3]>=20260701))
