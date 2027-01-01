import sys,pickle
sys.path.insert(0,'/home/user/kyotei-yosou/tools')
from model_v2 import *
import lightgbm as lgb
W='/tmp/kyotei_research/'
S=pickle.load(open(W+'s.pkl','rb'))
S=[s for s in S if s[1].shape[0]==6]
N=len(S);date=np.array([s[0][0] for s in S]);jcd=np.array([s[0][1] for s in S])
Xm=np.array([s[1] for s in S]);Xf=np.array([s[2] for s in S]);E=np.array([s[3] for s in S]);O=np.array([s[4] for s in S])
tr=np.where(date<='20260930')[0];te=np.where(date>='20261001')[0]
late=date[te]>='20261025'
print('学習',len(tr),'検証',len(te),'後半',late.sum())
exd=(E[:,:,4].mean(1,keepdims=True)-E[:,:,4])*10*(E[:,:,4]>0)*((E[:,:,4]>0).all(1,keepdims=True))
def rel(a):return a-a.mean(1,keepdims=True)
extra=np.stack([rel(E[:,:,0]),E[:,:,1],E[:,:,2],-rel(E[:,:,3])*10],2)
# 隣(内側)の弱さ: 1つ内の艇の1着力・ST
inn=np.zeros((N,6,2));inn[:,1:,0]=-Xm[:,:-1,6];inn[:,1:,1]=-Xm[:,:-1,5]
wk=np.zeros((N,6,5))
for i in range(5):wk[:,i+1,i]=1
Xx=np.concatenate([Xf,extra,inn,wk],2)
Xmm=np.concatenate([Xm[:,:,:8],extra,inn,wk],2)
P6=list(itertools.permutations(range(6),3));IA=np.array(P6)
def sm(z,av):
    z=np.where(av,z,-1e9);z=z-z.max(1,keepdims=True);e=np.exp(z);return e/e.sum(1,keepdims=True)
def tri(Z,p1=None):
    # Z: list of 3 (n,6) score
    n=len(Z[0]);out=np.zeros((n,120));full=np.ones((n,6),bool)
    a1=sm(Z[0],full) if p1 is None else p1
    for a in range(6):
        av=full.copy();av[:,a]=False;p2=sm(Z[1],av)
        for b in range(6):
            if b==a:continue
            av2=av.copy();av2[:,b]=False;p3=sm(Z[2],av2)
            for c in range(6):
                if c in(a,b):continue
                out[:,P6.index((a,b,c))]=a1[:,a]*p2[:,b]*p3[:,c]
    return out
def lin(X):
    w=fit([(X[i],O[i]) for i in tr],l2=0.003);return [X[te]@w[k] for k in range(3)]
M={}
Zm=lin(Xm[:,:,:8]);M['現行v2(朝・展示なし)']=tri(Zm)
Zf=lin(Xf);M['現行v2(展示込み)']=tri(Zf)
Zmx=lin(Xmm);M['特徴量追加(展示なし)']=tri(Zmx)
Zx=lin(Xx);M['特徴量追加(展示込み)']=tri(Zx)
# LightGBM(1着): 自艇+他艇の全情報
def flat(X):
    n=len(X);A=[]
    base=np.concatenate([X,rel(X)],2)
    for i in range(6):
        A.append(np.concatenate([np.full((n,1),i),base[:,i],X[:,0,:8],X[:,max(i-1,0),:8]],1))
    return np.stack(A,1)
F=flat(np.concatenate([Xf,extra],2));y=(np.arange(6)[None]==O[:,[0]]).astype(int)
bst=lgb.train(dict(objective='binary',learning_rate=.03,num_leaves=15,min_data_in_leaf=200,feature_fraction=.5,bagging_fraction=.7,bagging_freq=1,lambda_l2=5,verbose=-1,num_threads=4,seed=1),lgb.Dataset(F[tr].reshape(-1,F.shape[2]),y[tr].reshape(-1)),250)
q=bst.predict(F[te].reshape(-1,F.shape[2])).reshape(-1,6);q/=q.sum(1,keepdims=True)
M['勾配ブースティング']=tri(Zx,q)
def p1of(P):return np.stack([P[:,IA[:,0]==a].sum(1) for a in range(6)],1)
b=p1of(M['特徴量追加(展示込み)'])*q;b=np.sqrt(b);b/=b.sum(1,keepdims=True)
M['合成(追加+GB)']=tri(Zx,b)
r=np.arange(len(te));ot=O[te];ti=np.array([P6.index(tuple(o)) for o in ot])
print('\n== 予想精度 ==\nモデル | 1着的中 | 1着logloss | 3連単1点目的中 | 3連単logloss')
print('常に1号艇 | %.3f'%(ot[:,0]==0).mean())
for n,P in M.items():
    p=p1of(P);print(n,'| %.4f | %.4f | %.4f | %.4f'%((p.argmax(1)==ot[:,0]).mean(),-np.log(p[r,ot[:,0]]).mean(),(P.argmax(1)==ti).mean(),-np.log(P[r,ti]).mean()))
pickle.dump((te,M),open(W+'m.pkl','wb'))
