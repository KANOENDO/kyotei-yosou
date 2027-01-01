import os,datetime,subprocess,time,lhafile
from concurrent.futures import ThreadPoolExecutor
K='/tmp/kyotei_research/K/'
a=datetime.date(2025,11,1);D=[a+datetime.timedelta(i) for i in range(273)]
def f(d):
    y=d.strftime('%y%m%d');o=K+f'K{y}.TXT'
    if os.path.exists(o):return 1
    p=K+f'k{y}.lzh'
    for t in range(3):
        if subprocess.run(['curl','-sS','-f','-m','60','-o',p,f'https://www1.mbrace.or.jp/od2/K/{d:%Y%m}/k{y}.lzh'],capture_output=True).returncode==0:break
        time.sleep(3)
    else:return 0
    z=lhafile.Lhafile(p);open(o,'wb').write(z.read(z.infolist()[0].filename));time.sleep(.3);return 1
t=time.time()
with ThreadPoolExecutor(3) as e:r=list(e.map(f,D))
print(D[0],D[-1],sum(r),'/',len(D),[str(d) for d,x in zip(D,r) if not x],time.time()-t)
