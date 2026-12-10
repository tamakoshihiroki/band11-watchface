"""実機確認済みの Solar に、昼背景を1個だけ同梱し、任意で描画する。"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILD = ROOT / "build"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draw", action="store_true")
    draw = parser.parse_args().draw
    base = (BUILD / "steps/solar/band11steps-solar.face").read_bytes()
    image = (BUILD / "sky-lite/_lua/sky/day.bin").read_bytes()
    assert len(image) == 4 + 64 + 106 * 520
    assert struct.unpack_from("<I", image)[0] == 9 | (212 << 10) | (520 << 21)
    count, table = struct.unpack_from("<II", base, 0xd8)
    assert base[40:49] == b"836419273" and count == 1 and table == 0x110
    kind, flags, offset, length = struct.unpack_from("<IIII", base, table)
    preview, = struct.unpack_from("<I", base, 0x20)
    assert offset + length <= preview and preview == struct.unpack_from("<I", base, 0xac)[0]

    # 2件目の索引を挿入し、後続の位置を16バイトずらす。
    insert = table + 16
    data = bytearray(base[:insert]) + bytes(16) + base[insert:preview]
    data[40:49] = b"836419276" if draw else b"836419275"
    original_length = length
    if draw:
        code = offset + 20 + base[offset + 3]
        source = base[code:offset + length]
        anchor = b"local function font(size)"
        assert source.count(anchor) == 1
        source = source.replace(anchor, (
            b'local sky = lvgl.Image(root, {x = 0, y = 0})\n'
            b'sky:clear_flag(lvgl.FLAG.CLICKABLE)\n'
            b'sky:set {src = SCRIPT_PATH .. "day.bin"}\n'
        ) + anchor)
        data[code + 16:] = source
        data[offset + 16:offset + 19] = len(source).to_bytes(3, "little")
        length = code - offset + len(source)
        data.extend(bytes(-len(data) % 4))
    struct.pack_into("<I", data, 0xd8, 2)
    for field in (0xe4, 0xec, 0xf4, 0xfc, 0x108):
        assert struct.unpack_from("<I", base, field)[0] == insert
        struct.pack_into("<I", data, field, insert + 16)
    struct.pack_into("<IIII", data, table, kind, flags, offset + 16, length)
    name = b"_lua/band11steps/day.bin"
    resource = len(image).to_bytes(3, "little") + bytes([len(name)]) + bytes(16) + name + image
    struct.pack_into("<IIII", data, insert, kind + 1, 0, len(data), len(resource))
    data.extend(resource)
    data.extend(bytes(-len(data) % 4))
    new_preview = len(data)
    for field in (0x20, 0xac):
        struct.pack_into("<I", data, field, new_preview)
    data.extend(base[preview:])

    # Lua の格納名・本文、画面要素、一覧画像を元ファイルとバイト単位で照合する。
    if not draw:
        assert data[insert + 16:offset + 16 + length] == base[insert:offset + original_length]
    assert data[new_preview:] == base[preview:]
    _, _, start, size = struct.unpack_from("<IIII", data, insert)
    assert data[start:start + size] == resource
    dest = BUILD / "solar-probe/band11-solar-one-image.face"
    if draw:
        dest = dest.with_name("band11-solar-draw.face")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    print(dest, len(data))


if __name__ == "__main__":
    main()
