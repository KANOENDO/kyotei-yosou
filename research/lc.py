exec(open('/tmp/kyotei_research/rb.py').read())
rng=np.random.default_rng(0);r=np.arange(len(te));ot=O[te];ti=np.array([P6.index(tuple(o)) for o in ot])
F=np.concatenate([Xx,rel(Xx)],2);F=np.concatenate([F,np.repeat(Xx[:,:1,:8],6,1)],2);y=(np.arange(6)[None]==O[:,[0]]).astype(int)
print('学習R | 現行v2 1着ll/3連単ll | 特徴量追加 | GB 1着ll')
for n in(500,1000,2000,3500,5000,7141):
    A=[]
    for rep in range(3 if n<7141 else 1):
        t=rng.choice(tr,n,replace=False);row=[]
        for X in(Xf,Xx):
            w=fit([(X[i],O[i]) for i in t],l2=0.003,iters=250);P=tri([X[te]@w[k] for k in range(3)])
            p=np.stack([P[:,np.array(P6)[:,0]==a].sum(1) for a in range(6)],1);row+=[-np.log(p[r,ot[:,0]]).mean(),-np.log(P[r,ti]).mean()]
        b=lgb.train(dict(objective='binary',learning_rate=.03,num_leaves=15,min_data_in_leaf=min(200,n//10),feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=2),lgb.Dataset(F[t].reshape(-1,F.shape[2]),y[t].reshape(-1)),200)
        q=b.predict(F[te].reshape(-1,F.shape[2])).reshape(-1,6);q/=q.sum(1,keepdims=True);row.append(-np.log(q[r,ot[:,0]]).mean());A.append(row)
    print(n,np.round(np.mean(A,0),4),flush=True)
