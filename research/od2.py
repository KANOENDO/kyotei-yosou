src=open('/tmp/kyotei_research/od.py').read()
ys=open('/tmp/kyotei_research/ys.py').read()
ld=ys[ys.index("load='''")+8:ys.index("'''\n",ys.index("load='''")+8)].replace("wf_*.pkl","wf_20261[01].pkl")
b=open('/tmp/kyotei_research/base.py').read();i=b.index("S=pickle");j=b.index("P6=list")
exec((b[:i]+ld+"\n"+b[j:]).replace('特徴量追加(展示込み)','add').replace('現行v2(展示込み)','cur'))
import os,json
body=src[src.index("OD=np.full"):src.index("print('-- 確率帯')")]
exec(body)
print('経過: 新規=前回未使用分は約',h.sum()-501)
for nm in('cur','add'):
    T=A[nm]['tri'];ev=T*X;print('##',nm)
    for th in(.06,.08,.1):
        cell(f'確率≧{th} 全部',T>=th)
        for a,b2 in((0,.8),(.8,1),(1,1.2),(1.2,9),(1,9)):cell(f'  EV{a}-{b2}',(T>=th)&(ev>=a)&(ev<b2))
r=np.where(h)[0];ti=np.array([P6.index(tuple(S[n][4])) for n in r]);T=A['add']['tri']
for w in(0,.1,.2,.3,.5,1):
    q=np.power(np.maximum(T[r],1e-9),w)*np.power(np.maximum(mk[r],1e-9),1-w);q/=q.sum(1,keepdims=True);print('モデル比率',w,'ll %.4f'%-np.log(q[np.arange(len(r)),ti]).mean())
q=np.power(np.maximum(T,1e-9),.2)*np.power(np.maximum(mk,1e-9),.8);q/=np.maximum(q.sum(1,keepdims=True),1e-9)
for a,b2 in((.7,.8),(.8,.9),(.9,1),(1,9)):cell(f'混合EV{a}-{b2} (確率2%以上)',(q>=.02)&(q*X>=a)&(q*X<b2))
