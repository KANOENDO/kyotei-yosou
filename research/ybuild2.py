import os,sys,csv,glob,re
W='/tmp/kyotei_research/';R='/home/user/kyotei-yosou'
sys.path.insert(0,R+'/tools')
for p in glob.glob(W+'K/*.TXT')+glob.glob(R+'/data/K/*.TXT'):
    q=W+'Y/K/'+os.path.basename(p)
    if not os.path.exists(q):os.symlink(p,q)
import kfiles
rows=[]
for fn in sorted(os.listdir(W+'Y/K')):rows+=kfiles.parse(W+'Y/K/'+fn)
with open(W+'Y/race_history.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
open(W+'Y/races.csv','w',encoding='utf-8-sig').write('日付,場,R\n')
import shutil;shutil.copy(R+'/data/course_stats_2604.csv',W+'Y/')
src=open(W+'build.py').read()
src=src.replace("from model_v2 import *","import model_v2;model_v2.BASE='"+W+"Y'\nfrom model_v2 import *")
src=src.replace("KD=R+'/data/K/'","KD=W+'Y/K/'").replace("'20260815'","'20251115'").replace("s.pkl","ys2.pkl")
# ファン手帳を時期で切替 / 場×コースは前月末までの累計
src=src.replace("S=[]\n","""S=[]
def fanload(p):
    fan={r['登番']:r for r in csv.DictReader(open(p,encoding='utf-8-sig'))};pr={}
    for c in range(1,7):
        n=sum(int(r[f'{c}C進入']) for r in fan.values());a=[sum(int(r[f'{c}C{j}着']) for r in fan.values()) for j in(1,2,3)]
        pr[c]=(a[0]/n,(a[0]+a[1])/n,sum(a)/n)
    return fan,pr
FA=fanload(W+'fan/course_stats_2510.csv');FB=fanload(W+'Y/course_stats_2604.csv');FC=fanload(W+'fan/course_stats_2610.csv')
cnt={};pend=[];cm=None
def setm(k):
    D.fan,D.prior=(FA if k[0]<'20260501' else FB if k[0]<'20261101' else FC)
    D.venue={q:(v[1]+20*D.prior[q[1]][0])/(v[0]+20) for q,v in cnt.items()}
""",1)
src=src.replace("    xs=D.races[k]\n","    xs=D.races[k]\n    if k[0][:6]!=cm:\n        cm=k[0][:6];cnt.clear()\n        for kk,zz in D.races.items():\n            if kk[0][:6]<cm:\n                for x in zz:\n                    if x['進入'].isdigit():\n                        c=cnt.setdefault((kk[1],int(x['進入'])),[0,0]);c[0]+=1;c[1]+=x['着']=='01'\n        setm(k)\n",1)
exec(compile(src,'b','exec'))
