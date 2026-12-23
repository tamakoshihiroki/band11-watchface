"""FaceB の SVG・書体を実機用画像に変換し、Lua に配置用の幅を渡す。"""
import re
import struct
import tempfile
from pathlib import Path

from faceb_languages import FONTS, LABELS, REMAINING

import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]


def weather_tiles():
    names = ("day", "dusk", "partly", "overcast", "rain", "thunder", "snow", "fog")
    tiles = {}
    for name in ("night", "thunder", "rain", "partly"):
        with Image.open(ROOT / "assets/faceb" / f"{name}.png") as source:
            mode = "RGBA" if name == "partly" else "RGB"
            tiles[name] = ImageOps.fit(source.convert(mode), (212, 520), method=Image.Resampling.LANCZOS)
    with Image.open(ROOT / "assets/faceb/weather-atlas.png") as atlas:
        for i, name in enumerate(names):
            if name in tiles:
                continue
            row, col = divmod(i, 4)
            # 境界の隣の画像が縮小時に混ざるのを防ぐ。
            box = (round(col*atlas.width/4)+2, row*atlas.height//2+2,
                   round((col+1)*atlas.width/4)-2, (row+1)*atlas.height//2-2)
            tile = ImageOps.fit(atlas.crop(box).convert("RGB"), (212,520),
                                method=Image.Resampling.LANCZOS)
            tiles[name] = tile
    return tiles


def hint_labels(lang):
    names = ("rainhint", "cold", "hot", "bed", "relax", "sleep", "uv")
    colors = ("8fd3ff", "b9d4ff", "ffb46e", "c9adff", "ffb46e", "c9adff", "ffc46e")
    for name, title, color in zip(names, LABELS[lang]["hints"], colors, strict=True):
        yield name, title, tuple(bytes.fromhex(color))


def chinese_hint_mask(lang, title):
    # 散歩の提案と同じ20px・600・高さ29px。簡体字と繁体字はそれぞれの書体を使う。
    font = ImageFont.truetype(str(ROOT/"assets/type"/FONTS[lang]/"FaceB.ttf"), 20*4)
    font.set_variation_by_axes([600])
    assert all(bytes(font.getmask(c)) != bytes(font.getmask(chr(65535))) for c in title)
    w = round(font.getlength(title)/4) + 1
    mask = Image.new("L", (w*4, 116))
    ImageDraw.Draw(mask).text((2*w, 54), title, font=font, anchor="mm", fill=255)
    return mask.resize((w, 29), Image.Resampling.LANCZOS)


def generate(folder, lang="ja"):
    labels = LABELS[lang]
    cjk = lang!="en"
    template = (ROOT / "design/canvas/FaceB.dc.html").read_text()
    names = []
    widths = {}
    def save(name, mask, rgb=(255,255,255), opacity=255):
        w,h = mask.size
        widths[name] = w
        # 輪郭の透明度を丸めず、その画像で使う値をそのまま保存する。
        palette=b"".join(bytes((*rgb[::-1],round(i*opacity/255))) for i in range(256))
        (folder/(name+".bin")).write_bytes(struct.pack("<I",10|(w<<10)|(h<<21))+palette+mask.tobytes())
        names.append(name+".bin")

    def text(name, string, px, height, weight, japanese=False, color=(255,255,255), max_width=None):
        file = "notojp/FaceB.ttf" if japanese else "outfit/Outfit.ttf"
        if japanese and lang.startswith("zh"):
            file = FONTS[lang]+"/FaceB.ttf"
        font = ImageFont.truetype(str(ROOT/"assets/type"/file),px*4)
        font.set_variation_by_axes([weight])
        asc,desc = font.getmetrics()
        width=max(1,round(font.getlength(string)/4))
        mask=Image.new("L",(width*4,height*4))
        ImageDraw.Draw(mask).text((0,(height*4-asc-desc)//2+asc),string,font=font,fill=255,anchor="ls")
        if max_width is not None:
            width = min(width, max_width)
        mask=mask.resize((width,height),Image.Resampling.LANCZOS)
        if name == "c58":
            # 数字のインク領域は y=16..74、コロンは y=38..74。
            centered = Image.new("L", mask.size)
            centered.paste(mask, (0, -11))
            mask = centered
        if name.startswith("tempdigit"):
            cell = Image.new("L", (27, 55))
            if string == "-":
                mask = mask.resize((10,55),Image.Resampling.LANCZOS)
                cell.paste(mask,(17,0))
            else:
                cell.paste(mask, ((27-width)//2, 0))
            mask = cell
        save(name,mask,color)

    for prefix,px,h,weight,chars in [('c',83,88,450,'0123456789:'),('t',60,65,500,'0123456789−°-'),('u',36,46,550,'0123456789−°-'),
            ('d',26,32,650,'0123456789/'),('h',33,40,600,'0123456789-'),('s',54,62,600,'0123456789-'),('m',37,46,550,'0123456789'),('n',28,36,550,'0123456789'),('q',23,30,550,'0123456789')]:
        for ch in chars:
            text(prefix+str(ord(ch)),ch,px,h,weight,prefix=='d')
    for ch in '0123456789-':
        text('tempdigit'+str(ord(ch)),ch,40,55,550)
    text('celsius','°C',21,26,550)
    for ch in '0123456789,-':
        text('step'+str(ord(ch)),ch,25,32,600)
        # 歩数欄はカンマ込みで72px。5桁は高さを保ち、幅の広い数字だけ詰める。
        text('narrowstep'+str(ord(ch)),ch,25,32,600,max_width=13)
        text('smallstep'+str(ord(ch)),ch,20,32,600,max_width=11)
    for ch in '0123456789-':
        text('b'+str(ord(ch)),ch,22,26,600)
    for i,day in enumerate(labels["days"],1):
        text('wd'+str(i),day,26,32,650,cjk)
    for name,title in zip(("clear","partly","overcast","rain","snow","thunder","fog","unknown"),labels["weather"]):
        size = 24 if cjk else 19
        if lang == "ja" and name == "overcast":
            size = 20  # 右上の丸みを避けて3文字を収める。
        text('w'+name,title,size,30,700,cjk)
    text('steps',labels["steps"],23 if cjk else 20,28,500,cjk)
    text('bpm','bpm',18,23,400,True)
    for i,(s,col) in enumerate(zip(labels["stress"],['aaaaaa','c9adff','ffe07a','ffb46e','ff9a9a'])):
        text('str'+str(i),s,22,29,700,cjk,tuple(bytes.fromhex(col)))
    for name, title, color in hint_labels(lang):
        if lang in ("zh-Hans", "zh-Hant"):
            save(name, chinese_hint_mask(lang, title), color)
        else:
            text(name, title, 22 if cjk else 19, 29, 700, cjk, color)
    for key, title in zip(("leftprefix","leftunit"), REMAINING[lang]):
        text(key,title,20,29,650,cjk,(143,211,255))
    for digit in "0123456789":
        text("left"+str(ord(digit)),digit,22,29,650,False,(143,211,255))
    icons=dict(re.findall(r'value="{{icon(\w+)}}"[^>]*>\s*(<svg.*?</svg>)',template,re.S))
    for svg in re.findall(r'<svg[^>]+>.*?</svg>',template,re.S):
        if 'fill="#ff8f8f"' in svg: icons['heart']=svg
        elif 'stroke="#8fd3ff"' in svg: icons['foot']=svg
    battery = Image.new("L", (56*4, 28*4))
    pen = ImageDraw.Draw(battery)
    pen.rounded_rectangle((2, 2, 202, 109), radius=19, outline=255, width=8)
    pen.rounded_rectangle((207, 36, 222, 75), radius=5, fill=255)
    save("ibat", battery.resize((56,28),Image.Resampling.LANCZOS), opacity=215)
    for name,svg in icons.items():
        svg=svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ',1)
        with pymupdf.open(stream=svg.encode(),filetype='svg') as doc:
            pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(4,4),alpha=True)
        mask=Image.frombytes('RGBA',(pix.width,pix.height),pix.samples).getchannel('A')
        w=int(re.search('width="(\\d+)"',svg)[1])
        match=re.search(r'stroke="#([0-9a-fA-F]{6})"',svg)
        if name in ("Cloud","CloudSun","CloudMoon","Rain","Snow","Thunder","Haze","Sun","Moon"):
            save("small"+name,mask.resize((w,w),Image.Resampling.LANCZOS).resize((34,34),Image.Resampling.LANCZOS))
        save('i'+name,mask.resize((w,w),Image.Resampling.LANCZOS),tuple(bytes.fromhex(match[1])) if match else (255,255,255))
    # 原画の暗幕。全面を一枚のパレット画像として描画する。
    stops=[(0,0,0,0,26),(.13,4,6,10,102),(.24,4,6,10,40),(.38,4,6,10,98),(.5,4,6,10,85),(.7,4,6,10,107),(1,4,6,10,179)]
    colors=[]; indices=[]
    for y in range(520):
        pos=y/519
        lo,hi=next((a,b) for a,b in zip(stops,stops[1:]) if a[0]<=pos<=b[0])
        t=(pos-lo[0])/(hi[0]-lo[0])
        color=bytes(round(lo[k]+(hi[k]-lo[k])*t) for k in (3,2,1,4))
        if color not in colors: colors.append(color)
        indices.extend([colors.index(color)]*212)
    (folder/'scrim.bin').write_bytes(struct.pack('<I',10|(212<<10)|(520<<21))+b''.join(colors).ljust(1024,b'\0')+bytes(indices))
    names.append('scrim.bin')
    return names,'local widths={'+','.join(f'["{k}"]={v}' for k,v in widths.items())+'}\n'

def generate_multilingual(folder):
    files, sizes = generate(folder, "ja")
    labels = [name for name in files if name.startswith(("wd","wclear","wpartly","wovercast","wrain","wsnow","wthunder","wfog","wunknown","str"))
              or name[:-4] in ("leftprefix","leftunit","steps","rainhint","cold","hot","bed","relax","sleep","uv")]
    tables = []
    aliases = []
    identical = {(folder/name).read_bytes(): name[:-4] for name in labels}
    for lang in LABELS:
        with tempfile.TemporaryDirectory() as tmp:
            source = folder if lang == "ja" else Path(tmp)
            if lang != "ja":
                generate(source, lang)
            widths = []
            translated = []
            for name in labels:
                data = (source/name).read_bytes()
                width = (struct.unpack_from("<I",data)[0] >> 10) & 2047
                widths.append(f'["{name[:-4]}"]={width}')
                if lang != "ja":
                    target = identical.get(data)
                    if target is None:
                        target = f"l{len(identical)}"
                        identical[data] = target
                        (folder/(target+".bin")).write_bytes(data)
                        files.append(target+".bin")
                    translated.append(f'["{name[:-4]}"]="{target}"')
            aliases.append('["'+lang+'"]={'+",".join(translated)+'}')
            tables.append('["'+lang+'"]={'+','.join(widths)+'}')
    return files, sizes+"local language_assets={"+",".join(aliases)+"}\nlocal language_widths={"+",".join(tables)+"}\n"
