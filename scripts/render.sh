#!/usr/bin/env bash
# 카드뉴스 페이지를 카드별 PNG(1080x1350)로 저장합니다. (GitHub Actions / Linux용)
# 사용법: bash scripts/render.sh <issue-id> [<issue-id> ...]
#   예: bash scripts/render.sh 2026-w49
set -euo pipefail

CHROME="${CHROME:-$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)}"
if [ -z "$CHROME" ]; then echo "Chrome/Chromium을 찾을 수 없습니다." >&2; exit 1; fi

for id in "$@"; do
  dir="site/issues/$id"
  html="$(pwd)/$dir/index.html"
  [ -f "$html" ] || { echo "없음: $html" >&2; exit 1; }
  count=$(grep -oE '<section class="card[ "]' "$html" | wc -l)
  echo "$id: 카드 ${count}장"
  rm -f "$dir"/card_*.png
  for i in $(seq 1 "$count"); do
    out="$dir/$(printf 'card_%02d.png' "$i")"
    "$CHROME" --headless=new --no-sandbox --disable-gpu --hide-scrollbars \
      --force-device-scale-factor=1 --window-size=1080,1350 \
      --virtual-time-budget=8000 --screenshot="$out" "file://$html#c$i" >/dev/null 2>&1
    [ -f "$out" ] && echo "  saved $out" || { echo "  FAILED card $i" >&2; exit 1; }
  done
done
