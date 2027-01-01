# 材料を1つずつ外して学習し直し、精度の変化を見る。学習=2025-11-15〜2026-08-31、検証=2026-09-01〜12-31(全設定で同じ)
# 使い方: python3 abl.py cur|nn 分担番号 分担数。NNは5つの乱数の平均(乱数は全設定で同じ)
import sys
kind,me,of=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);sys.argv=['x','nn','0']
s=open('/tmp/claude-0/s/269124381309/scratchpad/exp/ml3.py').read().split("for m in sys.argv[2]")[0]
a="X=np.concatenate([Xx,rel(Xx)],2).astype('float32')";assert s.count(a)==1
s=s.replace(a,"X=np.concatenate([Xx[:,:,KEEP],rel(Xx[:,:,KEEP])],2).astype('float32')")
a="np.repeat(np.eye(6,dtype='float32')[None],N,0)],2)\n    d=";assert s.count(a)==1
s=s.replace(a,"EYE*np.repeat(np.eye(6,dtype='float32')[None],N,0)],2)\n    d=")
KIND=kind;exec(s);kind=KIND
t=np.where(MO<='202608')[0];e=np.where(MO>'202608')[0]
# 内隣の艇の値は全国勝率(15)・直近ST(16)から作られるので、元の材料を外すときは一緒に外す
G={'なし(全部使う)':[]};G.update({n:[i] for i,n in enumerate(FEATS)})
if kind=='nn':G['全国勝率']=[6,15];G['直近ST']=[5,16];G.update({'級別':[11],'今節の成績':[12],'直近30日の着順':[13],'平均ST(通算)':[14],'内隣の艇の弱さ':[15,16],'枠番':list(range(17,22))})
G.update({'〔まとめて〕コース関係4つ':[0,1,2,3],'〔まとめて〕風・波':[9,10]})
if kind=='nn':G['〔まとめて〕最近の調子3つ']=[4,12,13];G['〔まとめて〕ST2つ']=[5,14,16]
for j,(n,dr) in enumerate(G.items()):
    p=W+f'abl/{kind}_{j:02d}.pkl'
    if j%of!=me or os.path.exists(p):continue
    t0=time.time()
    if kind=='cur':
        K=[i for i in range(11) if i not in dr];w=fit([(Xf[i][:,K],O[i]) for i in t],l2=0.003,iters=250);P=tri([Xf[e][:,:,K]@w[k] for k in range(3)])
    else:KEEP=[i for i in range(22) if i not in dr];EYE=0. if n=='枠番' else 1.;P=nn(t,e)
    pickle.dump((n,P.astype('float32')),open(p,'wb'));print(kind,n,len(t),len(e),'%.4f'%-np.log(P[np.arange(len(e)),TI[e]]).mean(),'秒%.0f'%(time.time()-t0),flush=True)
