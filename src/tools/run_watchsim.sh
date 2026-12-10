#!/usr/bin/env bash
set -euo pipefail

project=$(cd "$(dirname "$0")/../.." && pwd)
source_dir="$project/../WatchSim"
revision=a13a0b8662bd46aaed96b200bab2d6c7663fdf30
work="$project/build/watchsim-$revision"
case "${1:-phase0}" in
    phase0|steps|pages|goals|health) face="$project/src/${1:-phase0}/app/lua" ;;
    vitality|exercise|sleep)
        python3 "$project/src/tools/build_steps_touch.py" --variant "$1"
        face="$project/build/steps/$1"
        ;;
    *) echo '使い方: run_watchsim.sh [phase0|steps|pages|goals|health|vitality|exercise|sleep]' >&2; exit 2 ;;
esac

# 元のチェックアウトを保ったまま、確認した版を Band 11 用に設定する。
mkdir -p "$work"
git -C "$source_dir" archive "$revision" | tar -xf - -C "$work"
cd "$work"
sed -i.bak -e 's/^#define SIM_HOR_RES 336$/#define SIM_HOR_RES 212/' \
    -e 's/^#define SIM_VER_RES 480$/#define SIM_VER_RES 520/' core/sim_display.h
sed -i.bak -e 's/^FRAME_W = 336$/FRAME_W = 212/' \
    -e 's/^FRAME_H = 480$/FRAME_H = 520/' web/sim_client.py

# ブラウザーの表示枠も実機寸法に合わせる。
python3 - "$project/src/tools/watchsim_preview.css" <<'PYCSS'
from pathlib import Path
import sys

page = Path("web/index.html")
html = page.read_text()
css = Path(sys.argv[1]).read_text()
page.write_text(html.replace("</style>", css + "</style>", 1))
PYCSS

bash tools/fetch_deps.sh
cmake -S . -B build/cmake -DCMAKE_POLICY_VERSION_MINIMUM=3.5
cmake --build build/cmake --target sim_server --parallel 4
if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import aiohttp, PIL, numpy' 2>/dev/null; then
    .venv/bin/python -m pip install aiohttp pillow numpy
fi

echo 'ブラウザーで http://127.0.0.1:8137/ を開いてください。終了は Control+C です。'
exec .venv/bin/python web/server.py --host 127.0.0.1 --port 8137 --face-dir "$face"
