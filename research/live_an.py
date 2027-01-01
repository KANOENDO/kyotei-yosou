import glob,json,os,statistics as st
W='/tmp/claude-0/s/269124381309/scratchpad/exp/live/'
R=sorted({os.path.basename(p)[:14] for p in glob.glob(W+'2027*.json')});print('締切後まで揃ったR',sum(os.path.exists(W+r+'_-8.json') for r in R))
for t in('win','plc'):
    for m in(12,6,3,1):
        x=[];z=n=same=0
        for r in R:
            a,b=W+f'{r}_{m}.json',W+r+'_-8.json'
            if not(os.path.exists(a) and os.path.exists(b)):continue
            A,B=json.load(open(a)),json.load(open(b));g=lambda d,i:(d[t][i] if t=='win' else (d[t][i] or [0])[0]) or 0
            j=min(range(6),key=lambda i:g(B,i) or 99);k=min(range(6),key=lambda i:g(A,i) or 99);n+=1;same+=j==k
            if g(A,k) and g(B,k):x.append(g(B,k)/g(A,k))
            z+=sum(not g(A,i) for i in range(6))
        if x:print(t,m,'分前 R',n,'| 1番人気が締切時と同じ',same,'| その時の1番人気の締切/当時 中央%.2f'%st.median(x),'| ±10%%以内 %d/%d'%(sum(.9<=v<=1.1 for v in x),len(x)),'| オッズ0の艇',z)
