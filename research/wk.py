import sys
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/run.py').read().replace('s.pkl','ys2.pkl').split("def flat(X):")[0].split("M={}")[0]
exec(src);NF=pickle.load(open(W+'wakuf.pkl','rb'));G=np.array([NF[s[0]] for s in S],float)
MO=np.array([d[:6] for d in date]);a=sys.argv[1];t=np.where(MO<a)[0];e=np.where(MO==a)[0];C=lambda *z:np.concatenate(z,2)
V={'現行':Xf,'現行+同枠着順':C(Xf,G[:,:,:1]),'現行+同枠4種':C(Xf,G[:,:,:4]),'直近着順を同枠に置換':C(np.delete(Xf,4,2),G[:,:,:1]),'現行+同コース4種':C(Xf,G[:,:,4:]),'改良':Xx,'改良+同枠4種':C(Xx,G[:,:,:4])}
out={}
for n,X in V.items():
    w=fit([(X[i],O[i]) for i in t],l2=0.003,iters=250);out[n]=tri([X[e]@w[k] for k in range(3)]).astype('float32')
    if n=='現行+同枠着順':print(a,len(t),len(e),'同枠着順の重み',w[:,-1].round(3),'直近着順',w[:,4].round(3),flush=True)
pickle.dump(([S[i][0] for i in e],out),open(W+f'wk_{a}.pkl','wb'))
