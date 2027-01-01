# 取得済みの締切時オッズ(1レース1JSON)を1つのCSV.gzにまとめる
import sys,glob,os,json,csv,gzip,itertools
P=['-'.join(map(str,t)) for t in itertools.permutations(range(1,7),3)];n=0
with gzip.open(sys.argv[2],'wt',encoding='utf-8',newline='') as f:
    w=csv.writer(f);w.writerow(['日付','場','R']+P)
    for p in sorted(glob.glob(sys.argv[1]+'/*.json')):
        o=json.load(open(p));w.writerow(os.path.basename(p)[:-5].split('_')+[o.get(k,'') for k in P]);n+=1
print(n,'レース')
