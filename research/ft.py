import sys
src=open('/tmp/kyotei_research/run.py').read().replace('s.pkl','ys2.pkl').split("def flat(X):")[0].split("M={}")[0]
exec(src);NF=pickle.load(open(W+'newf.pkl','rb'));ok=np.array([s[0] in NF for s in S]);G=np.array([NF.get(s[0],np.zeros((6,5))) for s in S],float)
MO=np.array([d[:6] for d in date]);a,b=sys.argv[1].split('-');t=np.where((MO<a)&ok)[0];e=np.where((MO>=a)&(MO<=b)&ok)[0]
ti=np.array([P6.index(tuple(O[i])) for i in e]);L={};PR={}
for n,X in(('現行',Xf),('現行+風向',np.concatenate([Xf,G[:,:,:1]],2)),('現行+決まり手',np.concatenate([Xf,G[:,:,1:]],2)),('改良',Xx),('改良+両方',np.concatenate([Xx,G],2))):
    w=fit([(X[i],O[i]) for i in t],l2=0.003,iters=250);P=tri([X[e]@w[k] for k in range(3)]);L[n]=-np.log(P[np.arange(len(e)),ti]);PR[n]=P
pay=np.array([S[i][5]['tri'][0][1] for i in e])
for n in L:
    z=L[n.split('+')[0]]-L[n];B=PR[n]>=.1;r=np.arange(len(e));print(sys.argv[1],n,'ll %.4f 改善%.4f±%.4f | P10 点%d 回収%.1f'%(L[n].mean(),z.mean(),1.96*z.std()/len(z)**.5,B.sum(),(pay*B[r,ti]).sum()/B.sum()))
