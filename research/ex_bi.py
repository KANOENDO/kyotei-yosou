# 直前情報・番組表など10組の特徴量の判定。判定方法は fetch6.py 冒頭に固定(取得前 2027-01-02)
# 比べる相手 = 一周・まわり足・直線を同じ交差検証で足したモデル(更新後モデルと同じ形)。python3 ex_bi.py [check] … check は結果を出さず入力だけを確認
import sys;CHECK=len(sys.argv)>1
src=open('/home/user/kyotei-yosou/research/ex_tenji2.py').read().split("for nm in('cur',):")[0];exec(src)
import glob,re,collections,unicodedata,lhafile
W_='/tmp/claude-0/s/269124381309/scratchpad/exp/'
num=lambda s:float(re.search(r'-?\d+\.?\d*',s)[0]) if re.search(r'\d',s or '') else np.nan
BI={'%s_%s_%02d'%tuple(d['k']):d for d in map(json.loads,open(W_+'bi.jsonl'))}
E1={}
for l in gzip.open('/home/user/kyotei-yosou/research/tenji_boatcast.jsonl.gz','rt'):
    x=json.loads(l)
    if x['stt']:E1[x['race']]=next((r[0]=='1' for r in x['stt'] if r[1]=='1'),False)
# 番組表: 登番, 当地勝率, ボート2連率, 早見, 締切予定(分)
PR={};RX=re.compile(r'^([1-6]) (\d{4}).*?([AB][12])\s*(\d+\.\d\d)\s*(\d+\.\d\d)\s*(\d+\.\d\d)\s*(\d+\.\d\d)\s*(\d+)\s+(\d+\.\d\d)\s*(\d+)\s+(\d+\.\d\d)(.*)$')
for g in sorted(glob.glob(W_+'B/b*.lzh')):
    f=lhafile.Lhafile(g);day_='20'+re.search(r'b(\d{6})',g)[1];v_=r_=None
    for L in f.read(f.infolist()[0].filename).decode('cp932','replace').splitlines():
        if re.match(r'^\d\dBBGN',L):v_=L[:2];continue
        z=unicodedata.normalize('NFKC',L);q=re.match(r'^\s*(\d+)R .*?(\d+):(\d\d)',z)
        if q:r_=int(q[1]);key='%s_%s_%02d'%(day_,v_,r_);PR[key]=dict(t=int(q[2])*60+int(q[3]),b={});continue
        q=RX.match(z)
        if q and r_:
            e=q[12].split();hy=int(e[-1]) if e and len(z)-len(z.rstrip())<4 and re.search(r'\s{1,}\d{1,2}$',z) and len(unicodedata.normalize('NFKC',L[-3:]).strip()) and len(L)>=71 else 0
            PR[key]['b'][int(q[1])-1]=(q[2],float(q[6]),float(q[11]),hy)
# 今期(5月・11月始まり)のフライング: その日より前の件数
FL=collections.defaultdict(list)
for g in glob.glob(W_+'K/*.TXT'):
    d_='20'+re.search(r'K(\d{6})',g)[1]
    for L in open(g,encoding='cp932',errors='replace'):
        q=re.match(r'^  F\s+[1-6] (\d{4}) ',L)
        if q:FL[q[1]].append(d_)
def season(d):y_,m_=int(d[:4]),int(d[4:6]);return f'{y_}0501' if 5<=m_<=10 else (f'{y_}1101' if m_>=11 else f'{y_-1}1101')
RN=[('%s_%s_%02d'%keys[i]) for i in I];ok=np.array([r in BI and r in PR and len(PR[r]['b'])==6 and len(BI[r]['b'])==6 for r in RN])
Z=np.full((n,6,16),np.nan)
for a_ in np.where(ok)[0]:
    r=RN[a_];d=BI[r];p=PR[r];w=[num(x) for x in d['w']['値']];one=E1.get(r,True)
    for c in range(6):
        b=d['b'][str(c+1)];t_,lo,bo,hy=p['b'][c];R_=int(r[-2:])
        Z[a_,c,:10]=[len(b['部品'])>0,len(b['部品']),num(b['チルト']),num(b['体重']),num(b['調整']),lo if lo>0 else np.nan,bo if bo>0 else np.nan,0<hy<R_,sum(season(r[:8])<=x<r[:8] for x in FL[t_]),0]
        Z[a_,c,10:14]=[w[0] if len(w)>3 else np.nan,w[2] if len(w)>3 else np.nan,p['t'],p['t']>=17*60]
        Z[a_,c,14]=one and c==0
LB=dict(zip(range(14),['交換有無','交換点数','チルト','体重','調整重量','当地勝率','ボート2連率','2走目','今期F','-','気温','水温','締切時刻','17時以降']))
if CHECK:
    print('レース',n,'全データあり',ok.sum(),'番組表',len(PR),'1号艇が展示で1コース %.3f'%np.nanmean(Z[ok,0,14]))
    for j,l_ in LB.items():
        x=Z[ok][:,:,j];print(l_,'欠け %.3f'%np.isnan(x).mean(),'平均 %.3f 最小 %.2f 最大 %.2f'%(np.nanmean(x),np.nanmin(x),np.nanmax(x)))
    sys.exit()
