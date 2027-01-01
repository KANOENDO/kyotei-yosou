# 展示ST・一周/まわり足/直線を足す補正の判定。方法は fetch4.py 冒頭に固定(期間4分割の交差検証、主指標=3連単logloss改善の95%幅)
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/venue.py').read().split("def show(")[0];exec(src)
import gzip
from scipy.optimize import minimize
ix={'%s_%s_%02d'%k:i for i,k in enumerate(keys)};I=[];XS=[];XO=[]
for l in gzip.open('/home/user/kyotei-yosou/research/tenji_boatcast.jsonl.gz','rt'):
    x=json.loads(l)
    if x['race'] not in ix or not x['stt'] or len(x['stt'])<6:continue
    s=np.zeros((6,2));t=np.full((6,3),np.nan)
    try:
        for r in x['stt']:b=int(r[1])-1;f=r[4]=='F';s[b]=[-float('0'+r[3]) if f else float('0'+r[3]),f]
    except ValueError:continue
    for r in x.get('oriten') or []:
        for j,z in enumerate(r[1:4]):
            try:t[int(r[0])-1,j]=float(z) if float(z)>0 else np.nan
            except ValueError:pass
    if (x.get('items') or [''])[0]=='半周ラップ':t[:,0]*=2
    t=t-np.nanmean(t,0) if np.isfinite(t).any() else t
    t=np.where(np.isfinite(t),t,0);s=s-s.mean(0);I.append(ix[x['race']]);XS.append(s);XO.append(np.clip(t,-2,2))
I=np.array(I);XS=np.array(XS);XO=np.array(XO);XS/=XS.std((0,1));XO/=XO.std((0,1));n=len(I);a=np.arange(n);y=O[I][:,:3];dt=np.array([keys[i][0] for i in I]);qs=np.quantile(np.argsort(np.argsort(dt)),[.25,.5,.75]);fo=np.searchsorted(qs,np.argsort(np.argsort(dt)))
# 同じ日は同じ組に
fo=np.array([fo[np.argmax(dt==d)] for d in dt]);pa=pt[I];pwi=pw[I];ppi=pp[I];_,dy=np.unique(dt,return_inverse=True);m=dy.max()+1;B=rng.integers(0,m,(2000,m))
ci=lambda v:np.percentile(np.bincount(dy,v,m)[B].sum(1)/np.bincount(dy,minlength=m)[B].sum(1),(2.5,97.5))
print('レース',n,'組ごとの件数',np.bincount(fo));t1=IA[:,0];t2=IA[:,1];t3=IA[:,2]
def stages(P):
    p1=P@F;p12=np.zeros((n,6,6))
    for j in range(120):p12[:,t1[j],t2[j]]+=P[:,j]
    return np.log(p1+1e-9),np.log(p12/(p1[:,:,None]+1e-12)+1e-9),np.log(P/(p12[:,t1,t2]+1e-12)+1e-9)
def soft(u):u=u-u.max(-1,keepdims=True);e=np.exp(u);return e/e.sum(-1,keepdims=True)
def rate(num,den,G0=None):
    X_=np.bincount(dy,num,m);Y=np.bincount(dy,den,m);return 100*0+num.sum()/den.sum(),X_[B].sum(1)/np.maximum(1,Y[B].sum(1))
for nm in('cur',):
    P=M[nm][I].astype(float);P/=P.sum(1,keepdims=True);l1,l2,l3=stages(P);L3=np.full((n,6,6,6),-30.);L3[:,t1,t2,t3]=l3
    U=[l1,l2[a,y[:,0]].copy(),L3[a,y[:,0],y[:,1]].copy()];U[1][a,y[:,0]]=-30;U[2][a,y[:,0]]=-30;U[2][a,y[:,1]]=-30
    base=-np.log(np.maximum(P[a,ti[I]],1e-9));print(f'\n## {NM[nm]} 補正なし 3連単ll {base.mean():.4f}')
    def met(Q):
        G=Q>=.1;w=Q@F;q=Q@F2;j=w.argmax(1);k=q.argmax(1);o=np.ones(n);top=np.zeros((n,120));np.put_along_axis(top,np.argsort(-Q,1)[:,:5],1,1)
        return {'5点':rate((top*pa).sum(1),5*o),'P10':rate((G*pa).sum(1),G.sum(1)*1.),'単勝':rate(pwi[a,j],o),'複勝':rate(ppi[a,k],o)},(j==y[:,0]).mean()
    b0,h0=met(P);print('  回収率',{k:round(v[0],1) for k,v in b0.items()},'本命1着 %.1f%%'%(100*h0))
    for lab,X in(('全項目',XO),('一周を除く',XO*np.array([0,1,1.])),('一周だけ',XO*np.array([1,0,0.]))):
        d=X.shape[2];Q=np.zeros((n,120));WW=[]
        for f in range(4):
            tr=fo!=f;te=~tr;w=[]
            for s in range(3):
                Us=U[s][tr];Xs=X[tr];ys=y[tr,s];c=np.arange(tr.sum())
                def g(b):
                    p=soft(Us+Xs@b);return -np.log(p[c,ys]+1e-12).sum()+.5*b@b*10,-(Xs[c,ys]-(p[:,:,None]*Xs).sum(1)).sum(0)+10*b
                w.append(minimize(g,np.zeros(d),jac=True,method='L-BFGS-B').x)
            WW.append(w);e=[X[te]@b for b in w];nt=te.sum();p1=soft(l1[te]+e[0]);u2=l2[te]+e[1][:,None,:];u2[:,range(6),range(6)]=-30;p2_=soft(u2)
            u3=L3[te]+e[2][:,None,None,:];mask=np.zeros((6,6,6),bool)
            for i in range(6):mask[i,:,i]=1;mask[:,i,i]=1
            u3[:,mask]=-60;p3=soft(u3);q=p1[:,t1]*p2_[:,t1,t2]*p3[:,t1,t2,t3];Q[te]=q/q.sum(1,keepdims=True)
        l=-np.log(Q[a,ti[I]]);df=l-base;c_=ci(df);r_,h=met(Q);k1=-np.log((Q@F)[a,y[:,0]])+np.log((P@F)[a,y[:,0]])
        print(f"  {lab} | ll差 {df.mean():+.4f}({c_[0]:+.4f}〜{c_[1]:+.4f}) | 1着だけのll差 {k1.mean():+.4f} | 本命1着 {100*h:.1f}% | "+' '.join('%s %.1f(差%+.1f %+.1f〜%+.1f)'%(k,v[0],v[0]-b0[k][0],*np.percentile(v[1]-b0[k][1],(2.5,97.5))) for k,v in r_.items()))
        vv=np.array([keys[i][1] for i in I])
        for L_,z in(('大村',vv=='24'),('徳山',vv=='18'),('下関',vv=='19'),('3場',np.isin(vv,['24','18','19'])),('ほか',~np.isin(vv,['24','18','19']))):
            tp=lambda T_:np.array([pa[i_,np.argsort(-T_[i_])[:5]].sum() for i_ in np.where(z)[0]]);d1=df[z];bb=d1[rng.integers(0,len(d1),(2000,len(d1)))].mean(1);print(f"       {L_} {z.sum()}R ll差 {d1.mean():+.4f}({np.percentile(bb,2.5):+.4f}〜{np.percentile(bb,97.5):+.4f}) 5点 {tp(P).mean()/5:.1f}→{tp(Q).mean()/5:.1f}")
        print('     1着の重み(4組の平均)',np.mean([w[0] for w in WW],0).round(3))
