# 単勝・複勝オッズが締切前にどれだけ動くか。締切12/6/3/1分前と締切後に公式のoddstfを保存する(全場・再開可能)
import sys,os,json,time,re,datetime
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from concurrent.futures import ThreadPoolExecutor
from predict_v2 import get,parse_racelist
from fetch3 import tf
W='/tmp/claude-0/s/269124381309/scratchpad/exp/live/';J=datetime.timezone(datetime.timedelta(hours=9))
now=datetime.datetime.now(J);ymd=now.strftime('%Y%m%d');end=time.time()+6900
p=W+f'sched_{ymd}.json'
if not os.path.exists(p):
    with ThreadPoolExecutor(3) as e:D=dict(zip(['%02d'%v for v in range(1,25)],e.map(lambda v:parse_racelist(get('racelist',1,'%02d'%v,ymd))[0],range(1,25))))
    json.dump(D,open(p,'w'))
D=json.load(open(p));Q=[]
for v,dl in D.items():
    for r,t in enumerate(dl,1):
        d=datetime.datetime.strptime(ymd+t,'%Y%m%d%H:%M').replace(tzinfo=J).timestamp()
        Q+=[(d-60*m,m,v,r,d) for m in (12,6,3,1,-8)]
Q=sorted(q for q in Q if (q[1]<0 or q[0]>time.time()-20));print('予定',len(Q),{v:x[0]+'-'+x[-1] for v,x in D.items() if x},flush=True)
def f(q):
    at,m,v,r,d=q;o=W+f'{ymd}_{v}_{r:02d}_{m}.json'
    if os.path.exists(o) or (m<0 and not os.path.exists(W+f'{ymd}_{v}_{r:02d}_1.json')):return
    h=get('oddstf',r,v,ymd);x=tf(h);s=re.search(r'オッズ更新時間\s*(\d\d:\d\d)',re.sub('<[^>]+>',' ',h))
    if x and (m>0 or '締切時オッズ' in h):json.dump({**x,'分前':m,'締切':d,'取得':time.time(),'更新':s and s.group(1)},open(o,'w'))
with ThreadPoolExecutor(3) as e:
    for q in Q:
        if q[0]>end:print('時間切れ');break
        time.sleep(max(0,q[0]-time.time()));e.submit(f,q)
print('保存',len(os.listdir(W))-1)
