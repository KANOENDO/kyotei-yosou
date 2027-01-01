# 1着確率の根拠: 2026年12月(4,857R)で、材料を1つずつレース間で入れ替え、1着loglossがどれだけ悪化するかを測る。学習は2026年11月まで
# 使い方: python3 ml_importance.py rf|nn 。同じ枠どうしで入れ替えるので、1号艇が有利という枠そのものの効果は測れない(枠番は必ず0になる)
import sys
kind=sys.argv[1];sys.argv=['x','nn' if kind=='nn' else 'rf3','202612']
s=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ml3.py').read().split("for m in sys.argv[2]")[0]
s=s.replace("out=out+np.exp(pr(best[1],e))/5","PS.append(best[1])").replace("return out/out.sum(1,keepdims=True)\n","return (lambda Xr:sum(np.exp(np.concatenate([np.asarray(f(q,z)) for z in np.array_split(tr_(Xr),5)])) for q in PS)/len(PS))\n").replace("range(5):\n        p=init","range(3):\n        p=init")
s=s.replace("    d=X.shape[2];H=64","    PS=[]\n    def tr_(Xr):\n        z=np.clip((np.concatenate([Xr,rel(Xr)],2).astype('float32')-mu)/sd,-6,6);return np.concatenate([z,np.repeat(np.eye(6,dtype='float32')[None],len(z),0)],2)\n    d=X.shape[2];H=64")
exec(s)
t=np.where(MO<'202612')[0];e=np.where(MO=='202612')[0];y=O[e][:,0];r=np.arange(len(e))
mk=lambda X:np.concatenate([X,rel(X),np.repeat(X[:,:1,:8],6,1)],2).astype('float32')
if kind=='nn':
    g=nn(t,e);fst=np.array([[q[0]==c for c in range(6)] for q in P6],float)
    def f1(X):q=g(X)@fst;return q/q.sum(1,keepdims=True)
else:
    rfp['num_threads']=3;m=lgb.train(rfp,lgb.Dataset(B[t].reshape(-1,B.shape[2]),(np.arange(6)[None]==O[t][:,[0]]).astype(int).ravel()),300)
    def f1(X):q=m.predict(mk(X).reshape(-1,B.shape[2])).reshape(-1,6);return q/q.sum(1,keepdims=True)
X=Xx[e];b=-np.log(f1(X)[r,y]).mean();G=dict(zip(FEATS,[[i] for i in range(11)]));G.update({'級別':[11],'今節の成績':[12],'直近30日の着順':[13],'平均ST(通算)':[14],'内隣の艇の弱さ':[15,16],'枠番':list(range(17,22)),'コース別成績(3種)まとめて':[0,1,2],'コース・枠まとめて':[0,1,2,3,17,18,19,20,21],'選手の調子まとめて':[4,12,13]})
R=[]
for n,c in G.items():
    d=[]
    for s_ in range(1):
        z=X.copy();p=np.random.default_rng(s_).permutation(len(e));z[:,:,c]=z[p][:,:,c];d.append(-np.log(f1(z)[r,y]).mean()-b)
    R.append((np.mean(d),n))
print('##',kind,'1着logloss %.4f'%b);[print(f'{n} | {v:+.4f}') for v,n in sorted(R,reverse=True)]
