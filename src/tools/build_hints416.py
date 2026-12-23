"""中国語の上下のひとことを20px・600で再生成する。
python3 src/tools/build_hints416.py /path/to/maker build/edges415/band11-edges-415.face
"""
import re
import sys
from pathlib import Path
from build_faceb_aod import ROOT, lua_files
from faceb_assets import chinese_hint_mask, hint_labels


def build(maker, source):
    sys.path.insert(0, str(maker / "watchface-tool"))
    from watchface_tool import facebin

    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419415" and base["has_aod"]
    files = lua_files(raw)
    prefix = "_lua/band11steps/"
    main = prefix + "band11steps.lua"
    lua = files[main].decode()
    assets, widths = lua.splitlines()[1:3]
    changed = set()
    for lang in ("zh-Hans", "zh-Hant"):
        tag = '["' + lang + '"]={'
        names = assets.split(tag)[1].split("}")[0]
        before = widths.split(tag)[1].split("}")[0]
        after = before
        for key, title, rgb in hint_labels(lang):
            field = '["' + key + '"]='
            name = re.search(re.escape(field) + r'"(l[0-9]+)"', names)[1]
            assert assets.count('"' + name + '"') == 1
            path = prefix + name + ".bin"
            old = files[path]
            mask = chinese_hint_mask(lang, title)
            w, h = mask.size
            assert w <= 169 and h == 29 and w == 20*len(title)+1
            palette = b"".join(bytes((*rgb[::-1], a)) for a in range(256))
            assert old[4:1028] == palette
            files[path] = (10 | w << 10 | h << 21).to_bytes(4, "little") + palette + mask.tobytes()
            prior = field + str(22*len(title))
            assert after.count(prior) == 1
            after = after.replace(prior, field + str(w))
            changed.add(path)
        widths = widths.replace(tag + before, tag + after)
    assert len(changed) == 14
    files[main] = lua.replace(lua.splitlines()[2], widths, 1).encode()
    entries = sorted(files.items())
    result = facebin.pack_face(entries, base["preview_bgra"], "Sky Hints 416", "836419416",
                               base["recs"], has_aod=True, sentinel_idx=sorted(files).index(main))
    check = facebin.unpack_face(result)
    assert check["face_id"] == "836419416" and check["has_aod"]
    assert check["recs"] == base["recs"] and lua_files(result) == files
    assert {k for k,v in lua_files(raw).items() if files[k] != v} == changed | {main}
    out = ROOT/"build/hints416/band11-health-sky.face"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(result)
    print(out, len(result))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
