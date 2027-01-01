import sys,os,json,pickle,random,time
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from concurrent.futures import ThreadPoolExecutor
from predict_v2 import get,parse_odds
W='/tmp/kyotei_research/';os.makedirs(W+'odds',exist_ok=True)
S=pickle.load(open(W+'s.pkl','rb'))
K=[s[0] for s in S if s[0][0]>='20261001' and s[0][1] in('24','18','19')];random.Random(0).shuffle(K)
def f(k):
    p=W+'odds/%s_%s_%02d.json'%k
    if os.path.exists(p):return 1
    o,u=parse_odds(get('odds3t',k[2],k[1],k[0]));time.sleep(.5)
    if o and u=='締切時オッズ':json.dump(o,open(p,'w'));return 1
    return 0
t=time.time()
with ThreadPoolExecutor(4) as e:r=list(e.map(f,K))
print(len(K),sum(r),time.time()-t)
