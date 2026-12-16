"""410版の月齢画像だけを白い月に差し替える。
python3 src/tools/build_moon411.py /path/to/maker build/awards410/band11-awards-410.face
"""
import sys
import tempfile
from pathlib import Path
from build_faceb_aod import ROOT, lua_files
from moon_preview import moon
from season_assets import save


def build(maker, source):
    sys.path.insert(0, str(maker / "watchface-tool"))
    from watchface_tool import facebin

    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419410" and base["has_aod"]
    original = lua_files(raw)
    files = original.copy()
    prefix = "_lua/band11steps/"
    keys = [f"{prefix}luna{i}.bin" for i in range(30)]
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "moon.bin"
        for i, key in enumerate(keys):
            save(path, moon(i, warm=False))
            tile = path.read_bytes()
            assert tile[:4] == original[key][:4] and len(tile) == len(original[key])
            files[key] = tile
    assert len({files[k] for k in keys}) == 30
    entries = sorted(files.items())
    idx = sorted(files).index(prefix + "band11steps.lua")
    data = facebin.pack_face(entries, base["preview_bgra"], "Sky Moon 411", "836419411",
                             base["recs"], has_aod=True, sentinel_idx=idx)
    result = facebin.unpack_face(data)
    assert result["face_id"] == "836419411" and result["has_aod"]
    assert result["recs"] == base["recs"] and result["files"] == entries
    assert lua_files(data) == files
    assert {k for k in files if original[k] != files[k]} == set(keys)
    out = ROOT / "build/moon411/band11-moon-411.face"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(out, len(data))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
