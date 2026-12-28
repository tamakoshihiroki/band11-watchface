"""418版の晴天の日中背景を差し替える。引数は watchface_tool の親ディレクトリ。"""
import io
import subprocess
import sys
from pathlib import Path
from PIL import Image
from build_faceb_aod import ROOT, lua_files

PREFIX = "_lua/band11steps/"
MAIN = PREFIX + "band11steps.lua"


def daytime(header):
    # 比率を維持して中央を切り出す。健康指標の後ろだけ明度を落とす。
    stream = subprocess.check_output([
        "magick", str(ROOT/"assets/faceb/clearday419.png"),
        "-resize", "212x520^", "-gravity", "center", "-extent", "212x520",
        "-modulate", "106,98,96",
        "(", "-size", "212x520", "gradient:white-#153358",
        "-function", "Polynomial", "2.1,-0.22", "-clamp", ")",
        "-compose", "Multiply", "-composite", "-alpha", "off",
        "-depth", "8", "-write", "mpr:base", "-crop", "1x520+80+0", "+repage", "-resize", "1x196!",
        "(", "mpr:base", "+dither", "-colors", "52", "-unique-colors", "-rotate", "90", ")",
        "-append", "-write", "mpr:palette", "+delete", "mpr:base",
        "+dither", "-remap", "mpr:palette", "-type", "Palette", "PNG:-"])
    with Image.open(io.BytesIO(stream)) as im:
        assert im.size == (212,520) and im.mode == "P"
        pal = bytes(im.getpalette()).ljust(768, b'\0')
        bgra = b''.join(bytes([b,g,r,255]) for r,g,b in zip(pal[::3],pal[1::3],pal[2::3]))
        return header + bgra + im.tobytes()


def build(maker):
    sys.path.insert(0, str(maker if (maker/"watchface_tool").is_dir() else maker/"watchface-tool"))
    from watchface_tool import facebin
    raw = (ROOT/"build/weather418/band11-health-sky.face").read_bytes()
    base = facebin.unpack_face(raw)
    assert base["face_id"] == "836419418"
    files = lua_files(raw)
    key = PREFIX+"clearday.bin"
    sky = daytime(files[key][:4])
    assert len(sky) == len(files[key])
    files[key] = sky
    old = b'if skyname=="clearevening" then'
    assert files[MAIN].count(old) == 1
    files[MAIN] = files[MAIN].replace(old, b'if skyname=="clearevening" or skyname=="clearday" then')
    result = facebin.pack_face(sorted(files.items()), base["preview_bgra"], "Sunny Sky 419",
        "836419419", base["recs"], has_aod=True, sentinel_idx=sorted(files).index(MAIN))
    check = facebin.unpack_face(result)
    assert check["face_id"] == "836419419" and check["has_aod"]
    assert check["recs"] == base["recs"] and lua_files(result) == files
    out = ROOT/"build/sky419"
    out.mkdir(parents=True, exist_ok=True)
    (out/"band11-health-sky.face").write_bytes(result)
    print(len(result))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
