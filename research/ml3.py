# 勾配ブースティング(1〜3着)・ランダムフォレスト(1〜3着)・ニューラルネットを、現行と同じ月次ウォークフォワードで比べる。使い方: python3 ml3.py 手法(gb3|rf3|nn) 月,月,...
# ── 取得前ではなく「結果を見る前」に固定した条件 ──
#  材料は「追加版(add)」と同じ。各月の前月までだけで学習。設定は1通りだけで、結果を見て選び直さない
#  主指標=3連単logloss(addとの差の95%幅、日単位)。副指標=3連単確率10%以上・単勝本命の回収率、4,000Rの単勝・複勝の固定基準
import sys
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/run.py').read().replace('s.pkl','ys2.pkl')
exec(src.split("def flat(X):")[0].split("M={}")[0])
import time
kind=sys.argv[1];MO=np.array([d[:6] for d in date]);ID={p:i for i,p in enumerate(P6)}
RX=rel(Xx).astype('float32');B=np.concatenate([Xx,rel(Xx),np.repeat(Xx[:,:1,:8],6,1)],2).astype('float32');C=Xx[:,:,:8].astype('float32')
TI=np.array([ID[tuple(o)] for o in O]);LN=np.repeat(np.arange(6,dtype='float32')[None],N,0)
P2=[(a,b) for a in range(6) for b in range(6) if a!=b];P3=[(a,b,c) for a,b,c in P6]
def s2(i,a,b):   # 1着a(配列)のもとで b が2着になるか: bの材料+aの材料+差
    return np.concatenate([B[i,b],C[i,a],C[i,b]-C[i,a],LN[i,a][:,None],(LN[i,b]-LN[i,a])[:,None]],1)
def s3(i,a,b,c):return np.concatenate([s2(i,a,c),C[i,b],C[i,c]-C[i,b],LN[i,b][:,None],(LN[i,c]-LN[i,b])[:,None]],1)
gbp=dict(objective='binary',learning_rate=.03,num_leaves=15,min_data_in_leaf=200,feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=2,seed=1)
rfp=dict(objective='binary',boosting='rf',num_leaves=255,min_data_in_leaf=50,feature_fraction_bynode=.35,bagging_fraction=.63,bagging_freq=1,verbose=-1,num_threads=2,seed=1)
def trees(t,e):
    p,R=(gbp,250) if kind=='gb3' else (rfp,300);fit1=lambda X,y:lgb.train(p,lgb.Dataset(X,y),R)
    o=O[t];n=len(t);ne=len(e)
    m=fit1(B[t].reshape(-1,B.shape[2]),(np.arange(6)[None]==o[:,[0]]).astype(int).ravel());q1=m.predict(B[e].reshape(-1,B.shape[2])).reshape(-1,6);q1/=q1.sum(1,keepdims=True)
    i=np.repeat(t,6);b=np.tile(np.arange(6),n);a=np.repeat(o[:,0],6);k=b!=a;m=fit1(s2(i[k],a[k],b[k]),(b[k]==np.repeat(o[:,1],6)[k]).astype(int))
    q2=np.zeros((ne,6,6))
    for a_,b_ in P2:q2[:,a_,b_]=m.predict(s2(e,np.full(ne,a_),np.full(ne,b_)))
    q2/=q2.sum(2,keepdims=True)
    b2=np.repeat(o[:,1],6);k=(b!=a)&(b!=b2);m=fit1(s3(i[k],a[k],b2[k],b[k]),(b[k]==np.repeat(o[:,2],6)[k]).astype(int))
    q3=np.zeros((ne,6,6,6))
    for a_,b_,c_ in P3:q3[:,a_,b_,c_]=m.predict(s3(e,np.full(ne,a_),np.full(ne,b_),np.full(ne,c_)))
    q3/=np.maximum(q3.sum(3,keepdims=True),1e-9)
    return np.stack([q1[:,a]*q2[:,a,b]*q3[:,a,b,c] for a,b,c in P6],1)
