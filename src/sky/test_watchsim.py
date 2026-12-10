"""実機観測の境界時刻を注入し、描画された空の画素を照合する。"""
import argparse
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--lite", action="store_true")
lite = parser.parse_args().lite
output = root / "build" / ("sky-lite" if lite else "sky")
face = output / "_lua/sky"
sim = next((root / "build").glob("watchsim-*/build/cmake/sim_server"))
cases = [(15, 27, "day"), (15, 28, "evening"), (16, 58, "night")]
with tempfile.TemporaryDirectory() as folder:
    commands = []
    for key, value in (("SunRiseHour", 6), ("SunRiseMinute", 39), ("SunSetHour", 16), ("SunSetMinute", 28)):
        commands.append(f"INJECT_INT weatherCurrent{key} {value}")
    for hour, minute, band in cases:
        script = Path(folder) / (band + ".lua")
        script.write_text(f"os.date = function() return {{hour={hour}, min={minute}}} end")
        commands.extend([f"DOFILE {script}", f"INJECT_INT timeMinute {minute}", "TICK 50", "FRAME"])
    result = subprocess.run([sim, face, str(face) + "/", "0"], check=True, capture_output=True,
                            input=("\n".join(commands + ["QUIT"]) + "\n").encode())
frames = result.stdout.split(b"FRAME 440960\n")[1:]
assert len(frames) == len(cases)
for (_, _, band), frame in zip(cases, frames):
    actual = Image.frombytes("RGBA", (212, 520), frame[:440960])
    if lite:
        expected = Image.open(output / (band + ".bin.png")).convert("RGBA")
    else:
        expected = Image.frombytes("RGBA", (212, 520), (face / (band + ".bin")).read_bytes()[4:], "raw", "BGRA")
    region = (30, 55, 180, 140)
    assert actual.crop(region).tobytes() == expected.crop(region).tobytes(), band
    print(band, "OK")
