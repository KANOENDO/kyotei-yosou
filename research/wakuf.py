# 同じ枠(同じコース)での直近10走の特徴量。当日より前のレースだけで計算 → レースキー→(6,k)
import os,sys,csv,pickle,bisect,collections,numpy as np
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';sys.path.insert(0,'/home/user/kyotei-yosou/tools')
import kfiles
rows=[]
for fn in sorted(os.listdir(W+'K25')):
    if fn.endswith('.TXT'):rows+=kfiles.parse(W+'K25/'+fn)
rows+=list(csv.DictReader(open(W+'Y/race_history.csv',encoding='utf-8-sig')))
H={'w':collections.defaultdict(list),'c':collections.defaultdict(list)};R=collections.defaultdict(list);A=collections.defaultdict(list)
for x in sorted(rows,key=lambda x:(x['日付'],int(x['R']))):
    f=int(x['着']) if x['着'].isdigit() else 6.5;k=(x['日付'],x['場'],int(x['R']));R[k].append(x)
    H['w'][(x['登番'],x['枠'])].append((x['日付'],f));A[x['枠']].append(f)
    if x['進入'].isdigit():H['c'][(x['登番'],x['進入'])].append((x['日付'],f))
# 枠ごとの平均(2025/5〜10だけで決めるので検証期間の情報は入らない)
B={};
for w in '123456':
    v=np.array([int(x['着']) if x['着'].isdigit() else 6.5 for x in rows if x['枠']==w and x['日付']<'20251101']);B[w]=(v.mean(),(v==1).mean(),(v<=2).mean(),(v<=3).mean())
print('枠ごとの平均着順・1着・2連・3連',{k:tuple(round(float(z),3) for z in v) for k,v in B.items()})
lg=lambda p:np.log(p/(1-p));K=3;out={};cnt=[]
def g(t,key,w,d):
    L=H[t].get(key,[]);i=bisect.bisect_left(L,(d,0));v=np.array([f for _,f in L[max(0,i-10):i]]);n=len(v);b=B[w]
    return [(b[0]-v).sum()/(n+K) if n else 0.]+[lg((((v<=q).sum() if n else 0)+K*b[q])/(n+K))-lg(b[q]) for q in(1,2,3)],n
for k,xs in R.items():
    if k[0]<'20251115' or len(xs)!=6:continue
    o=[]
    for x in sorted(xs,key=lambda x:int(x['枠'])):
        a,n=g('w',(x['登番'],x['枠']),x['枠'],k[0]);c=x['進入'] if x['進入'].isdigit() else x['枠'];b,_=g('c',(x['登番'],c),c,k[0]);o.append(a+b);cnt.append(n)
    out[k]=o
c=np.array(cnt);print('同枠の走数: 10走そろう割合 %.1f%% 平均%.1f 0走%.1f%%'%(100*(c==10).mean(),c.mean(),100*(c==0).mean()));pickle.dump(out,open(W+'wakuf.pkl','wb'));print(len(out))
