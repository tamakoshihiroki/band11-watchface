"""案Bと同じマスクで、常時表示用のネイティブ部品を組み立てる。"""
import struct
from pathlib import Path

from PIL import Image


def records(facebin, files, *, language_free=False, weather_layout=None, night_clear=False):
    assets = {Path(path).stem: payload for path, payload in files.items()}
    widgets = []
    images = {}
    selectors = {}

    def tile(asset, size, light):
        data = assets[asset]
        header, = struct.unpack_from("<I", data)
        width, height = (header >> 10) & 2047, header >> 21
        alpha = Image.frombytes("L", (width, height), data[1028:]).point(list(data[7:1028:4]))
        alpha.thumbnail(size, Image.Resampling.LANCZOS)
        image = Image.new("RGBA", size)
        gray = Image.new("RGBA", alpha.size, (light, light, light, 255))
        gray.putalpha(alpha)
        image.paste(gray, ((size[0]-alpha.width)//2, (size[1]-alpha.height)//2))
        return image

    def resource(key, image):
        images[key] = (*image.size, image.tobytes())
        return key

    def digits(src, x, y, size, prefix, count, signed=False):
        alphabet = "0123456789-" if signed else "01234567890"
        names = []
        for ch in alphabet:
            asset = prefix + str(ord(ch))
            names.append(resource(asset, tile(asset, size, 226 if prefix == "c" else 190)))
        widgets.append(dict(kind=32, src=src, digits=count, dw=size[0], dh=size[1],
                            list=names, x=x, y=y))

    def fixed(asset, x, y, size, light):
        widgets.append(dict(kind=30, img=resource(asset, tile(asset, size, light)),
                            w=size[0], h=size[1], x=x, y=y))

    def selector(src, x, y, names, keys=()):
        width, height, _ = images[names[0]]
        selectors[len(widgets)] = keys
        widgets.append(dict(kind=32, src=src, digits=0, dw=width, dh=height,
                            list=names, x=x, y=y))

    # 時・分を2桁単位で描き、細い「1」も通常画面と同じ字幅のまま置く。
    for source, count, x in (("0811", 24, 0), ("1011", 60, 115)):
        names = []
        for value in range(count):
            glyphs = []
            for ch in f"{value:02d}":
                asset = "c"+str(ord(ch))
                header, = struct.unpack_from("<I", assets[asset])
                glyphs.append(tile(asset, ((header >> 10) & 2047, 88), 226))
            panel = Image.new("RGBA", (97, 88))
            advance = min(glyphs[0].width-4, panel.width-glyphs[1].width)
            start = (panel.width-advance-glyphs[1].width+1)//2
            panel.alpha_composite(glyphs[0], (start, 0))
            panel.alpha_composite(glyphs[1], (start+advance, 0))
            names.append(resource(f"clock{source}_{value}", panel))
        selector(source, x, 185, names)
    fixed("c58", 95, 185, (22, 88), 226)
    date_x = 70 if language_free else 30
    digits("1012", date_x, 150, (15, 32), "d", 2)
    fixed("d47", date_x+30, 150, (10, 32), 190)
    digits("1812", date_x+42, 150, (15, 32), "d", 2)
    if not language_free:
        weekdays = [resource("weekday"+str(i), tile("wd"+str(i), (78, 32), 190))
                    for i in range(1, 8)]
        selector("2012", 106, 150, weekdays)

    # 3031 の区間開始値で絵を選ぶ。温度用に中央を透明にする。
    conditions = [(0,"clear","Sun"), (1,"partly","CloudSun"), (2,"overcast","Cloud"),
                  (3,"rain","Rain"), (4,"thunder","Thunder"), (6,"snow","Snow"),
                  (7,"rain","Rain"), (13,"snow","Snow"), (18,"fog","Haze"),
                  (19,"rain","Rain"), (20,"fog","Haze"), (21,"rain","Rain"),
                  (26,"snow","Snow"), (29,"fog","Haze"), (59,"unknown",None)]
    names = []
    for _, name, icon in conditions:
        if language_free:
            # 天気不明時は透明。右隣に符号を含めた3桁の気温を置く。
            panel = tile("small"+icon, (34, 34), 190) if icon else Image.new("RGBA", (34, 34))
        else:
            panel = Image.new("RGBA", (212, 40))
            if icon:
                panel.paste(tile("small"+icon, (34, 34), 190), (13, 3))
            label = "w"+name
            label_width = (struct.unpack_from("<I", assets[label])[0] >> 10) & 2047
            panel.paste(tile(label, (label_width, 30), 190), (min(146,200-label_width), 4))
        names.append(resource("panel"+name, panel))
    x, y = (33, 57) if language_free else (0, 54)
    temp_right = 154 if language_free else 111
    if weather_layout is not None:
        assert language_free
        x, temp_right = weather_layout
    if night_clear:
        assert language_free
        # 時刻で下絵を選択。晴れのときだけ下絵を透過させる。
        size = (34, 34)
        moon = resource("nightMoon", tile("smallMoon", size, 190))
        sun = names[0]
        selector("0811", x, y, [moon, sun, moon], [0, 6, 19])
        clear = resource("emptySky", Image.new("RGBA", size))
        black = resource("coverSky", Image.new("RGBA", size, (0, 0, 0, 255)))
        selector("3031", x, y, [clear, black], [0, 1])
        names[0] = clear
    selector("3031", x, y, names, [code for code, _, _ in conditions])
    digits("2031", temp_right-81, 48, (27, 55), "tempdigit", 3, signed=True)
    fixed("celsius", temp_right+3, 52, (22, 26), 190)

    result = facebin.aod_records(widgets, images)
    anchors = {r["idx"]: r for r in result if r["tag"] == facebin.TAG_ANCHOR}
    drivers = {r["idx"]: r for r in result if r["tag"] == facebin.TAG_WIDGET}
    # 温度は符号を含む可変桁。単位の左に右揃え・ゼロ埋めなし。
    temp_index = next(i for i, w in enumerate(widgets) if w.get("src") == "2031")
    temp_anchor = anchors[temp_index]
    driver_index, tag = struct.unpack_from("<HH", temp_anchor["payload"])
    temp_anchor["payload"] = struct.pack("<HHHHII", driver_index, tag, temp_right, 48, 0, 0)
    payload = bytearray(drivers[driver_index]["payload"])
    payload[3] = 0x10
    drivers[driver_index]["payload"] = bytes(payload)
    for index, keys in selectors.items():
        # Band 11の標準画像リスト部品。アンカーは画像の左上。
        w = widgets[index]
        anchor = anchors[index]
        ref, tag = struct.unpack_from("<HH", anchor["payload"])
        anchor["payload"] = struct.pack("<HHHHII", ref, tag, w["x"], w["y"], 0, 0)
        driver = drivers[ref]
        array_ref, = struct.unpack_from("<H", driver["payload"], 8)
        driver["payload"] = (bytes.fromhex(w["src"]) + bytes([0, 0x20]) + bytes(4)
                             + struct.pack("<HHI", array_ref, facebin.TAG_ARRAY, 0x200 if keys else 0)
                             + b"".join(struct.pack("<I", key) for key in keys))
    # 各画像リストは単色の透明度マスク。256階調を保って転送量を抑える。
    for record in result:
        if record["tag"] != facebin.TAG_ARRAY:
            continue
        payload = record["payload"]
        _, count, _, width, height, _ = struct.unpack_from("<BBHHHI", payload)
        frames = []
        for i in range(count):
            start = 12 + i*width*height*4
            frame = Image.frombytes("RGBA", (width,height), payload[start:start+width*height*4], "raw", "BGRA")
            alpha = frame.getchannel("A")
            light = frame.getchannel("R").getextrema()[1]
            palette = b"".join(bytes((light,light,light,a)) for a in range(256))
            frames.append(palette + alpha.tobytes())
        data = b"".join(frames)
        record["payload"] = struct.pack("<BBHHHI", 0x10,count,0,width,height,len(data))+data
    return result
