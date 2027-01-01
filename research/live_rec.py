# 単勝・複勝オッズの締切直前の記録(2027-01-02〜15、1日3回)。1回につき無作為に最大24レース、締切3分前・1分前・締切後に公式oddstf・odds3t・odds2tfを1件ずつ取得
# 使い方: python3 research/live_rec.py [記録する秒数=6700]
# ── 判定方法(記録を始める前に固定。後から変えない) ──
#  確率: 本番モデル(data/model_v2_live.json)の展示込みの値。記録期間が終わってから計算し、重みは変えない
#  選び方: 単勝=1着確率が最大の1艇で、確率50%以上かつ 確率×オッズ>=1 / 複勝=2着内確率が最大の1艇で、70%以上かつ 確率×オッズ下限>=1
#  主な結果: 「1分前」のオッズで選び、公式払戻で計算した回収率と95%幅(日単位)。「3分前」と「締切時」で選んだ場合も並べる
#  見方: 95%幅の下限が100%を超えたら「見込みあり」。またぐなら「まだ分からない」。上限が100%未満なら「見込み薄」
# ── 追加の判定(2027-01-02 01:40、3連単オッズの記録を始める前に固定) ──
#  確率: 同じ時点の3連単120通りのオッズの逆数を合計1にそろえ、1着確率と2着内確率に足し上げる
#  選び方・見方は上と同じ(単勝50%以上・複勝70%以上、確率×オッズ>=1、主な結果は「1分前」)。本番モデルとの対数平均で選んだ場合は参考として並べる
#  参考として並べるもの(2027-01-02 02:00、記録を始める前に固定。主な結果は上のまま変えない):
#   余裕を上げた場合 = 確率×オッズ>=1.2 / 本命に限らず確率20%以上の全艇で 確率×オッズ>=1.2(単勝のみ) / 1点1,000円買って単勝の売上が3万円と仮定しオッズが下がった場合
#  記録: '3t' = 3連単オッズ120通り(1-2-3,1-2-4,…の辞書順)。欠場などで120通りそろわない時は null
# ── 追加の判定: 2連複(2027-01-02、2連複オッズの記録を始める前に固定) ──
#  確率: 同じ時点の3連単オッズから逆算した値。選び方: 確率10%以上かつ 確率×オッズ>=1 の組を全部100円。主な結果は「1分前」で選び公式払戻で計算した回収率。見方は上と同じ
#  参考: 確率×オッズ>=1.2 の場合 / 2連単(確率5%以上かつ 確率×オッズ>=1)
#  記録: '2f' = 2連複15通り(Q2の順)、'2t' = 2連単30通り(E2の順)。欠場などで数字でない組は null
import sys,os,re,json,time,random,datetime
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H+'/../tools')
from concurrent.futures import ThreadPoolExecutor
from threading import Lock
from predict_v2 import get,parse_racelist,parse_odds
from itertools import permutations
E2=[(c,[x for x in range(1,7) if x!=c][r]) for r in range(5) for c in range(1,7)];Q2=[(c,r+2) for r in range(5) for c in range(1,r+2)]
T3=['-'.join(t) for t in permutations('123456',3)]
J=datetime.timezone(datetime.timedelta(hours=9));now=datetime.datetime.now(J);ymd=now.strftime('%Y%m%d')
end=time.time()+(int(sys.argv[1]) if len(sys.argv)>1 else 6700);O=f'{H}/live/{now:%Y%m%d_%H%M}.jsonl';L=Lock()
def sched(v):
    try:return v,parse_racelist(get('racelist',1,v,ymd))[0]
    except Exception:return v,[]
with ThreadPoolExecutor(2) as e:D=dict(e.map(sched,['%02d'%v for v in range(1,25)]))
C=[]
for v,dl in D.items():
    for r,t in enumerate(dl,1):
        d=datetime.datetime.strptime(ymd+t,'%Y%m%d%H:%M').replace(tzinfo=J).timestamp()
        if d-180>time.time()+20 and d+480<end:C.append((d,v,r))
random.Random(f'{now:%Y%m%d%H}').shuffle(C);P=C[:24];print('対象',len(P),'/',len(C),flush=True)
Q=sorted((d-60*m,m,v,r,d) for d,v,r in P for m in(3,1,-8))
def f(q):
    _,m,v,r,d=q
    try:h=get('oddstf',r,v,ymd)
    except Exception as x:print('失敗',v,r,m,repr(x)[:80],flush=True);return
    o=[re.findall(r'[\d.]+',s) for s in re.findall(r'class="oddsPoint[^"]*">([^<]*)<',h)];s=re.search(r'オッズ更新時間\s*(\d\d:\d\d)',re.sub('<[^>]+>',' ',h))
    if len(o)!=12:print('オッズなし',v,r,m,flush=True);return
    x={'race':f'{ymd}_{v}_{r:02d}','分前':m,'締切':datetime.datetime.fromtimestamp(d,J).strftime('%H:%M'),'取得':datetime.datetime.now(J).strftime('%H:%M:%S'),'更新':s and s[1],'締切時':'締切時オッズ' in h,
       'win':[float(a[0]) if a else None for a in o[:6]],'plc':[[float(z) for z in a] if len(a)==2 else None for a in o[6:]]}
    try:
        t,u=parse_odds(get('odds3t',r,v,ymd));x['3t取得']=datetime.datetime.now(J).strftime('%H:%M:%S');x['3t更新']=u;x['3t']=[t[k] for k in T3] if t and all(t.get(k) for k in T3) else None
    except Exception as e3:print('3連単失敗',v,r,m,repr(e3)[:80],flush=True);x['3t']=None
    try:
        h=get('odds2tf',r,v,ymd);o=re.findall(r'class="oddsPoint[^"]*">([^<]*)<',h);o=[float(z) if re.fullmatch(r'\d+(\.\d+)?',z.strip()) else None for z in o]
        x['2取得']=datetime.datetime.now(J).strftime('%H:%M:%S');x['2t'],x['2f']=(o[:30],o[30:]) if len(o)==45 else (None,None)
    except Exception as e4:print('2連失敗',v,r,m,repr(e4)[:80],flush=True);x['2t']=x['2f']=None
    with L:open(O,'a').write(json.dumps(x,ensure_ascii=False)+'\n')
with ThreadPoolExecutor(3) as e:
    for q in Q:time.sleep(max(0,q[0]-time.time()));e.submit(f,q)
print('保存',O,sum(1 for _ in open(O)) if os.path.exists(O) else 0,'/',len(Q))
