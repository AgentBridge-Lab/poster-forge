#!/bin/bash
# 사용: bin/genart.sh <assets 폴더> "<영문 이미지 설명>"   → <폴더>/art.png  (codex 이미지 생성, 입력 대기 방지를 위해 stdin 차단)
set -uo pipefail
DIR="$1"; DESC="$2"; ROOT="$(cd "$(dirname "$0")/.." && pwd)"; mkdir -p "$DIR" "$ROOT/logs"
cd "$DIR" && codex exec --skip-git-repo-check --ephemeral -s workspace-write -C "$DIR" "Use your built-in image generation tool to generate ONE image and save it as art.png in the current directory. Do not write any other files and do not draw it with code. Image description: $DESC Strictly no text, no letters, no numbers, no logos, no watermark, no border. After saving, reply with only the file name and its pixel dimensions." < /dev/null > "$ROOT/logs/codex_$(basename "$(dirname "$DIR")").log" 2>&1
[ -f "$DIR/art.png" ] && echo "OK $(basename "$(dirname "$DIR")")" || echo "FAIL $(basename "$(dirname "$DIR")")"
