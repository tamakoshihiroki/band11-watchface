"""一覧画像を確認済みの歩数版を使い、ルートの CLICKABLE だけを外す比較版を生成する。"""
import argparse
from dataclasses import replace
from pathlib import Path
import struct

from build_phase0 import FACES, ROOT, inspect

BASE = replace(FACES["steps"], face_id="836419259")
TEST = replace(BASE, face_id="836419260")
BASE_SHA256 = "3b5621c0591f4126c08e1af76363c21bbbc2325f4f30ba1f3db9a1e3cf43e64a"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("touch", "pages", "goals", "health", "vitality", "exercise", "sleep", "weather", "sleep-time", "forecast", "forecast-compare", "solar", "forecast-sync"), default="touch")
    variant = parser.parse_args().variant
    folder = ROOT / "build/steps"
    data = (folder / "indexed/band11steps-indexed.face").read_bytes()
    report = inspect(data, BASE)
    if report["sha256"] != BASE_SHA256:
        raise ValueError("実機確認済みの一覧画像比較版と入力が異なります")

    source = (BASE.source / "app/lua/main.lua").read_bytes()
    anchor = b"local label = root:Label"
    assert source.count(anchor) == 1
    revised = source.replace(anchor, b"root:clear_flag(lvgl.FLAG.CLICKABLE)\n" + anchor)
    target = TEST
    source_ids = {"pages": "836419261", "goals": "836419262", "health": "836419263", "solar": "836419273", "forecast-sync": "836419297"}
    if variant in source_ids:
        target = replace(BASE, face_id=source_ids[variant])
        revised = (ROOT / "src" / variant / "app/lua/main.lua").read_bytes()
    extra_ids = {"vitality": "836419264", "exercise": "836419265", "sleep": "836419266", "weather": "836419267", "sleep-time": "836419268", "forecast": "836419269", "forecast-compare": "836419270"}
    if variant in extra_ids:
        target = replace(BASE, face_id=extra_ids[variant])
        health = (ROOT / "src/health/app/lua/main.lua").read_bytes()
        first = b'    { name = "STEPS", key = "healthStepCount" },\n'
        if health.count(first) != 1:
            raise ValueError("歩数ページの挿入位置を特定できません")
        groups = {
            "vitality": ("vitality",),
            "exercise": ("exercise", "vitality"),
            "weather": ("weather",),
            "sleep-time": ("sleep-time",),
            "forecast-compare": ("forecast-compare",),
            "forecast": ("forecast", "sleep-time", "weather"),
            "sleep": ("sleep", "exercise", "vitality"),
        }
        extra = b"".join((ROOT / "src" / group / "pages.lua.inc").read_bytes()
                         for group in groups[variant])
        revised = health.replace(first, first + extra)
    app = report["entries"][1]
    start = app["offset"]
    end = start + app["size"]
    code = end - len(source)
    preview = report["preview_offset"]
    assert data[code:end] == source
    assert int.from_bytes(data[start:start + 3], "little") == len(source)
    assert data[end:preview] == bytes((-end) % 4)
    result = bytearray(data[:code]) + revised
    result.extend(bytes((-len(result)) % 4))
    new_preview = len(result)
    result.extend(data[preview:])
    # 同じ画像を指すパッケージヘッダーと単一画面ヘッダーの両方を更新する。
    for field in (0x20, 0xAC):
        assert struct.unpack_from("<I", data, field)[0] == preview
        struct.pack_into("<I", result, field, new_preview)
    table, = struct.unpack_from("<I", data, 0xDC)
    assert struct.unpack_from("<II", data, table + 8) == (start, app["size"])
    struct.pack_into("<I", result, table + 12, code - start + len(revised))
    result[start:start + 3] = len(revised).to_bytes(3, "little")
    result[40:58] = target.face_id.encode().ljust(18, b"\0")
    verified = inspect(result, target, source=revised)
    assert result[new_preview:] == data[preview:]
    dest = folder / variant
    dest.mkdir(exist_ok=True)
    (dest / "main.lua").write_bytes(revised)
    (dest / f"band11steps-{variant}.face").write_bytes(result)
    print(verified)


if __name__ == "__main__":
    main()
