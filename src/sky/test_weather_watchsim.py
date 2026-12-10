"""生成した文字盤から画像と Lua を取り出し、天気と時間帯の組み合わせを照合する。"""
import struct
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageChops

root = Path(__file__).resolve().parents[2]
out = root / "build/solar-weather"
assets = root / "assets/bg_layers/device"
data = (out / "band11-solar-weather.face").read_bytes()
sim = next((root / "build").glob("watchsim-*/build/cmake/sim_server"))
weather = [(0, None), (1, "partly"), (2, "overcast"), (3, "rain"), (4, "thunder"),
           (6, "snow"), (18, "fog"), (99, None)]
cases = []
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    count, table = struct.unpack_from("<II", data, 0xd8)
    for i in range(count):
        _, _, start, size = struct.unpack_from("<IIII", data, table + 16*i)
        block = data[start:start+size]
        offset = 20 + block[3]
        name = Path(block[20:offset].decode()).name
        (folder / ("main.lua" if name.endswith(".lua") else name)).write_bytes(block[offset:])
    commands = []
    for hour, band, tint in [(12, "day", None), (17, "evening", "dusk"), (21, "night", "night")]:
        script = folder / (band + ".lua")
        script.write_text(f"os.date=function() return {{hour={hour},min=0}} end")
        commands.extend([f"DOFILE {script}", "INJECT_INT timeMinute 0"])
        for code, layer in weather:
            commands.extend([f"INJECT_INT weatherCurrentWeather {code}", "TICK 50", "FRAME"])
            cases.append((band, layer, tint))
    result = subprocess.run([sim, folder, tmp + "/", "0"], check=True, capture_output=True,
                            input=("\n".join(commands + ["QUIT"]) + "\n").encode())
frames = result.stdout.split(b"FRAME 440960\n")[1:]
assert len(frames) == len(cases)
for (band, layer, tint), frame in zip(cases, frames):
    expected = Image.open(out / (band + ".bin.png")).convert("RGBA")
    if layer:
        expected.alpha_composite(Image.open(assets / f"wx_{layer}.png").convert("RGBA"))
    if tint:
        expected.alpha_composite(Image.open(assets / f"tint_{tint}.png").convert("RGBA"))
    actual = Image.frombytes("RGBA", expected.size, frame[:440960])
    for box in [(0, 0, 212, 180), (0, 310, 212, 520)]:
        diff = ImageChops.difference(expected.crop(box).convert("RGB"), actual.crop(box).convert("RGB"))
        assert max(high for _, high in diff.getextrema()) <= 4, (band, layer, diff.getextrema())
print(f"{len(cases)}画面の背景が一致")
