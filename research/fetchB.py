# 公式の番組表(1日1ファイル)を2026年分取得。2.5秒に1件。再開可能
import os,json,time,subprocess
W='/tmp/claude-0/s/269124381309/scratchpad/exp/';os.makedirs(W+'B',exist_ok=True);bad=0
for d in sorted({k[0] for k in json.load(open(W+'list4.json'))}):
    p=W+f'B/b{d[2:]}.lzh'
    if os.path.exists(p):continue
    subprocess.run(['curl','-sS','-f','-m','30','-o',p,f'https://www1.mbrace.or.jp/od2/B/{d[:6]}/b{d[2:]}.lzh']);bad=0 if os.path.exists(p) else bad+1
    if bad>=8:break
    time.sleep(2.5)
print('番組表',len(os.listdir(W+'B')),'失敗',bad)
