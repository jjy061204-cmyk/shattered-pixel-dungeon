# runfz.sh : 지금 폴더의 core·SPD-classes·봇을 check-fuzz 가지에 올려 돌림 (일 목록은 /tmp/fz_jobs.json)
set -e
S=/home/claude/shattered-pixel-dungeon; W=/home/claude/inv_fz; cd $W
git fetch -q origin; git reset -q --soft origin/check-fuzz 2>/dev/null || true
rm -rf core/src SPD-classes/src; mkdir -p core SPD-classes; cp -r $S/core/src core/src; cp -r $S/SPD-classes/src SPD-classes/src   # 지운 파일이 남지 않게 통째로
python3 $S/tools/autoplay/lockprobe.py $W
D=desktop/src/main/java/com/shatteredpixel/shatteredpixeldungeon; cp $S/tools/autoplay/AutoPlay.java.txt $D/AutoPlay.java; cp $S/tools/autoplay/Fuzz.java.txt $D/Fuzz.java; cp $S/tools/autoplay/Mix.java.txt $D/Mix.java; cp $S/tools/autoplay/More.java.txt $D/More.java
P=core/src/main/java; (cd $S/$P; find . -name "*.java" | sort) > /tmp/fz_a; (cd /home/claude/orig/$P; find . -name "*.java" | sort) > /tmp/fz_b; comm -23 /tmp/fz_a /tmp/fz_b | sed "s|^\./||; s|/|.|g; s|\.java$||" > fz_mods.txt; wc -l < fz_mods.txt
cp $S/tools/autoplay/desktop_build.gradle desktop/build.gradle; cp $S/tools/autoplay/workflow_fuzz.yml .github/workflows/build.yml
python3 -c "import json;print(json.dumps(json.load(open('/tmp/fz_jobs.json')),ensure_ascii=False,separators=(',',':')))" > fz_jobs.json
git rm -rq --cached --ignore-unmatch ap; rm -rf ap; git add -A core SPD-classes desktop .github fz_jobs.json fz_mods.txt; git commit -qm "버그 찾기 봇 (임시)" --allow-empty; git push -q origin HEAD:check-fuzz; git rev-parse --short=9 HEAD
