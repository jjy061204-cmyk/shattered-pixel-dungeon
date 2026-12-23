R=jjy061204-cmyk/shattered-pixel-dungeon; W=/home/claude/inv_wt; cd $W; H=$(git rev-parse --short=9 HEAD)
for i in $(seq 1 19); do r=$(gh run list -R $R -b check-inverted -L 4 --json headSha,status,conclusion,databaseId -q ".[] | select(.headSha|startswith(\"$H\")) | \"\(.status) \(.conclusion) \(.databaseId)\"" | head -1); case "$r" in completed*) break;; esac; sleep 30; done; echo "$r"
git fetch -q origin check-inverted; rm -rf /tmp/ap; mkdir /tmp/ap; git archive origin/check-inverted ap | tar x -C /tmp/ap 2>/dev/null; ls /tmp/ap/ap | head -60
