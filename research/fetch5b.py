# 過去の2連単・2連複の締切時オッズ(公式odds2tf)を、3連単の締切時オッズがあるレースから無作為に300件、2秒に1件で取得
# ── 判定方法(取得前に固定) ── 3連単120通りのオッズの逆数を合計1にそろえ、各組の確率pに足し上げる
#  2連単: p>=5% かつ p×オッズ>=1 の組を全部100円 / 2連複: p>=10% かつ p×オッズ>=1。回収率と95%幅(レース単位)
import sys,os,json,random,time,re
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from predict_v2 import get
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';os.makedirs(W+'odds2',exist_ok=True)
K=sorted(x[:-5] for x in os.listdir(W+'odds') if x.endswith('.json'));random.Random(5).shuffle(K)
from concurrent.futures import ThreadPoolExecutor
def f(a):
    i,k=a;p=W+'odds2/'+k+'.json'
    if os.path.exists(p):return 0
    t=time.time();d,v,r=k.split('_');ok=0
    try:
        h=get('odds2tf',int(r),v,d);o=re.findall(r'class="oddsPoint[^"]*">([^<]*)<',h)
        if len(o)==45 and '締切時オッズ' in h:json.dump(o,open(p,'w'));ok=1
        else:print(k,len(o),flush=True)
    except Exception as e:print(k,repr(e)[:80],flush=True)
    time.sleep(max(0,6-(time.time()-t)));return ok
# 3並列で、1本あたり6秒に1件まで(全体で2秒に1件以下)
with ThreadPoolExecutor(3) as e:print('取得',sum(e.map(f,enumerate(K[:300]))))
