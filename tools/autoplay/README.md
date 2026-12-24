# 자동 전투 점검 (AutoPlay)
실제 게임(desktop)을 GitHub Actions의 가상 화면(xvfb + Mesa)에서 띄워, 봇이 '뒤집힌 던전' 보스 층·후반 층·지옥 층·결말까지 직접 싸우고 기록(log.txt)과 화면(png)을 남김.
- 가지: `check-inverted` (master와 따로, APK를 만들지 않음). 작업 폴더 `/home/claude/inv_wt`에 `git worktree add`로 꺼내고,
  AutoPlay.java.txt → `desktop/src/main/java/com/shatteredpixel/shatteredpixeldungeon/AutoPlay.java`, desktop_build.gradle → `desktop/build.gradle`, workflow.yml → `.github/workflows/build.yml`
- `runchk.sh "정규식"` 지금 작업 폴더의 core를 그 가지에 올려 돌림 (이름 예: p06_dwarfking, p16_tenguS(강한 보스 도전), p25_gifts, p01_halls, p25_ending) → `wait.sh`가 기다렸다가 /tmp/ap/ap 에 결과를 받음
- 영웅은 체력 9000으로 매 턴 채우고 받은 피해만 셈. 레벨이 오르는 순간의 8900 안팎은 최대 체력이 다시 계산된 것(피해 아님)
- `p03_overlap`: 큰 소환수를 묘비·벽·풀 앞과 나란히 세워 앞뒤가 맞는지, 영웅 앞을 비켜서는지, 계약의 인장 장착·지시·벗기·예전 저장 옮기기 (혼자 돌려야 소환사로 시작함)
- `p03_rose`: 메마른 장미 +9 유령 → 꽃잎으로 +10 모험가의 영혼, 대기·이동·공격·보호막·설명 창·저장·사라짐·엔딩 화면 (혼자 돌릴 것)
- `p03_book`: 소환수 창·개발자 상자 — 화면을 휴대폰 크기(세로 675x1500 = 135x300칸, 가로 2000x900 = 400x180칸)로 놓고 진짜 터치 이벤트로 눌러 봄(배우기·빈 칸·넘기기·들여보내기·고유기·막대 끌기). 소환수 84종 x 2(레벨 1·28)의 창을 만들어 글자가 칸·단추·창을 넘는지 셈(`FIT`, 한/영), 유물마다 고른 강화와 실제 수치·저장 뒤 확인. 혼자 돌릴 것. **새 창을 만들면 여기 `fits`로 재어 볼 것**
- `p03_gear`: 유령 퀘스트 보상 → 장미의 유령에게 돌려주기 → 모험의 기록·여정의 발걸음 (수치·막힌 동작·저장·창 화면)
- `p03_summon00`~`09`: 소환수 84종을 아홉씩 세워 두고 멈춰 섰을 때 어떤 동작이 나오는지 셈 (runWhileStill이 비어 있어야 함) + 고유 대기 화면
