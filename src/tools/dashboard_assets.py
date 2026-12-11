"""統合版の日本語ラベルを、透過付き4ビットの文字盤画像にする。"""
import math
import os
import struct
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def generate(folder, rings_only=False, ring_step=1):
    path = os.environ.get("BAND11_JP_FONT") or next(Path("/System/Library/Fonts").glob("*角* W5.ttc"))
    names = []

    def save(name, size, text, font_size, icon=None):
        mask = Image.new("L", size)
        draw = ImageDraw.Draw(mask)
        font = ImageFont.truetype(str(path), font_size)
        draw.text((size[0] // 2, size[1] - 1 if icon else size[1] // 2), text,
                  fill=255, font=font, anchor="mb" if icon else "mm")
        if icon:
            draw.text((size[0] // 2, 13), icon, fill=255, font=ImageFont.truetype(str(path), 23), anchor="mm")
        pixels = mask.tobytes()
        packed = bytes((a & 240) | (b >> 4) for a, b in zip(pixels[::2], pixels[1::2]))
        palette = b"".join(bytes((255, 255, 255, i * 17)) for i in range(16))
        header = 9 | (size[0] << 10) | (size[1] << 21)
        filename = name + ".bin"
        (folder / filename).write_bytes(struct.pack("<I", header) + palette + packed)
        names.append(filename)

    if not rings_only:
        for key, title, icon in [('clear','晴れ','☀'),('moon','晴れ','☾'),('partly','曇り','☁'),
                                 ('overcast','曇り','☁'),('rain','雨','☂'),('thunder','雷雨','ϟ'),
                                 ('snow','雪','＊'),('fog','霧','≋')]:
            save("wx_" + key, (60, 52), title, 17, icon)
        for i, day in enumerate("日月火水木金土", 1):
            save("wd" + str(i), (58, 25), day + "曜日", 17)
        for key, title in [('heart','心拍'),('stress','ストレス'),('steps','歩数'),('vital','活力 7日'),
                           ('battery','電池')]:
            save("title_" + key, (104, 22), title, 15)
        for key, title in [("bed","そろそろ寝る準備"),("relax","深呼吸しよう"),
                           ("sleep","今夜は早めに寝よう"),("uv","日焼け止めを")]:
            save("hint_" + key, (140, 24), title, 16)
    # 半径42・線幅9。背景を透かす薄緑の円に、12時から時計回りの弧を描く。
    palette = b"".join(bytes((169,240,158,a)) for a in (0,46,150,255))
    for score in range(0, 101, ring_step):
        mask = Image.new("L", (384,384))
        pen = ImageDraw.Draw(mask)
        box = (6,6,378,378)
        pen.ellipse(box, outline=46, width=36)
        if score:
            end = -90 + 3.6 * score
            pen.arc(box, -90, end, fill=255, width=36)
            for angle in (-90,end):
                x = 192 + 168 * math.cos(math.radians(angle))
                y = 192 + 168 * math.sin(math.radians(angle))
                pen.ellipse((x-18,y-18,x+18,y+18),fill=255)
        pix = mask.resize((96,96),Image.Resampling.LANCZOS).point(
            lambda a: 0 if a < 23 else 1 if a < 98 else 2 if a < 203 else 3).tobytes()
        packed = bytes((a<<6)|(b<<4)|(c<<2)|d for a,b,c,d in zip(pix[::4],pix[1::4],pix[2::4],pix[3::4]))
        name = f"ring{score}.bin"
        (folder/name).write_bytes(struct.pack("<I",8 | (96<<10) | (96<<21)) + palette + packed)
        names.append(name)
    return names
