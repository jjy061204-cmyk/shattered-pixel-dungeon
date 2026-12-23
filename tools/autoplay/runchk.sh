# 작업 폴더의 코드를 점검 가지로 복사해 돌림: runchk.sh "정규식"
set -e
S=/home/claude/shattered-pixel-dungeon; W=/home/claude/inv_wt; cd $W
git fetch -q origin check-inverted; git reset -q --soft origin/check-inverted 2>/dev/null || true
rm -rf ap; rsync -a --delete $S/core/src/ core/src/ 2>/dev/null || { rm -rf core/src; cp -r $S/core/src core/src; }
echo -n "$1" > ap_only.txt
git add -A; git commit -qm "뒤집힌 던전 자동 전투 점검 (임시)"; git push -q origin HEAD:check-inverted; git rev-parse --short=9 HEAD
