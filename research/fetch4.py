# 過去のスタート展示(stt)と一周タイム等(oriten)。無作為5,000レース、同時1本・2秒に1件。再開可能
# 判定方法(取得前に固定): 2026年の各月より前だけで学習した現行モデルの確率に、①展示ST・②一周/まわり足/直線(いずれも6艇内の差)を足す補正を、
#  期間で分けた交差検証で学習。主指標=3連単loglossの改善(95%幅が0を超えるか)、副指標=確率10%以上の3連単と単勝・複勝1点の回収率の差
import json,os,pickle,glob,random,subprocess,time
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';L=W+'list4.json'
if not os.path.exists(L):
    K=[tuple(k) for k in json.load(open(W+'list3.json'))];s=set(K)
    X=[tuple(k) for k in json.load(open(W+'list2.json')) if tuple(k) not in s];random.Random(4).shuffle(X);K+=X[:1000];random.Random(5).shuffle(K);json.dump(K,open(L,'w'))
K=[tuple(k) for k in json.load(open(L))];end=time.time()+7000;bad=0;n=0
for d,j,r in K:
    for t,u in(('stt',f'hp_txt/{j}/bc_j_stt_{d}_{j}_{r:02d}.txt'),('oriten',f'txt/{j}/bc_oriten_{d}_{j}_{r:02d}.txt')):
        p=W+f'bc/{d}_{j}_{r:02d}_{t}.txt'
        if os.path.exists(p) or (t=='oriten' and j=='03'):continue   # 江戸川は計測なし
        if time.time()>end or bad>=15:break
        a=time.time();x=subprocess.run(['curl','-sS','-m','20','-w','\n%{http_code}','https://race.boatcast.jp/'+u],capture_output=True).stdout.decode('utf-8','replace');b,_,c=x.rpartition('\n')
        if c=='200' and b.startswith('data='):open(p,'w').write(b);bad=0;n+=1
        elif c in('403','404') and t=='oriten':open(p,'w').write('なし');bad+=1
        else:bad+=1
        time.sleep(max(0,2-(time.time()-a)))
F=os.listdir(W+'bc');print('今回',n,'合計 stt',sum('stt' in f for f in F),'oriten',sum('oriten' in f for f in F),'/',len(K),'連続失敗',bad)