def nn(t,e):
    # 各艇の材料→共通の2層(64)で要約、レース全体の平均も見る。1着/2着(1着艇を見て)/3着(1・2着艇を見て)の点数。5回の平均。最後の10%(時期が新しい分)で止め時を決める
    import jax,jax.numpy as jnp,optax
    X=np.concatenate([Xx,rel(Xx)],2).astype('float32');mu=X[t].mean((0,1));sd=X[t].std((0,1))+1e-6;X=np.clip((X-mu)/sd,-6,6);X=np.concatenate([X,np.repeat(np.eye(6,dtype='float32')[None],N,0)],2)
    d=X.shape[2];H=64;cut=int(len(t)*.9);ta,tv=t[:cut],t[cut:];ia,ib,ic=IA.T
    def init(k):
        ks=jax.random.split(k,6);w=lambda k,a,b:(jax.random.normal(k,(a,b))*np.sqrt(2/a)*(1 if b>1 else .1),jnp.zeros(b))
        return dict(a=w(ks[0],d,H),b=w(ks[1],2*H,H),o1=w(ks[2],H,1),p=w(ks[3],2*H,H),o2=w(ks[4],H,1),q=(w(ks[5],3*H,H),w(ks[0],H,1)))
    L=lambda w,x:x@w[0]+w[1]
    def lp(p,x,key=None):
        dr=lambda h,k:h if key is None else h*jax.random.bernoulli(jax.random.fold_in(key,k),.8,h.shape)/.8
        h=dr(jax.nn.relu(L(p['a'],x)),0);h=dr(jax.nn.relu(L(p['b'],jnp.concatenate([h,jnp.broadcast_to(h.mean(1,keepdims=True),h.shape)],-1))),1);n=x.shape[0]
        l1=jax.nn.log_softmax(L(p['o1'],h)[...,0])
        hb=jnp.broadcast_to(h[:,None],(n,6,6,H));ha=jnp.broadcast_to(h[:,:,None],(n,6,6,H));E1=jnp.eye(6,dtype=bool)
        l2=jax.nn.log_softmax(jnp.where(E1[None],-1e9,L(p['o2'],jax.nn.relu(L(p['p'],jnp.concatenate([hb,ha],-1))))[...,0]),-1)
        g=jnp.concatenate([jnp.broadcast_to(h[:,None,None],(n,6,6,6,H)),jnp.broadcast_to(h[:,:,None,None],(n,6,6,6,H)),jnp.broadcast_to(h[:,None,:,None],(n,6,6,6,H))],-1)
        l3=jax.nn.log_softmax(jnp.where(E1[None,:,None,:]|E1[None,None,:,:],-1e9,L(p['q'][1],jax.nn.relu(L(p['q'][0],g)))[...,0]),-1)
        return l1[:,ia]+l2[:,ia,ib]+l3[:,ia,ib,ic]
    IJ=jnp.array(IA)
    def lo(p,x,y,key=None):   # lp の正解の組み合わせだけを計算する(値は lp と同じ。学習を速くするため)
        dr=lambda h,k:h if key is None else h*jax.random.bernoulli(jax.random.fold_in(key,k),.8,h.shape)/.8
        h=dr(jax.nn.relu(L(p['a'],x)),0);h=dr(jax.nn.relu(L(p['b'],jnp.concatenate([h,jnp.broadcast_to(h.mean(1,keepdims=True),h.shape)],-1))),1);n=x.shape[0];r=jnp.arange(n)
        A,B_,C_=IJ[y].T;ha=jnp.broadcast_to(h[r,A][:,None],h.shape);hb=jnp.broadcast_to(h[r,B_][:,None],h.shape);e=jnp.eye(6,dtype=bool)
        l1=jax.nn.log_softmax(L(p['o1'],h)[...,0])
        l2=jax.nn.log_softmax(jnp.where(e[A],-1e9,L(p['o2'],jax.nn.relu(L(p['p'],jnp.concatenate([h,ha],-1))))[...,0]),-1)
        l3=jax.nn.log_softmax(jnp.where(e[A]|e[B_],-1e9,L(p['q'][1],jax.nn.relu(L(p['q'][0],jnp.concatenate([h,ha,hb],-1))))[...,0]),-1)
        return l1[r,A]+l2[r,B_]+l3[r,C_]
    loss=lambda p,x,y,k:-lo(p,x,y,k).mean()
    _p=init(jax.random.PRNGKey(9));_x=X[ta[:200]];_y=TI[ta[:200]];_k=jax.random.PRNGKey(3)
    for kk in(None,_k):assert np.abs(np.asarray(lp(_p,_x,kk)[np.arange(200),_y]-lo(_p,_x,_y,kk))).max()<1e-4
    opt=optax.adamw(1e-3,weight_decay=1e-3);f=jax.jit(lambda p,x:lp(p,x));fo=jax.jit(lambda p,x,y:lo(p,x,y))
    @jax.jit
    def step(p,s,x,y,k):g=jax.grad(loss)(p,x,y,k);u,s=opt.update(g,s,p);return optax.apply_updates(p,u),s
    pr=lambda p,i:np.concatenate([np.asarray(f(p,X[j])) for j in np.array_split(i,max(1,len(i)//1000))]);out=0
    for sd_ in range(5):
        p=init(jax.random.PRNGKey(sd_));s=opt.init(p);r=np.random.default_rng(sd_);best=(9,None);bad=0;c=0
        for ep in range(40):
            z=r.permutation(ta)
            for j in range(0,len(z)-255,256):c+=1;y=z[j:j+256];p,s=step(p,s,X[y],TI[y],jax.random.PRNGKey(c+10**6*sd_))
            v=-np.concatenate([np.asarray(fo(p,X[j],TI[j])) for j in np.array_split(tv,max(1,len(tv)//1000))]).mean()
            if v<best[0]-1e-5:best=(v,p);bad=0
            else:bad+=1
            if bad>=4:break
        out=out+np.exp(pr(best[1],e))/5
    return out/out.sum(1,keepdims=True)
for m in sys.argv[2].split(','):
    p=W+f'ml/{kind}_{m}.pkl'
    if os.path.exists(p):continue
    t0=time.time();t=np.where(MO<m)[0];e=np.where(MO==m)[0];P=(nn if kind=='nn' else trees)(t,e)
    pickle.dump(([S[i][0] for i in e],P.astype('float32')),open(p,'wb'));print(kind,m,len(t),len(e),'3連単ll %.4f'%-np.log(P[np.arange(len(e)),TI[e]]).mean(),'秒%.0f'%(time.time()-t0),flush=True)
