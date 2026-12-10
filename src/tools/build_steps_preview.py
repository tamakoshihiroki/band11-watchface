"""実機で確認した歩数版から、一覧画像だけを比較する独立 ID の文字盤を作る。"""
import argparse
from dataclasses import replace
from itertools import groupby
from pathlib import Path
import struct

from PIL import Image

from build_phase0 import FACES, inspect

BASE_HASH = "8ff375bb2fb27df1fb8ced167a97c551cc369b3b62cc30816c05078a15685824"
CONTROL = replace(FACES["steps"], face_id="836419259")


def indexed_preview(image):
    # STEPS の元画像は不透明なグレースケール。各画素の輝度をそのままパレット番号に使う。
    gray = image.convert("L")
    if image.size != (212, 520) or gray.convert("RGBA").tobytes() != image.convert("RGBA").tobytes():
        raise ValueError("不透明な 212×520 グレースケール画像が必要です")
    palette = b"".join(bytes((i, i, i, 255)) for i in range(256))
    raw = palette + gray.tobytes()
    encoded = bytearray()
    # V2 の反復パケット。1パケットの長さは 1～127 バイト。
    for value, group in groupby(raw):
        length = sum(1 for _ in group)
        while length:
            count = min(length, 127)
            encoded.extend((count, value))
            length -= count
    payload = struct.pack("<II", 0x5AA521E0, len(raw) << 4 | 1) + encoded
    return struct.pack("<IHHI", 0x410, *image.size, len(payload)) + payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    base = args.base.read_bytes()
    report = inspect(base, FACES["steps"])
    if report["sha256"] != BASE_HASH:
        raise ValueError("初回実機試験と同じ歩数版を指定してください")
    start = report["preview_offset"]
    if start + 12 + struct.unpack_from("<I", base, start + 8)[0] != len(base):
        raise ValueError("プレビューが末尾にありません")
    with Image.open(CONTROL.source / "preview.png") as image:
        data = bytearray(base[:start]) + indexed_preview(image)
    data[40:58] = CONTROL.face_id.encode().ljust(18, b"\0")
    result = inspect(data, CONTROL)
    if args.output.resolve() == args.base.resolve():
        raise ValueError("元ファイルとは別の出力先を指定してください")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(data)
    print(result)


if __name__ == "__main__":
    main()
