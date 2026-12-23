"""414版の3・5・10・11月の季節素材を透明な余白の分だけ画面端へ寄せる。
python3 src/tools/build_edges415.py /path/to/maker build/yuzu414/band11-yuzu-414.face
"""
import sys
from pathlib import Path
from build_faceb_aod import ROOT, lua_files


def build(maker, source):
    sys.path.insert(0, str(maker / "watchface-tool"))
    from watchface_tool import facebin

    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419414" and base["has_aod"]
    original = lua_files(raw)
    files = original.copy()
    prefix = "_lua/band11steps/"

    main = prefix + "band11steps.lua"
    lua = original[main].decode()
    changed = {main}
    # 月、元の幅と高さ、左端・右端の透明な列数。倍率と縦位置は維持する。
    for month, width, height, left, right in (
        (3, 88, 45, 1, 0), (5, 92, 46, 0, 1),
        (10, 100, 50, 1, 0), (11, 92, 46, 2, 0),
    ):
        visible = width - left - right
        for tone in ("day", "evening", "night", "partly", "overcast", "rain", "snow"):
            key = f"{prefix}fl{tone}{month}.bin"
            tile = files[key]
            assert int.from_bytes(tile[:4], "little") == 10 | (width << 10) | (height << 21)
            assert len(tile) == 1028 + width * height
            rows = [tile[j:j+width] for j in range(1028, len(tile), width)]
            assert all(tile[7 + 4*i] == 0 for row in rows for i in row[:left]+row[width-right:])
            packed = [row[left:width-right] for row in rows]
            edge = 0 if left else -1
            assert sum(tile[7 + 4*row[edge]] >= 200 for row in packed) >= 5
            header = 10 | (visible << 10) | (height << 21)
            files[key] = header.to_bytes(4, "little") + tile[4:1028] + b"".join(packed)
            changed.add(key)
    # 藤は右寄せなので短くした行幅に合わせて開始位置も1px右へ。
    assert lua.count("{120,270}") == 1
    files[main] = lua.replace("{120,270}", "{121,270}").encode()
    entries = sorted(files.items())
    idx = sorted(files).index(prefix + "band11steps.lua")
    data = facebin.pack_face(entries, base["preview_bgra"], "Sky Edges 415", "836419415",
                             base["recs"], has_aod=True, sentinel_idx=idx)
    result = facebin.unpack_face(data)
    assert result["face_id"] == "836419415" and result["has_aod"]
    assert result["recs"] == base["recs"] and result["files"] == entries
    assert lua_files(data) == files
    assert {k for k in files if original[k] != files[k]} == changed
    out = ROOT / "build/edges415/band11-edges-415.face"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(out, len(data))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
