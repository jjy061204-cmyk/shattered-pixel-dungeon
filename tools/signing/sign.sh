#!/usr/bin/env bash
# APK에 새 서명을 붙임:  MIRROR_KEY=... tools/signing/sign.sh 들어갈.apk 나올.apk share|move
#   share : 새 키로만 서명 (공유판 — 처음 받는 사람들)
#   move  : 안드로이드 9부터는 '옛 키 → 새 키' 증명을 함께 붙여, 옛 키로 깔린 앱 위에 그대로 덮어 설치됨 (개발용 최신 빌드)
# 새 키(MIRROR_KEY)는 PKCS#8 열쇠를 base64 한 줄로 적은 것. GitHub의 비밀 값에만 있고 저장소에는 없음.
set -euo pipefail
IN=$1; OUT=$2; MODE=$3
HERE=$(cd "$(dirname "$0")" && pwd); CERT=${MIRROR_CERT:-$HERE/cert.pem}; OLD=$HERE/old.keystore
SIGNER=${APKSIGNER:-$(ls "$ANDROID_HOME"/build-tools/*/apksigner | sort -V | tail -1)}
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
printf %s "${MIRROR_KEY:?MIRROR_KEY 비밀 값이 없음}" | tr -d '[:space:]' | base64 -d > "$T/new.pk8"
# 붙여 넣다 빠지거나 다른 열쇠를 넣었으면 여기서 멈춤
cmp -s <(openssl pkey -inform DER -in "$T/new.pk8" -pubout) <(openssl x509 -in "$CERT" -noout -pubkey) || { echo "::error::MIRROR_KEY가 cert.pem과 맞지 않음"; exit 1; }
export OLD_PASS=mirrorpd   # 옛 키는 2026-12-30까지 공개되어 있던 것이라 비밀이 아님
case $MODE in
  share) "$SIGNER" sign --key "$T/new.pk8" --cert "$CERT" --out "$OUT" "$IN" ;;
  move)
    "$SIGNER" rotate --out "$T/lineage" \
      --old-signer --ks "$OLD" --ks-pass env:OLD_PASS --set-installed-data true --set-shared-uid false --set-permission true --set-rollback false --set-auth false \
      --new-signer --key "$T/new.pk8" --cert "$CERT"
    "$SIGNER" sign --lineage "$T/lineage" --rotation-min-sdk-version 28 \
      --ks "$OLD" --ks-pass env:OLD_PASS --next-signer --key "$T/new.pk8" --cert "$CERT" --out "$OUT" "$IN" ;;
  *) echo "share 또는 move"; exit 2 ;;
esac
rm -f "$OUT.idsig"
"$SIGNER" verify "$OUT"
# 안드로이드 9 이상에서 보이는 서명이 새 키인지 확인
WANT=$(openssl x509 -in "$CERT" -outform DER | sha256sum | cut -d' ' -f1)
GOT=$("$SIGNER" verify --min-sdk-version 33 --print-certs "$OUT"); echo "$GOT"
case "$GOT" in *"$WANT"*) ;; *) echo "::error::새 키로 서명되지 않음"; exit 1 ;; esac
