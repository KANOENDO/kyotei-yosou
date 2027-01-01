# 'W' は通常、'W_一周なし' は一周(半周)が未掲載のとき用。
# 一周・まわり足・直線の補正の重みを5,000レース全部で決め、data/tenji_weights.json 用に出力。標準化と式は ex_tenji.py の②と同じ
import sys;OUT=sys.argv[1]
src=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ex_tenji.py').read().split("for nm in('cur','nn'):")[0].replace("XO/=XO.std((0,1))","SD=XO.std((0,1));XO/=SD");exec(src)
P=M['cur'][I].astype(float);P/=P.sum(1,keepdims=True);l1,l2,l3=stages(P);L3=np.full((n,6,6,6),-30.);L3[:,t1,t2,t3]=l3
U=[l1,l2[a,y[:,0]].copy(),L3[a,y[:,0],y[:,1]].copy()];U[1][a,y[:,0]]=-30;U[2][a,y[:,0]]=-30;U[2][a,y[:,1]]=-30
def fitW(XO):
    W_=[]
    for s in range(3):
        def g(b):
            p=soft(U[s]+XO@b);return -np.log(p[a,y[:,s]]+1e-12).sum()+5*b@b,-(XO[a,y[:,s]]-(p[:,:,None]*XO).sum(1)).sum(0)+10*b
        W_.append(minimize(g,np.zeros(3),jac=True,method='L-BFGS-B').x)
    return [[round(float(z),5) for z in w] for w in W_]
o={'項目':['一周','まわり足','直線'],'sd':[round(float(z),6) for z in SD],'W':fitW(XO),'W_一周なし':fitW(XO*np.array([0,1,1.])),'races':n,'期間':[str(min(dt)),str(max(dt))]}
json.dump(o,open(OUT,'w'),ensure_ascii=False);print(o)
json.dump({'keys':['%s_%s_%02d'%keys[i] for i in I[:400]]},open('/tmp/claude-0/s/269124381309/scratchpad/exp/chk.json','w'));np.savez('/tmp/claude-0/s/269124381309/scratchpad/exp/chk.npz',XO=XO[:400],P=P[:400])
