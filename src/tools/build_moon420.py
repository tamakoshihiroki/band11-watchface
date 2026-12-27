"""419版を元に晴天時のAODを時間帯で切り替える実機確認版。"""
import sys
from pathlib import Path
from build_aod417 import ROOT, lua_files, preview
from faceb_native_aod import records
from build_weather418 import ICON_X, TEMP_RIGHT, MAIN


def build(maker):
    sys.path.insert(0, str(maker if (maker/"watchface_tool").is_dir() else maker/"watchface-tool"))
    from watchface_tool import facebin
    raw = (ROOT/"build/sky419/band11-health-sky.face").read_bytes()
    base = facebin.unpack_face(raw)
    files = lua_files(raw)
    options = dict(language_free=True, weather_layout=(ICON_X, TEMP_RIGHT))
    assert base["face_id"] == "836419419" and base["recs"] == records(facebin, files, **options)
    recs = records(facebin, files, night_clear=True, **options)
    result = facebin.pack_face(sorted(files.items()), base["preview_bgra"], "Sky Moon 420",
        "836419420", recs, has_aod=True, sentinel_idx=sorted(files).index(MAIN))
    check = facebin.unpack_face(result)
    assert check["face_id"] == "836419420" and check["has_aod"]
    assert check["recs"] == recs and lua_files(result) == files
    out = ROOT/"build/moon420"
    out.mkdir(parents=True, exist_ok=True)
    for h, m in [(0,0),(5,59),(6,0),(18,59),(19,0),(21,38),(23,59)]:
        for w in (0,1,2,3,4,6,7,13,18,19,20,21,26,29,59,99):
            args = dict(hour=h, minute=m, weather=w, temp=12)
            old = preview(base["recs"], **args)
            new = preview(check["recs"], **args)
            if w == 0 and (h < 6 or h >= 19):
                box = (ICON_X, 57, ICON_X+34, 91)
                assert new.crop(box).getbbox() and new.crop(box).tobytes() != old.crop(box).tobytes()
                old.paste(new.crop(box), box)
            assert new.tobytes() == old.tobytes(), (h,m,w)
            if (w == 0 and h in (18,19,21)) or (h == 21 and w == 3):
                new.save(out/f"aod-{h}-{w}.png")
    (out/"band11-health-sky.face").write_bytes(result)
    print(len(result))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
