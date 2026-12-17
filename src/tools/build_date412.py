"""411版の通常画面で月日と曜日をまとめて中央に表示する。
python3 src/tools/build_date412.py /path/to/maker build/moon411/band11-moon-411.face
"""
import sys
from pathlib import Path
from build_faceb_aod import ROOT, lua_files


def build(maker, source):
    sys.path.insert(0, str(maker / "watchface-tool"))
    from watchface_tool import facebin

    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419411" and base["has_aod"]
    original = lua_files(raw)
    files = original.copy()
    prefix = "_lua/band11steps/"

    main = prefix + "band11steps.lua"
    lua = original[main].decode()
    logic = (ROOT / "src/logic/date412.lua").read_text()
    old = 'picture()("d47",60,150)'
    assert lua.count(old) == 1
    lua = lua.replace(old, "local slash=picture()\nlocal date_positions=(function()\n" + logic + "\nend)()")
    old = """    month_text(chars("d",string.format("%02d",t.month)),45,150,0)
    day_text(chars("d",string.format("%02d",t.day)),87,150,0)
    weekday("wd"..t.wday,106,150)"""
    assert lua.count(old) == 1
    files[main] = lua.replace(old, """    local month=chars("d",string.format("%02d",t.month))
    local day=chars("d",string.format("%02d",t.day))
    local wd="wd"..t.wday
    local mx,sx,dx,wx=date_positions(active_language,parts_width(month),widths.d47,parts_width(day),widths[wd])
    month_text(month,mx,150,0)
    slash("d47",sx,150)
    day_text(day,dx,150,0)
    weekday(wd,wx,150)""").encode()
    entries = sorted(files.items())
    idx = sorted(files).index(prefix + "band11steps.lua")
    data = facebin.pack_face(entries, base["preview_bgra"], "Sky Date 412", "836419412",
                             base["recs"], has_aod=True, sentinel_idx=idx)
    result = facebin.unpack_face(data)
    assert result["face_id"] == "836419412" and result["has_aod"]
    assert result["recs"] == base["recs"] and result["files"] == entries
    assert lua_files(data) == files
    assert {k for k in files if original[k] != files[k]} == {main}
    out = ROOT / "build/date412/band11-date-412.face"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(data)
    print(out, len(data))


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
