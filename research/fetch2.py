import sys,os,json,pickle,random,time,glob
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from concurrent.futures import ThreadPoolExecutor
from predict_v2 import get,parse_odds
W='/tmp/kyotei_research/'
L=W+'list2.json'
if not os.path.exists(L):
    K=[]
    for f in sorted(glob.glob(W+'wf_*.pkl')):
        k,o=pickle.load(open(f,'rb'));m=(o['cur'].max(1)>=.1)|(o['add'].max(1)>=.1);K+=[x for x,q in zip(k,m) if q]
    K=[k for k in K if not os.path.exists(W+'odds/%s_%s_%02d.json'%k)]
    print('対象候補',len(K));random.Random(1).shuffle(K);json.dump(K[:5000],open(L,'w'))
K=[tuple(k) for k in json.load(open(L))];end=time.time()+6900;bad=[0]
def f(k):
    p=W+'odds/%s_%s_%02d.json'%k
    if os.path.exists(p):return 1
    if time.time()>end or bad[0]>=40:return 0
    o,u=parse_odds(get('odds3t',k[2],k[1],k[0]));time.sleep(.5)
    if o and u=='締切時オッズ':json.dump(o,open(p+'.t','w'));os.replace(p+'.t',p);bad[0]=0;return 1
    bad[0]+=1;return 0
with ThreadPoolExecutor(4) as e:r=list(e.map(f,K))
print('取得',sum(r),'/',len(K),'連続失敗',bad[0])
