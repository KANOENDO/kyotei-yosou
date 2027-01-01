# 同じ10-11月で 学習7千R(前回) vs 1年分
import pickle,glob,numpy as np,itertools
W='/tmp/kyotei_research/';P6=list(itertools.permutations(range(6),3))
S=[s for s in pickle.load(open(W+'s.pkl','rb')) if s[1].shape[0]==6];te,M=pickle.load(open(W+'m.pkl','rb'))
old={S[i][0]:(M['現行v2(展示込み)'][j],M['現行v2(朝・展示なし)'][j],P6.index(tuple(S[i][4]))) for j,i in enumerate(te)}
o=[[],[]];n=[[],[]]
for f in('10','11'):
    k,d=pickle.load(open(W+f'wf_2026{f}.pkl','rb'))
    for j,x in enumerate(k):
        if x in old:
            t=old[x][2]
            for q,m in((0,'cur'),(1,'morn')):o[q].append(-np.log(old[x][q][t]));n[q].append(-np.log(d[m][j][t]))
for q,m in((0,'展示込み'),(1,'朝')):
    a=np.array(o[q]);b=np.array(n[q]);z=a-b;print(m,len(a),'1.5か月学習 %.4f  1年学習 %.4f  差 %.4f ± %.4f'%(a.mean(),b.mean(),z.mean(),1.96*z.std()/len(z)**.5))
