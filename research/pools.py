# 券種ごとの市場とモデルの予想の誤差(logloss)。当たった組の払戻から市場の確率を 0.75/オッズ と見なす(全組のオッズは不要)。複勝・拡連複は当たりが複数なので対象外
b=open('/tmp/claude-0/s/269124381309/scratchpad/exp/bt.py').read().split("print('払戻の欠け'")[0]
import sys
if len(sys.argv)<2:sys.argv=['x','cur']
exec(b)
g=np.random.default_rng(0);_,day=np.unique(date,return_inverse=True);nd=day.max()+1;BT=g.integers(0,nd,(1000,nd))
import itertools
print('手法',sys.argv[1],'券種 | R | 市場の誤差 | モデルの誤差 | 差(マイナス=モデルが正確) 95%幅 | 2:1で混ぜた参考 | 当たり組のうち モデル確率×オッズ>=1.2 の割合%')
for k,nm,cs in K[:1]+K[2:4]+K[5:]:
    X=R[k];w=X.argmax(1);a=np.arange(N);o=X[a,w]/100;p=A[k][a,w];ok=(X>0).sum(1)==1;q=np.minimum(.75/np.maximum(o,1e-9),.97)
    lm=-np.log(q[ok]);lp=-np.log(np.maximum(p[ok],1e-9));d=lp-lm;s=np.bincount(day[ok],d,nd);c=np.bincount(day[ok],minlength=nd);z=s[BT].sum(1)/c[BT].sum(1)
    print(f"{nm} | {ok.sum()} | {lm.mean():.3f} | {lp.mean():.3f} | {d.mean():+.3f}({np.percentile(z,2.5):+.3f}〜{np.percentile(z,97.5):+.3f}) | | {100*(p[ok]*o[ok]>=1.2).mean():.1f}")
