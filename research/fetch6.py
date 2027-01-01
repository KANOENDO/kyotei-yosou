# 直前情報(体重・調整重量・チルト・プロペラ・部品交換・気温・水温・天候)の取得。fetch4.py と同じ5,000レース。再開可能
# 同時2本・合計で2秒に1件以下。保存するのは数値だけで、選手名は保存しない。python3 fetch6.py 終了時刻(epoch秒)
# 判定方法(取得前に固定 2027-01-02):
#  土台 = 一周タイム等を加えた更新後のモデル。そこに各項目を1組ずつ足し、期間で4組に分けた交差検証で重みを学習
#  直前情報: ①部品交換(交換の有無・点数) ②チルト ③体重(＋調整重量)  番組表: ④当地勝率 ⑤ボート2連率 ⑥同じ日の2走目
#  過去結果: ⑦今期のフライング  レース条件(1コースだけに効かせる): ⑧気温・水温 ⑨時間帯  すべて: ⑩①〜⑨全部
#  艇ごとの項目は6艇内の平均との差。主指標 = 3連単logloss の改善。10組を試すため、99.5%幅が0をまたがないものだけを「効果あり」とする
#  副指標 = 5点買い・確率10%以上・単勝・複勝の回収率の差(95%幅)。主指標で効果が無い項目は、回収率が良くても採用しない
import json,os,re,sys,time,subprocess,threading
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';O=W+'bi.jsonl';K=[tuple(k) for k in json.load(open(W+'list4.json'))]
done=set()
if os.path.exists(O):
    for l in open(O):d=json.loads(l);done.add(tuple(d['k']))
T=[k for k in K if k not in done];END=float(sys.argv[1]);lk=threading.Lock();S=dict(n=0,bad=0,last=0);it=iter(T)
tx=lambda s:re.sub(r'\s+','',re.sub('<[^>]+>','',s).replace('&nbsp;',''))
def parse(h):
    b={}
    for p in h.split('<tbody class="is-fs12')[1:7]:
        rs=[re.findall(r'<td[^>]*>(.*?)</td>',r,re.S) for r in p.split('</tbody>')[0].split('<tr>')[1:]]
        if len(rs)<3 or len(rs[0])<8:continue
        c=rs[0];b[tx(c[0])]=dict(体重=tx(c[3]),展示=tx(c[4]),チルト=tx(c[5]),プロペラ=tx(c[6]),部品=[tx(x) for x in re.findall(r'<li[^>]*>(.*?)</li>',c[7],re.S)],調整=tx(rs[2][0]))
    v=re.findall(r'weather1_bodyUnitLabelData">([^<]*)<',h);w=re.search(r'is-weather(\d+)',h);d=re.search(r'is-wind(\d+)"',h)
    return b,dict(値=v,天候=w and w[1],風向=d and d[1])
def work():
    while 1:
        with lk:
            if time.time()>END or S['bad']>=15:return
            k=next(it,None)
            if k is None:return
            g=S['last']+2-time.time();S['last']=max(time.time(),S['last']+2)
        if g>0:time.sleep(g)
        r=subprocess.run(['curl','-sS','-m','40','-A','Mozilla/5.0',f'https://www.boatrace.jp/owpc/pc/race/beforeinfo?rno={k[2]}&jcd={k[1]}&hd={k[0]}'],capture_output=True)
        b,w=parse(r.stdout.decode('utf-8','replace'))
        with lk:
            if b:open(O,'a').write(json.dumps(dict(k=k,b=b,w=w),ensure_ascii=False)+'\n');S['n']+=1;S['bad']=0
            else:S['bad']+=1
        if not b:time.sleep(20)
t=[threading.Thread(target=work) for _ in range(2)];[x.start() for x in t];[x.join() for x in t]
print('今回',S['n'],'合計',sum(1 for _ in open(O)),'/',len(K),'連続失敗',S['bad'])
