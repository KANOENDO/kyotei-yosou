exec(open('/tmp/kyotei_research/base.py').read())
R['wd']=table('wd',q2,0);R['plc']=table('plc',c1,1)
print('## 単勝/複勝/拡連複\n'+H)
mx=p1.max(1);fav=p1.argmax(1);W1=topk(p1,1)
for a,b in((0,.45),(.45,.55),(.55,.65),(.65,.75),(.75,1.1)):rep(f'単勝 本命確率{a}-{b}','win',W1,(mx>=a)&(mx<b))
rep('単勝 本命=1号艇','win',W1,fav==0);rep('単勝 本命≠1号艇','win',W1,fav!=0)
rep('単勝 3場','win',W1,my);rep('単勝1号艇固定 3場','win',topk(np.tile([1.,0,0,0,0,0],(N,1)),1),my)
for n,j in big.items():rep('単勝 '+n,'win',W1,jcd==j)
rep('複勝 本命','plc',W1);
wdp=np.stack([sum(full['trio'][:,i] for i,c in enumerate(q3) if set(q)<=set(c)) for q in q2],1)
for k in(1,2):rep(f'拡連複 上位{k}','wd',topk(wdp,k))
print('\n## 高自信 × 券種\n'+H)
for t in(.65,.75):
  s=mx>=t
  for kind,k in(('ex',1),('ex',2),('qn',1),('qn',2),('trio',1),('tri',1),('tri',3),('tri',5),('tri',8)):rep(f'≧{t} {kind}{k}点',kind,topk(full[kind],k),s)
# 人気帯別(他券種)
print('\n人気別 2連単:',[(k,round(sum(r[1] for s in S for r in s[5].get('ex',[]) if r[2]==k)/N,1)) for k in(1,2,3,5,8,12,20)])
# 単勝払戻の分布
w=[r[1] for s in S for r in s[5].get('win',[])];print('単勝払戻 中央値',np.median(w),'100円元返し率',np.mean(np.array(w)==100))
imp=[1/(r[1]/100) for s in S for r in s[5].get('win',[])]
