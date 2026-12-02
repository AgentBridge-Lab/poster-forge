#!/bin/bash
# 사용: bin/render.sh posters/<이름>   → out/<이름>.png (2배 해상도), out/<이름>_preview.png (높이 1400), out/<이름>.pdf (벡터)
# 원본 비교: bin/render.sh posters/<이름> refs/good/<파일>  → out/<이름>_compare.png 추가
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; DIR="$ROOT/${1%/}"; NAME="$(basename "$DIR")"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="$ROOT/out/.chrome-profile-$NAME"; mkdir -p "$ROOT/out"
COMMON=(--headless=new --disable-gpu --no-first-run --user-data-dir="$PROFILE" --allow-file-access-from-files --hide-scrollbars)
"$CHROME" "${COMMON[@]}" --window-size=1414,2000 --force-device-scale-factor=2 --virtual-time-budget=3000 \
  --screenshot="$ROOT/out/$NAME.png" "file://$DIR/poster.html" 2>/dev/null
"$CHROME" "${COMMON[@]}" --no-pdf-header-footer --virtual-time-budget=3000 \
  --print-to-pdf="$ROOT/out/$NAME.pdf" "file://$DIR/poster.html" 2>/dev/null
python3 -c "
from PIL import Image; import sys
im=Image.open(sys.argv[1]).convert('RGB'); im.resize((int(im.width*1400/im.height),1400)).save(sys.argv[2])" "$ROOT/out/$NAME.png" "$ROOT/out/${NAME}_preview.png"
if [ -n "${2:-}" ]; then
python3 - "$ROOT/$2" "$ROOT/out/$NAME.png" "$ROOT/out/${NAME}_compare.png" <<'E'
import sys
from PIL import Image
a,b=[Image.open(p).convert('RGB') for p in sys.argv[1:3]]
H=1500; a=a.resize((int(a.width*H/a.height),H)); b=b.resize((int(b.width*H/b.height),H))
s=Image.new('RGB',(a.width+b.width+20,H),'#888'); s.paste(a,(0,0)); s.paste(b,(a.width+20,0)); s.save(sys.argv[3])
E
fi
ls -la "$ROOT/out" | grep "$NAME"
