# waitfz.sh [결과폴더] : check-fuzz 마지막 실행이 끝나길 기다려 결과를 받음 (한 번에 최대 9분 반)
rm -rf ${1:-/tmp/fz}/ap; R=jjy061204-cmyk/shattered-pixel-dungeon; W=/home/claude/inv_fz; O=${1:-/tmp/fz}; SHA=$(git -C $W rev-parse HEAD)
for i in $(seq 1 27); do s=$(gh run list -R $R -b check-fuzz -L 5 --json headSha,status,databaseId -q ".[]|select(.headSha==\"$SHA\")|.status+\" \"+(.databaseId|tostring)"); case "$s" in completed*) break;; esac; sleep 20; done
echo "$s"; case "$s" in completed*) ;; *) gh run view -R $R ${s##* } --json jobs -q '.jobs[]|.name+" "+.status+" "+(.conclusion//"")' | awk '{print $(NF-1)" "$NF}' | sort | uniq -c; exit 0;; esac
cd $W; git fetch -q origin check-fuzz; rm -rf $O; mkdir -p $O; git archive origin/check-fuzz ap 2>/dev/null | tar x -C $O; ls $O/ap | wc -l; gh run view -R $R ${s##* } --json jobs -q '.jobs[]|select(.conclusion!="success")|.name+" "+(.conclusion//"")'
