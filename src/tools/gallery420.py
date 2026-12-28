"""420版の通常画面をWatchSimで、AODを配布ファイルの画像部品から描画する。"""
import sys
from pathlib import Path
from build_aod417 import preview
from gallery417 import ROOT, gallery, locales, lua_files, render, taps_by_case


def generate(maker):
    sys.path.insert(0, str(maker if (maker/"watchface_tool").is_dir() else maker/"watchface-tool"))
    from watchface_tool import facebin
    raw = (ROOT/"build/moon420/band11-health-sky.face").read_bytes()
    face = facebin.unpack_face(raw)
    assert face["face_id"] == "836419420" and face["has_aod"]
    files = lua_files(raw)
    dest = ROOT/"docs/band11-gallery"/face["face_id"]
    samples = gallery()
    for language, locale in locales.items():
        out = dest/language
        out.mkdir(parents=True, exist_ok=True)
        for name, case in samples.items():
            render(files, case, locale, taps_by_case.get(name, ())).save(out/(name+".png"))
        print(locale, len(samples), flush=True)
    for name in ("rain", "spring", "full"):
        month, day, hour, minute, weather, temp = samples[name][1:7]
        preview(face["recs"], hour, minute, month, day, weather, temp).save(dest/f"aod-{name}.png")


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
