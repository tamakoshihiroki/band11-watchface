"""通常面とAODの天気・気温を同じ位置に置く。
python3 src/tools/build_weather418.py /path/to/maker build/aod417/band11-health-sky.face
"""
import re
import struct
import sys
from pathlib import Path
import pymupdf
from PIL import Image, ImageDraw, ImageFont
from build_faceb_aod import ROOT, lua_files
from faceb_native_aod import records
from faceb_languages import LABELS

ICON_X, TEMP_RIGHT = 24, 123
PREFIX = "_lua/band11steps/"
MAIN = PREFIX + "band11steps.lua"


def snow(size):
    # 6本の枝の先を分岐。外周には縁取りと縮小時の余白を確保。
    arms = ''.join(f'<path transform="rotate({angle} 17 17)" '
                   'd="M17 17V2.5 M12.8 5.7L17 10L21.2 5.7"/>'
                   for angle in range(0, 360, 60))
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="34" height="34" '
           'viewBox="0 0 34 34" fill="none" stroke="white" stroke-width="2.25" '
           'stroke-linecap="round" stroke-linejoin="round">'+arms+'</svg>')
    with pymupdf.open(stream=svg.encode(),filetype="svg") as doc:
        pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(8,8),alpha=True)
    return Image.frombytes("RGBA",(pix.width,pix.height),pix.samples).getchannel("A").resize(
        (size,size),Image.Resampling.LANCZOS)


def replace_mask(files, name, mask):
    key = PREFIX + name + ".bin"
    old = files[key]
    assert old[4:1028] == b"".join(bytes((255,255,255,a)) for a in range(256))
    header = 10 | mask.width << 10 | mask.height << 21
    files[key] = struct.pack("<I",header) + old[4:1028] + mask.tobytes()


def fit_labels(files, lua):
    # 通常面の右端に収まらない天気名だけを再描画する。
    assets, widths = lua.splitlines()[1:3]
    for lang, index, size in [('ja',2,17),('en',1,16),('en',2,14),('en',5,17)]:
        field = ('wclear','wpartly','wovercast','wrain','wsnow','wthunder')[index]
        tag = '["'+lang+'"]={'
        key = '["'+field+'"]='
        name = field if lang=="ja" else re.search(re.escape(key)+r'"(l\d+)"',assets.split(tag)[1])[1]
        title = LABELS[lang]["weather"][index]
        face = "notojp/FaceB.ttf" if lang=="ja" else "outfit/Outfit.ttf"
        font = ImageFont.truetype(str(ROOT/"assets/type"/face),size*4)
        font.set_variation_by_axes([700])
        w = round(font.getlength(title)/4)+1
        mask = Image.new("L",(w*4,120))
        ImageDraw.Draw(mask).text((w*2,58),title,anchor="mm",font=font,fill=255)
        width = min(w,52)
        replace_mask(files,name,mask.resize((width,30),Image.Resampling.LANCZOS))
        part = widths.split(tag)[1].split('}')[0]
        updated,n = re.subn(re.escape(key)+r'\d+',key+str(width),part)
        assert n==1
        widths = widths.replace(tag+part,tag+updated)
    assert max(map(int,re.findall(r'\["w[a-z]+"\]=(\d+)',widths)))<=52
    return lua.replace(lua.splitlines()[2],widths,1)


def build(maker, source):
    sys.path.insert(0, str(maker if (maker/"watchface_tool").is_dir() else maker/"watchface-tool"))
    from watchface_tool import facebin
    raw=source.read_bytes()
    original=facebin.unpack_face(raw)
    files=lua_files(raw)
    assert original["face_id"]=="836419417" and original["recs"]==records(facebin, files, language_free=True)
    replace_mask(files,"smallSnow",snow(34))
    replace_mask(files,"iSnow",snow(40))
    lua=fit_labels(files,files[MAIN].decode())
    start=lua.index('    if widths["w"..name]<=73 then')
    end=lua.index('    ring("ring"',start)
    lua=lua[:start]+f'''    local digits=chars("tempdigit",tostring(v.temp or "--"))
    weather_icon(icon and "small"..icon,{ICON_X},57)
    temperature(digits,{TEMP_RIGHT}-27*#digits/2,48,0)
    celsius("celsius",{TEMP_RIGHT+3},52)
    weather_name("w"..name,152,58)
'''+lua[end:]
    files[MAIN]=lua.encode()
    recs=records(facebin,files,language_free=True,weather_layout=(ICON_X,TEMP_RIGHT))
    result=facebin.pack_face(sorted(files.items()),original["preview_bgra"],"Sky Weather 418",
        "836419418",recs,has_aod=True,sentinel_idx=sorted(files).index(MAIN))
    check=facebin.unpack_face(result)
    assert check["face_id"]=="836419418" and check["has_aod"] and check["recs"]==recs
    assert lua_files(result)==files
    out=ROOT/"build/weather418"
    out.mkdir(parents=True,exist_ok=True)
    (out/"band11-health-sky.face").write_bytes(result)
    print(len(result))


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]))
