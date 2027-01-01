#!/bin/bash
# 記録して作業ブランチに保存する
cd "$(dirname "$0")/.." || exit 1
B=claude/magical-maxwell-ezxn2j
[ "$(git branch --show-current)" = "$B" ] || { echo "ブランチが違います"; exit 1; }
python3 research/live_rec.py "$@" || exit 1
[ -n "$(git status --porcelain research/live)" ] || { echo "記録なし"; exit 0; }
git add research/live && git commit -qm "締切直前の単勝・複勝オッズの記録 $(TZ=Asia/Tokyo date '+%F %H:%M')" -m "Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01EdxqDCqy18QRZwV8VF6ZaY" -- research/live || exit 1
git push -q origin $B || { git pull -q --no-rebase --no-edit origin $B && git push -q origin $B; } && echo push済み
