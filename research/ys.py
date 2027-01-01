import re,glob
b=open('/tmp/kyotei_research/base.py').read()
i=b.index("S=pickle");j=b.index("P6=list")
load='''Q=pickle.load(open(W+'ys.pkl','rb'));Q={s[0]:s for s in Q};import glob
S=[];M={}
for f in sorted(glob.glob(W+'wf_*.pkl')):
    k,o=pickle.load(open(f,'rb'));S+=[Q[x] for x in k]
    for n,v in o.items():M.setdefault(n,[]).append(v.astype('float32'))
M={n:np.concatenate(v) for n,v in M.items()}
'''
b=b[:i]+load+b[j:]
b=b.replace("late=date>='20261025'","late=date>='20261001'").replace('特徴量追加(展示込み)','add').replace('現行v2(展示込み)','cur')
exec(b)
H='案 | R数 | 的中% | 回収% | 95%幅 | 1-9月(未使用) | 10-11月'
print(N,H);ti=np.array([P6.index(tuple(s[4])) for s in S]);r=np.arange(N)
for n in M:
    p=A[n]['win'];print(n,'1着的中%.4f 1着ll%.4f 3連単ll%.4f'%((p.argmax(1)==ti//20).mean(),-np.log(p[r,ti//20]).mean(),-np.log(M[n][r,ti]).mean()))
print('1号艇1着率',(ti<20).mean());h1=IA[:,0]==0
for n in('cur','add','gb'):
    T=A[n]['tri'];p=A[n]['win'];mx=p.max(1);t5=topk(T,5);B1=topk(T,5,h1);print('##',n)
    rep('基準5点','tri',t5)
    for v,j in big.items():rep(v+' 1固定','tri',B1,jcd==j);rep(v+' 自由','tri',t5,jcd==j)
    rep('全国 1固定','tri',B1)
    s=mx>=.75;rep('≧.75 3連単3点','tri',topk(T,3),s);rep('≧.75 3連単5点','tri',t5,s);rep('≧.75 2連複2点','qn',topk(A[n]['qn'],2),s)
    rep('単勝本命','win',topk(p,1))
    for th in(.04,.06,.08,.1,.12,.15):rep(f'確率≧{th}','tri',(T>=th)*1.)
    for th in(.08,.1):rep(f'3場 確率≧{th}','tri',(T>=th)*1.,my);rep(f'大村 確率≧{th}','tri',(T>=th)*1.,jcd=='24')
print('## 季節(add 確率≧.08 / 基準)');T=full['tri'];mo=np.array([d[4:6] for d in date])
for m in sorted(set(mo)):
    s=mo==m;f=lambda B:100*(B*R['tri'])[s].sum()/(100*B[s].sum());print(m,s.sum(),'%.1f / %.1f'%(f((T>=.08)*1.),f(topk(T,5))))
