# 風向・決まり手の特徴量: レースキー→(6,k)。すべて当日より前のデータだけで計算
import os,re,pickle,collections,math
W='/tmp/kyotei_research/'
R={};
for fn in sorted(os.listdir(W+'Y/K')):
    d='20'+fn[1:7];j=r=None
    for l in open(W+'Y/K/'+fn,'rb').read().decode('cp932','replace').splitlines():
        m=re.match(r'^(\d\d)KBGN',l)
        if m:j=m[1];r=None;continue
        m=re.match(r'^\s{2,4}(\d{1,2})R\s{3,}\S',l)
        if m and 'H' in l:
            r=int(m[1]);a=re.search(r'風\s+(\S+?)\s+(\d+)m',l);R[(d,j,r)]=dict(dir=a[1] if a else '',spd=int(a[2]) if a else 0,km='',b=[]);continue
        if j and r and (d,j,r) in R:
            q=R[(d,j,r)]
            m=re.search(r'ﾚｰｽﾀｲﾑ\s*(\S+)',l)
            if m:q['km']=m[1].strip('　 ');continue
            m=re.match(r'^\s\s(\S\S)\s\s(\d)\s(\d{4})\s',l)
            if m:
                z=l[21:].split();c=z[3] if len(z)>3 and z[3].isdigit() else ''
                q['b'].append((int(m[2]),m[3],m[1],c))
print(collections.Counter(q['km'] for q in R.values()).most_common(9));print(collections.Counter(q['dir'] for q in R.values()).most_common(12))
wv=collections.defaultdict(lambda:[0,0]);vv=collections.defaultdict(lambda:[0,0])
at=collections.defaultdict(lambda:[0,0,0]) # 選手: 非1C出走,まくり系勝,差し勝
nk=collections.defaultdict(lambda:[0,0]) # 1C出走, 逃げ
out={};day=None;buf=[]
def flush():
    for k,q in buf:
        w=[c for _,_,f,c in q['b'] if f=='01']
        if not w:continue
        one=w[0]=='1';v=vv[k[1]];v[0]+=1;v[1]+=one
        if q['spd']>=2:v=wv[(k[1],q['dir'],q['spd']>=5)];v[0]+=1;v[1]+=one
        for _,t,f,c in q['b']:
            if c=='1':nk[t][0]+=1;nk[t][1]+=f=='01'
            elif c:
                a=at[t];a[0]+=1
                if f=='01':a[1]+=q['km'].startswith('まくり');a[2]+=q['km'] in('差し','抜き')
lg=lambda p:math.log(p/(1-p))
for k in sorted(R):
    if k[0]!=day:flush();buf=[];day=k[0]
    q=R[k];v=vv[k[1]];base=(v[1]+55)/(v[0]+100);eff=0
    if q['spd']>=2:
        x=wv[(k[1],q['dir'],q['spd']>=5)];eff=lg((x[1]+40*base)/(x[0]+40))-lg(base)
    bs=sorted(q['b'])
    if len(bs)==6:
        M=[(at[t][1]+.06*25)/(at[t][0]+25) for _,t,_,_ in bs];D=[(at[t][2]+.05*25)/(at[t][0]+25) for _,t,_,_ in bs]
        out[k]=[[(i==0)*eff, 0 if i==0 else lg(M[i]), 0 if i==0 else lg(D[i]), lg(max(M[1:4])) if i==0 else 0, lg(M[i-1]) if i>=2 else 0] for i in range(6)]
    buf.append((k,q))
pickle.dump(out,open(W+'newf.pkl','wb'));print(len(out))
