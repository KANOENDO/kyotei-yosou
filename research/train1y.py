# 運用用の重み(1年分)。コース別成績は各レースより前の期のファン手帳を使う(ybuild2.py で作成した ys2.pkl)
src=open('/tmp/kyotei_research/run.py').read().replace('s.pkl','ys2.pkl').split("def flat(X):")[0].split("M={}")[0]
exec(src);import json,sys
MORN=[i for i,f in enumerate(FEATS) if f not in('展示','1C×風速','1C×波高')]
Wm=fit([(Xm[i][:,MORN],O[i]) for i in range(N)],l2=0.003,iters=300);Wf=fit([(Xf[i],O[i]) for i in range(N)],l2=0.003,iters=300)
json.dump({'feats':FEATS,'cols_morning':MORN,'W_morning':Wm.tolist(),'W_final':Wf.tolist(),'train':[min(date),max(date)],'races':N},open(sys.argv[1],'w'),ensure_ascii=False,indent=1);print(N,min(date),max(date))
