import sys,os,re,pickle,time
R='/home/user/kyotei-yosou';sys.path.insert(0,R+'/tools')
from model_v2 import *
W='/tmp/kyotei_research/'
# 払戻
PAY={};INFO={};FL={}
KD=R+'/data/K/'
T={'単勝':'win','複勝':'plc','２連単':'ex','２連複':'qn','拡連複':'wd','３連単':'tri','３連複':'trio'}
for fn in sorted(os.listdir(KD)):
    if not fn.endswith('.TXT'):continue
    d='20'+fn[1:7];j=r=None;cur=None
    for l in open(KD+fn,'rb').read().decode('cp932','replace').splitlines():
        m=re.match(r'^(\d\d)KBGN',l)
        if m:j=m[1];r=None;continue
        m=re.match(r'^\s{2,4}(\d{1,2})R\s{3,}\S',l)
        if m and 'H' in l:
            r=int(m[1]);k=(d,j,r);PAY[k]={};a=re.search(r'風\s*(\S*)\s*(\d+)m\s*波\s*(\d+)cm',l)
            INFO[k]=(int(a[2]),int(a[3])) if a else (0,0);cur=None;continue
        if not(j and r):continue
        m=re.match(r'^\s\s(\S\S)\s\s(\d)\s\d{4}\s',l)
        if m and m[1][0] in 'FLK': FL.setdefault(k,set()).add(int(m[2]))
        s=l.strip();m=re.match(r'^(単勝|複勝|２連単|２連複|拡連複|３連単|３連複)\s+(.*)',s)
        if m:cur=T[m[1]];s=m[2]
        elif not re.match(r'^\d(-\d)*\s+\d',s):continue
        if cur is None:continue
        if cur in('win','plc'):
            for c,p in re.findall(r'(\d)\s+(\d+)',s):PAY[k].setdefault(cur,[]).append((c,int(p),0))
        else:
            m=re.match(r'(\d(?:-\d)+)\s+(\d+)(?:\s+人気\s*(\d+))?',s)
            if m:PAY[k].setdefault(cur,[]).append((m[1],int(m[2]),int(m[3] or 0)))
D=Data(train_end='20260930')
cl={'A1':3,'A2':2,'B1':1,'B2':0}
S=[]
for k in sorted(D.races):
    if k[0]<'20260815':continue
    xs=D.races[k]
    if len(xs)!=6 or 'tri' not in PAY.get(k,{}) :continue
    if len(PAY[k]['tri'])!=1:continue
    if any(not x['進入'].isdigit() for x in xs):continue
    xs=sorted(xs,key=lambda x:int(x['枠']))
    o={int(x['着']):i for i,x in enumerate(xs) if x['着'] in('01','02','03')}
    if len(o)<3:continue
    def ff(v):
        try:return float(v)
        except:return None
    def B(m):return [{'登番':x['登番'],'コース':int(x['進入']) if m else int(x['枠']),'モーター':x['モーター'],'展示':ff(x['展示']) if m else None} for x in xs]
    w,v=INFO[k]
    Xm=D.features(k[0],k[1],B(0));Xf=D.features(k[0],k[1],B(1),w,v)
    # 追加特徴: 級別,1枠=イン戦の相手関係用生値,節内成績(直近6日の平均着),枠,
    ex=[]
    for i,x in enumerate(xs):
        f=D.fan.get(x['登番']);rc=D.by_racer.get(x['登番'],[]);
        rr=[q[2] for q in rc if q[0]<k[0] and int(q[0])>=int(k[0])-6] if k[0][6:]>'06' else [q[2] for q in D.recent(x['登番'],k[0],8)]
        r30=[q[2] for q in D.recent(x['登番'],k[0],30)]
        ex.append([cl.get(f['級'],1) if f else 0, 3.5-(sum(rr)+3.5*3)/(len(rr)+3), 3.5-(sum(r30)+3.5*5)/(len(r30)+5), float(f['全体平均ST'] or .18) if f else .18, ff(x['展示']) or 0])
    S.append((k,Xm,Xf,np.array(ex),[o[1],o[2],o[3]],PAY[k],FL.get(k,set()),INFO[k]))
pickle.dump(S,open(W+'s.pkl','wb'));print(len(S),"")
