#!/usr/bin/env bash
# 가상 안드로이드에서: 옛 키 앱 → 새 키 앱으로 덮어 설치, 저장이 남는지, 가짜 APK가 거부되는지, 게임이 켜지는지
P=com.jjy.mirrorpixeldungeon; API=$1; R=out; mkdir -p $R; L=$R/log.txt; : > $L
say(){ echo "$*" | tee -a $L; }
ins(){ r=$(timeout 300 adb install -r "$1" 2>&1 | grep -v "^$" | tr '\n' ' '); case "$r" in *Success*) say "  설치 $1 : 됨";; *) say "  설치 $1 : 거부 — $(echo "$r" | cut -c1-330)";; esac; }
mark(){ adb shell "run-as $P /system/bin/sh -c 'mkdir -p files; echo $1 > files/marker'"; }
look(){ say "  저장 표시: $(adb shell "run-as $P /system/bin/cat files/marker" 2>&1 | tr -d '\r' | cut -c1-80) / 파일 $(adb shell "run-as $P /system/bin/ls files shared_prefs" 2>/dev/null | tr -d '\r' | tr '\n' ' ' | cut -c1-200)"; say "  서명: $(adb shell dumpsys package $P | grep -i "signatures\|signing" | head -3 | tr -d '\r' | tr '\n' ' ' | cut -c1-260)"; }
run(){ adb logcat -c; adb shell monkey -p $P -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep ${2:-45}; adb exec-out screencap -p > $R/$1.png; say "  켜짐 $1: pid=$(adb shell pidof $P | tr -d '\r') 앞=$(adb shell dumpsys activity activities | grep -m1 -i "ResumedActivity" | tr -d '\r' | cut -c1-120)"; adb logcat -d -s AndroidRuntime:E DEBUG:F | tail -40 > $R/$1.crash.txt; }
say "API $API $(adb shell getprop ro.build.version.release | tr -d '\r') $(adb shell wm size | tr -d '\r')"
say "1) 지금 깔린 것(옛 키) → 최신 빌드(move) → 공유판(share)"
ins old.apk; run old 40; mark one; look
ins move.apk; look; run moved 25
ins move2.apk; look
ins share.apk; look
ins move.apk; look
say "2) 새 키로 넘어간 뒤 옛 키로 만든 가짜"
ins old.apk; ins evil.apk; ins fake.apk; look
say "3) 처음부터 공유판을 받은 사람"
adb uninstall $P >/dev/null; ins share.apk; run fresh 45; mark two; look
ins share2.apk; look
ins old.apk; ins evil.apk; ins fake.apk; look
adb shell settings put secure immersive_mode_confirmations confirmed; run play0 30
shot(){ sleep ${2:-4}; adb exec-out screencap -p > $R/$1.png; }
adb shell input tap 540 1945; shot play1 8; adb shell input tap 540 1500; shot play2 6
adb shell dumpsys activity activities | grep -m1 -i "ResumedActivity" | cut -c1-140 | tee -a $L; adb logcat -d -s AndroidRuntime:E DEBUG:F | tail -40 > $R/play.crash.txt
say "4) 옛 키 → 공유판을 바로"
adb uninstall $P >/dev/null; ins old.apk; ins share.apk; ins evil.apk
