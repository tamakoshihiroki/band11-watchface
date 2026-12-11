"""Switch the process locale without reloading the packaged watch face."""
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root / "src/tools"))
from build_faceb_aod import lua_files

package = Path(sys.argv[1]) if len(sys.argv) > 1 else root / "build/face-b-auto/band11-face-b-auto.face"
sim = next((root / "build").glob("watchsim-*/build/cmake/sim_server"))
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    for name, payload in lua_files(package.read_bytes()).items():
        filename = "main.lua" if name.endswith(".lua") else Path(name).name
        (folder / filename).write_bytes(payload)
    commands = []
    locales = ["ja_JP", "en_US", "zh_CN", "zh_TW", "ja_JP"]
    for minute, locale in enumerate(locales):
        fixture = folder / f"locale{minute}.lua"
        fixture.write_text(
            f'os.setlocale=function() return "{locale}" end\n'
            'os.date=function() return {year=2026,month=12,day=10,wday=5,hour=16,min=23} end'
        )
        commands.extend([f"DOFILE {fixture}", f"INJECT_INT timeMinute {minute}", "TICK 80", "FRAME"])
    result = subprocess.run([sim, folder, tmp + "/", "0"], check=True, capture_output=True,
                            input=("\n".join(commands + ["QUIT"]) + "\n").encode())
    frames = [Image.frombytes("RGBA", (212, 520), chunk[:440960]) for chunk in
              result.stdout.split(b"FRAME 440960\n")[1:]]
    assert len(frames) == len(locales)
    for box in [(142, 355, 212, 378), (25, 142, 202, 173)]:
        labels = [frame.crop(box).tobytes() for frame in frames]
        assert len(set(labels)) == 4 and labels[0] == labels[-1], box
    print("曜日・歩数の4言語切り替え OK")
