# 締切時の単勝・複勝オッズ。2026年の全レースから無作為に4,000件(結果・確率では選ばない)。再開可能
import sys,os,json,pickle,random,time,glob,re
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from concurrent.futures import ThreadPoolExecutor
from predict_v2 import get
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';L=W+'list3.json'
if not os.path.exists(L):
    K=[k for f in sorted(glob.glob(W+'wf_2026*.pkl')) for k in pickle.load(open(f,'rb'))[0]]+[k for f in sorted(glob.glob(W+'new_*.pkl')) for k in pickle.load(open(f,'rb'))[0] if k[0]>='20261118']
    random.Random(3).shuffle(K);json.dump(K[:4000],open(L,'w'))
K=[tuple(k) for k in json.load(open(L))][:int(sys.argv[1]) if len(sys.argv)>1 else None];end=time.time()+6900;bad=[0]
def tf(h):
    v=re.findall(r'class="oddsPoint[^"]*">([^<]*)<',h)
    if len(v)!=12:return None
    def n(s):
        try:return [float(x) for x in s.split('-')]
        except ValueError:return None
    return {'win':[(n(s) or [None])[0] for s in v[:6]],'plc':[n(s) for s in v[6:]]}
def f(k):
    p=W+'oddstf/%s_%s_%02d.json'%k
    if os.path.exists(p):return 1
    if time.time()>end or bad[0]>=40:return 0
    h=get('oddstf',k[2],k[1],k[0]);o=tf(h);time.sleep(.5)
    if o and '締切時オッズ' in h:json.dump(o,open(p+'.t','w'));os.replace(p+'.t',p);bad[0]=0;return 1
    bad[0]+=1;return 0
if __name__=='__main__':
    with ThreadPoolExecutor(4) as e:r=list(e.map(f,K))
    print('取得',sum(r),'/',len(K),'連続失敗',bad[0])
