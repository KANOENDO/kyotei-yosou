import re
b=open('/tmp/kyotei_research/ys.py').read()
b=b.split("print(N,H)")[0].replace("ys.pkl","ys2.pkl").replace("wf_*.pkl","new_*.pkl").replace("20261001'\"","20261201'\"").replace("1-9月(未使用) | 10-11月","11/18-30 | 12月")
b=b.replace("for f in sorted(glob.glob","for f in sorted(glob.glob",1)
b=b.replace("S+=[Q[x] for x in k]","m=[x[0]>='20261118' for x in k];S+=[Q[x] for x,z in zip(k,m) if z]").replace("M.setdefault(n,[]).append(v.astype('float32'))","M.setdefault(n,[]).append(v[np.array(m)].astype('float32'))")
exec(b)
print('期間',min(date),max(date),N);print(H)
for n in('cur','add','gb'):
    T=A[n]['tri'];p=A[n]['win'];print('##',n);rep('毎回5点','tri',topk(T,5));rep('大村 1固定','tri',topk(T,5,IA[:,0]==0),jcd=='24');rep('大村 自由','tri',topk(T,5),jcd=='24')
    for th in(.06,.08,.1,.12):rep(f'確率≧{th}','tri',(T>=th)*1.)
    rep('3場 確率≧.1','tri',(T>=.1)*1.,my);rep('単勝本命','win',topk(p,1));rep('≧.75 2連複2点','qn',topk(A[n]['qn'],2),p.max(1)>=.75)
