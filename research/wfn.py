import sys
src=open('/tmp/kyotei_research/run.py').read().replace('s.pkl','ys2.pkl')
head,_=src.split("def flat(X):")
head=head.split("M={}")[0]
exec(head)
MO=np.array([d[:6] for d in date]);months=[m for m in sorted(set(MO)) if m>='202601']
if len(sys.argv)>1:months=sys.argv[1].split(',')
F=np.concatenate([Xx,rel(Xx),np.repeat(Xx[:,:1,:8],6,1)],2);y=(np.arange(6)[None]==O[:,[0]]).astype(int)
for m in months:
    t=np.where(MO<m)[0];e=np.where(MO==m)[0];Z={}
    for n,X in(('cur',Xf),('morn',Xm[:,:,:8]),('add',Xx)):
        w=fit([(X[i],O[i]) for i in t],l2=0.003,iters=250);Z[n]=[X[e]@w[k] for k in range(3)]
    b=lgb.train(dict(objective='binary',learning_rate=.03,num_leaves=15,min_data_in_leaf=200,feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=1),lgb.Dataset(F[t].reshape(-1,F.shape[2]),y[t].reshape(-1)),250)
    q=b.predict(F[e].reshape(-1,F.shape[2])).reshape(-1,6);q/=q.sum(1,keepdims=True)
    out={n:tri(z) for n,z in Z.items()};out['gb']=tri(Z['add'],q)
    pickle.dump(([S[i][0] for i in e],out),open(W+f'new_{m}.pkl','wb'));print(m,len(t),len(e),flush=True)
