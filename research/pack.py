# 取得した元データを1ファイルずつにまとめる（選手名は検証に不要なので除く）
import glob,gzip,json,os,io
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';O='/home/user/kyotei-yosou/research/'
def put(p,L):
    with open(O+p,'wb') as f:
        with gzip.GzipFile(fileobj=f,mode='wb',mtime=0) as g:g.write(('\n'.join(json.dumps(x,ensure_ascii=False) for x in L)+'\n').encode())
    print(p,len(L),os.path.getsize(O+p))
D={}
for p in sorted(glob.glob(W+'bc/*.txt')):
    d,j,r,t=os.path.basename(p)[:-4].split('_');b=open(p).read();x=D.setdefault((d,j,r),{'race':f'{d}_{j}_{r}'})
    if b=='なし':x[t]=None;continue
    L=[l.split('\t') for l in b.rstrip('\n').split('\n')[1:]]
    if t=='stt':x[t]=[[c[0],c[1]]+c[3:] for c in L[1:] if len(c)>3]   # コース,艇番,平均ST,展示ST,F,残り
    else:x['items']=[c.replace('\u3000','') for c in L[1]];x[t]=[[c[0]]+c[2:] for c in L[2:] if len(c)>2]   # 艇番,各タイム
put('tenji_boatcast.jsonl.gz',list(D.values()))
V=[]
for p in sorted(glob.glob(W+'live/*_*_*_*.json')):
    V.append({'key':os.path.basename(p)[:-5],'odds':json.load(open(p))})
put('odds_live.jsonl.gz',V)