def prep(j,lane=False):
    x=Z[:,:,j].copy()
    if lane:
        x=(x-np.nanmean(x))/np.nanstd(x);x=np.where(np.isfinite(x),x,0)*np.nan_to_num(Z[:,:,14]);return x[:,:,None]
    with np.errstate(all='ignore'):
        import warnings;warnings.simplefilter('ignore');x=x-np.nanmean(x,1,keepdims=True)
    x=np.where(np.isfinite(x),x,0);return np.clip(x/x.std(),-5,5)[:,:,None]
cat=lambda *v:np.concatenate(v,2)
G_={'①部品交換':cat(prep(0),prep(1)),'②チルト':prep(2),'③体重・調整重量':cat(prep(3),prep(4)),'④当地勝率':prep(5),'⑤ボート2連率':prep(6),'⑥同日の2走目':prep(7),'⑦今期のF':prep(8),'⑧気温・水温×1コース':cat(prep(10,1),prep(11,1)),'⑨時間帯×1コース':cat(prep(12,1),prep(13,1))}
G_['⑩全部']=cat(*G_.values())
B2=rng.integers(0,m,(20000,m));nd_=np.bincount(dy,minlength=m);ci2=lambda v,q:np.percentile(np.bincount(dy,v,m)[B2].sum(1)/nd_[B2].sum(1),q)
P=M['cur'][I].astype(float);P/=P.sum(1,keepdims=True);l1,l2,l3=stages(P);L3=np.full((n,6,6,6),-30.);L3[:,t1,t2,t3]=l3
U=[l1,l2[a,y[:,0]].copy(),L3[a,y[:,0],y[:,1]].copy()];U[1][a,y[:,0]]=-30;U[2][a,y[:,0]]=-30;U[2][a,y[:,1]]=-30
def fit(X):
    d=X.shape[2];Q=np.zeros((n,120));WW=[]
    for f in range(4):
        tr=fo!=f;te=~tr;w=[]
        for s in range(3):
            Us=U[s][tr];Xs=X[tr];ys=y[tr,s];c=np.arange(tr.sum())
            def g(b):
                p=soft(Us+Xs@b);return -np.log(p[c,ys]+1e-12).sum()+.5*b@b*10,-(Xs[c,ys]-(p[:,:,None]*Xs).sum(1)).sum(0)+10*b
            w.append(minimize(g,np.zeros(d),jac=True,method='L-BFGS-B').x)
        WW.append(w);e=[X[te]@b for b in w];p1=soft(l1[te]+e[0]);u2=l2[te]+e[1][:,None,:];u2[:,range(6),range(6)]=-30;p2_=soft(u2)
        u3=L3[te]+e[2][:,None,None,:];mask=np.zeros((6,6,6),bool)
        for i in range(6):mask[i,:,i]=1;mask[:,i,i]=1
        u3[:,mask]=-60;p3=soft(u3);q=p1[:,t1]*p2_[:,t1,t2]*p3[:,t1,t2,t3];Q[te]=q/q.sum(1,keepdims=True)
    return Q,np.mean([w[0] for w in WW],0)
def met(Q):
    G=Q>=.1;j=(Q@F).argmax(1);k=(Q@F2).argmax(1);o=np.ones(n);top=np.zeros((n,120));np.put_along_axis(top,np.argsort(-Q,1)[:,:5],1,1)
    return {'5点':rate((top*pa).sum(1),5*o),'P10':rate((G*pa).sum(1),G.sum(1)*1.),'単勝':rate(pwi[a,j],o),'複勝':rate(ppi[a,k],o)}
Q0,_=fit(XO);b0=met(Q0);base=-np.log(Q0[a,ti[I]]);print('レース',n,'全データあり',ok.sum(),f'\n土台(一周など込み) ll {base.mean():.4f}',{k:round(v[0],1) for k,v in b0.items()})
for lab,X in G_.items():
    Q,w=fit(cat(XO,X));df=-np.log(Q[a,ti[I]])-base;c=ci2(df,(.25,2.5,97.5,99.75));r_=met(Q)
    print(f"{lab} | ll差 {df.mean():+.4f} 99.5%幅 {c[0]:+.4f}〜{c[3]:+.4f} (95%幅 {c[1]:+.4f}〜{c[2]:+.4f}) | {'効果あり' if c[3]<0 else '悪化' if c[0]>0 else '効果なし'} | "+' '.join('%s %.1f(差%+.1f %+.1f〜%+.1f)'%(k,v[0],v[0]-b0[k][0],*np.percentile(v[1]-b0[k][1],(2.5,97.5))) for k,v in r_.items()),'| 1着の重み',w[3:].round(3))
