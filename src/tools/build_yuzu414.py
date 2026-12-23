"""413版の12月の柚子を右に7px移動し、枝を画面の端まで表示する。
python3 src/tools/build_yuzu414.py /path/to/maker build/sky413/band11-sky-413.face
"""
import sys
from pathlib import Path
from build_faceb_aod import ROOT, lua_files


def build(maker, source):
    sys.path.insert(0, str(maker / "watchface-tool"))
    from watchface_tool import facebin

    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419413" and base["has_aod"]
    original = lua_files(raw)
    files = original.copy()
    prefix = "_lua/band11steps/"

    main = prefix + "band11steps.lua"
    lua = original[main].decode()
    # 右端の列が枝の中を通ることを全7種類で確認する。
    x = 115
    changed = {main}
    for tone in ("day", "evening", "night", "partly", "overcast", "rain", "snow"):
        key = f"{prefix}fl{tone}12.bin"
        tile = files[key]
        assert len(tile) == 1028 + 104 * 52
        column = tile[1028 + 211 - x::104]
        assert sum(tile[7 + 4 * i] >= 200 for i in column[16:22]) >= 3
        # 画面外の列を転送しないよう、LVGLの行幅を可視領域に合わせる。
        width = 212 - x
        header = int.from_bytes(tile[:4], "little")
        assert header == 10 | (104 << 10) | (52 << 21)
        header = 10 | (width << 10) | (52 << 21)
        rows = b"".join(tile[j:j+width] for j in range(1028, len(tile), 104))
        files[key] = header.to_bytes(4, "little") + tile[4:1028] + rows
        changed.add(key)
    old = "{108,267}}"
    assert lua.count(old) == 1
    files[main] = lua.replace(old, "{%d,267}}" % x).encode()
    entries = sorted(files.items())
    idx = sorted(files).index(prefix + "band11steps.lua")
    data = facebin.pack_face(entries, base["preview_bgra"], "Sky Yuzu 414", "836419414",
                             base["recs"], has_aod=True, sentinel_idx=idx)
    result = facebin.unpack_face(data)
    assert result["face_id"] == "836419414" and result["has_aod"]
    assert result["recs"] == base["recs"] and result["files"] == entries
    assert lua_files(data) == files
    assert {k for k in files if original[k] != files[k]} == changed
    out = ROOT / "build/yuzu414/band11-yuzu-414.face"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(out, len(data))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
