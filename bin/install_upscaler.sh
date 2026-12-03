#!/bin/bash
# AI 확대 엔진(Real-ESRGAN ncnn-vulkan, BSD-3-Clause)을 tools/realesrgan/ 에 내려받는다. 저장소에는 올라가지 않는다(.gitignore).
# 사용: bin/install_upscaler.sh   (약 52MB. 인쇄용 확대가 필요할 때만 한 번 실행)
# 출처: https://github.com/xinntao/Real-ESRGAN/releases/tag/v0.2.5.0
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; DIR="$ROOT/tools/realesrgan"; ZIP="$ROOT/tools/realesrgan-macos.zip"
URL="https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesrgan-ncnn-vulkan-20220424-macos.zip"
mkdir -p "$DIR"; curl -fL --retry 3 -o "$ZIP" "$URL"
unzip -oq "$ZIP" -d "$DIR"; rm "$ZIP"; chmod +x "$DIR/realesrgan-ncnn-vulkan"
xattr -dr com.apple.quarantine "$DIR" 2>/dev/null || true
"$DIR/realesrgan-ncnn-vulkan" -h 2>&1 | head -3 || true
ls "$DIR/models" | head; echo "설치 위치: $DIR"
