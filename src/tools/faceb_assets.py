"""FaceB の SVG・書体を実機用画像に変換し、Lua に配置用の幅を渡す。"""
import re
import struct
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[2]


def weather_tiles():
    names = ("day", "dusk", "partly", "overcast", "rain", "thunder", "snow", "fog")
    tiles = {}
    with Image.open(ROOT / "assets/faceb/weather-atlas.png") as atlas:
        for i, name in enumerate(names):
            row, col = divmod(i, 4)
            # 境界の隣の画像が縮小時に混ざるのを防ぐ。
            box = (round(col*atlas.width/4)+2, row*atlas.height//2+2,
                   round((col+1)*atlas.width/4)-2, (row+1)*atlas.height//2-2)
            tile = ImageOps.fit(atlas.crop(box).convert("RGB"), (212,520),
                                method=Image.Resampling.LANCZOS)
            if name == "partly":
                # 青空の部分だけ透明にし、時間帯別の空を雲の切れ間に見せる。
                alpha = [max(0, min(255, (105-(blue-red))*5))
                         for red, green, blue in tile.getdata()]
                tile.putalpha(Image.frombytes("L", tile.size, bytes(alpha)))
            tiles[name] = tile
    return tiles


def generate(folder):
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

    def text(name, string, px, height, weight, japanese=False, color=(255,255,255)):
        file = "notojp/FaceB.ttf" if japanese else "outfit/Outfit.ttf"
        font = ImageFont.truetype(str(ROOT/"assets/type"/file),px*4)
        font.set_variation_by_axes([weight])
        asc,desc = font.getmetrics()
        width=max(1,round(font.getlength(string)/4))
        mask=Image.new("L",(width*4,height*4))
        ImageDraw.Draw(mask).text((0,(height*4-asc-desc)//2+asc),string,font=font,fill=255,anchor="ls")
        save(name,mask.resize((width,height),Image.Resampling.LANCZOS),color)

    for prefix,px,h,weight,chars in [('c',83,88,450,'0123456789:'),('t',60,65,500,'0123456789−°-'),('u',36,46,550,'0123456789−°-'),
            ('d',26,32,650,'0123456789/'),('h',33,40,600,'0123456789-'),('s',54,62,600,'0123456789-'),('m',37,46,550,'0123456789'),('n',28,36,550,'0123456789'),('q',23,30,550,'0123456789')]:
        for ch in chars:
            text(prefix+str(ord(ch)),ch,px,h,weight,prefix=='d')
    for level,color in enumerate([(196,245,214),(255,228,163),(255,184,184)]):
        for ch in '0123456789%-':
            text('b'+str(level)+str(ord(ch)),ch,27,33,600,color=color)
    for i,day in enumerate('日月火水木金土',1):
        text('wd'+str(i),day+'曜日',26,32,650,True)
    for name,title in [('clear','晴れ'),('partly','曇り'),('overcast','くもり'),('rain','雨'),('snow','雪'),('thunder','雷雨'),('fog','霧'),('unknown','--')]:
        text('w'+name,title,24,30,700,True)
    text('steps','歩数',23,28,500,True)
    text('bpm','bpm',18,23,400,True)
    for i,(s,col) in enumerate(zip(['--','リラックス','ふつう','やや緊張','ストレス高'],['aaaaaa','c9adff','ffe07a','ffb46e','ff9a9a'])):
        text('str'+str(i),s,22,29,700,True,tuple(bytes.fromhex(col)))
    for name,s,col in [('rainhint','傘を持って','8fd3ff'),('cold','明日は冷える','b9d4ff'),('bed','寝る準備','c9adff'),('relax','深呼吸しよう','ffb46e'),('sleep','早めに寝よう','c9adff'),('uv','日焼け止めを','ffc46e')]:
        text(name,s,22,29,700,True,tuple(bytes.fromhex(col)))
    icons=dict(re.findall(r'value="{{icon(\w+)}}"[^>]*>\s*(<svg.*?</svg>)',template,re.S))
    for svg in re.findall(r'<svg[^>]+>.*?</svg>',template,re.S):
        if 'fill="#ff8f8f"' in svg: icons['heart']=svg
        elif 'stroke="#8fd3ff"' in svg: icons['foot']=svg
    # 横長の外枠・突出した端子・充電セルをそれぞれ実寸で描く。
    battery = Image.new("L", (34*4, 19*4))
    pen = ImageDraw.Draw(battery)
    pen.rounded_rectangle((2, 4, 116, 71), radius=13, outline=255, width=10)
    pen.rounded_rectangle((119, 23, 134, 52), radius=4, fill=255)
    for level, color in enumerate([(196,245,214),(255,228,163),(255,184,184)]):
        mask = battery.copy()
        ImageDraw.Draw(mask).rounded_rectangle((18, 20, (99, 63, 32)[level], 55), radius=3, fill=255)
        save("ibat"+str(level), mask.resize((34,19),Image.Resampling.LANCZOS), color)
    for name,svg in icons.items():
        svg=svg.replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ',1)
        with pymupdf.open(stream=svg.encode(),filetype='svg') as doc:
            pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(4,4),alpha=True)
        mask=Image.frombytes('RGBA',(pix.width,pix.height),pix.samples).getchannel('A')
        w=int(re.search('width="(\\d+)"',svg)[1])
        match=re.search(r'stroke="#([0-9a-fA-F]{6})"',svg)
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
