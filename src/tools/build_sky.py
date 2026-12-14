"""時間帯別の晴天背景を合成し、Lua と画像を含む検証用文字盤を作る。"""
import argparse
import json
import struct
from dataclasses import replace
import faceb_languages as languages
from build_phase0 import FACES, inspect
from build_steps_touch import BASE_SHA256
from build_steps_preview import indexed_preview
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets/bg_layers"
ID = "836419274"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lite", action="store_true")
    parser.add_argument("--solar-layout", action="store_true", help="実機確認済みの Solar の格納名と一覧画像を使う")
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--face-b", action="store_true", help="案B原画の文字盤を生成する")
    variants.add_argument("--dashboard", action="store_true", help="天気・時計・健康情報を統合する")
    variants.add_argument("--weather", action="store_true", help="全7種類の天気を検証する")
    variants.add_argument("--cloud", action="store_true", help="天気コード1の雲を重ねる")
    parser.add_argument("--lang", choices=languages.IDS, default="ja")
    parser.add_argument("--seasons", action="store_true", help="四季の試作版を独立したフォルダに生成")
    args = parser.parse_args()
    if args.seasons:
        args.face_b, args.lang = True, "auto"
    if args.lang != "ja" and not args.face_b:
        parser.error("--lang は --face-b と一緒に指定してください")
    if args.face_b:
        args.dashboard = True
    if args.dashboard:
        args.weather = True
    if args.weather or args.cloud:
        args.solar_layout = True
    lite = args.lite or args.solar_layout
    out = ROOT / "build" / ("sky-lite" if lite else "sky")
    folder = "_lua/sky"
    script_name = "main.lua"
    if args.solar_layout:
        out = ROOT / "build/solar-sky"
        if args.cloud:
            out = ROOT / "build/solar-cloud"
        if args.weather:
            out = ROOT / "build/solar-weather"
        if args.dashboard:
            out = ROOT / "build/dashboard"
        if args.face_b:
            out = languages.output_dir(args.lang)
        folder = "_lua/band11steps"
        script_name = "band11steps.lua"
    if args.seasons:
        out = ROOT / "build/seasons"
    app = out / folder
    app.mkdir(parents=True, exist_ok=True)
    logic = (ROOT / "src/logic/time_band.lua").read_text()
    script = "local time_band = (function()\n" + logic + "\nend)()\n"
    script += (ROOT / "src/sky/main.lua").read_text()
    if args.cloud:
        anchor = "local style ="
        assert script.count(anchor) == 1
        script = script.replace(anchor, (ROOT / "src/sky/cloud.lua.inc").read_text() + anchor)
    if args.weather:
        logic = (ROOT / "src/logic/weather_layer.lua").read_text()
        script = "local weather_layer = (function()\n" + logic + "\nend)()\n" + script
        script = script.replace("local style =", (ROOT / "src/sky/weather.lua.inc").read_text() + "local style =")
        script = script.replace("        last_band = band", "        update_tint(band)\n        last_band = band")
    if args.dashboard:
        first = script.index("local style =")
        end = script.index("local rise, setting", first)
        ui = "faceb.lua.inc" if args.face_b else "ui.lua.inc"
        script = script[:first] + (ROOT / "src/dashboard" / ui).read_text() + script[end:]
        script = script.replace("local previous", "local weather_raw, refresh_weather\nlocal previous", 1)
        script = script.replace("    local layer = weather_layer(raw)", "    weather_raw = raw\n    local layer = weather_layer(raw)")
        script = script.replace("if previous == layer then return end", "if previous == layer then if refresh_weather then refresh_weather() end; return end")
        script = script.replace("    previous = layer", "    previous = layer\n    if refresh_weather then refresh_weather() end")
        script = script.replace("    if band ~= last_band", "    calendar(t,band)\n    if band ~= last_band")
        script = script.replace("        caption:set {text = string.upper(band)}\n", "")
        script = script.replace('dataman.subscribe("timeMinute"', 'refresh_weather = redraw\ndataman.subscribe("timeMinute"')
    if args.face_b:
        from faceb_assets import generate as generate_faceb, weather_tiles
        tiles = weather_tiles()
        if args.lang == "auto":
            from faceb_assets import generate_multilingual
            ui_files, sizes = generate_multilingual(app)
            script = script.replace("math.min(100,v.week or 0)", "(math.min(100,v.week or 0)//5*5)")
            sizes += (ROOT/"src/dashboard/band_locale.lua.inc").read_text()
            script = script.replace("if last~=name", "name=translated_asset(name)\n            if last~=name")
            script = script.replace("current_hour,current_band=t.hour,band", 'refresh_language()\n    current_hour,current_band=t.hour,band')
        else:
            ui_files, sizes = generate_faceb(app, args.lang)
        script = script.replace('bg_color = "#73372d", bg_opa = 51', 'bg_color = "#24354c", bg_opa = 34')
        sizes += "local select_weather_hint = (function()\n" + (ROOT/"src/logic/weather_hint.lua").read_text() + "end)()\n"
        script = sizes + script.replace('    clock:set {text = string.format("%02d:%02d", t.hour, t.min)}\n', "")
    if args.seasons:
        from season_assets import generate as generate_seasons
        code = generate_seasons(app)
        code += "local scene,walk = (function()\n" + (ROOT/"src/logic/seasons.lua").read_text() + "\nend)()\n"
        script = script.replace("local active_language", code + "local active_language")
        script = script.replace('picture()("scrim",0,0)', """picture()("scrim",0,0)
local body = picture()
local leaves = picture()
local daylight""")
        script = script.replace('    calendar(t,band)', """    local season,object,x,y,left=scene(t,minutes(rise),minutes(setting),band,weather_raw)
    daylight=left
    body(object,x,y)
    leaves(weather_raw==0 and ("leaf"..season) or nil,0,264)
    calendar(t,band)""")
        script = script.replace('    else health_hint() end', """    else
        local suggestion=walk(v,weather_raw,daylight,current_hour)
        health_hint(suggestion,"#a2ffda")
    end""")
        script = script.replace('local fields={', """local fields={
    {"healthExerciseDuration","active",0,1440},{"healthExerciseTarget","goal",1,1440},""")
    (app / script_name).write_text(script)
    stack = json.loads((ASSETS / "src/stack.json").read_text())
    names = []
    for period, layers in stack.items():
        image = Image.new("RGBA", (424, 1040) if args.face_b else (212, 520))
        for layer in layers:
            if args.weather and layer.startswith("tint_"):
                continue
            if layer != "{weather}":
                source = Image.open(ASSETS / ("canvas" if args.face_b else "device") / (layer + ".png")).convert("RGBA")
                image.alpha_composite(source)
        name = ("evening" if period == "dusk" else period) + ".bin"
        if args.face_b:
            image = tiles[period] if period in tiles else image.resize((212,520), Image.Resampling.LANCZOS)
            if args.seasons and period=="night":
                from season_assets import stars
                image = stars()
            if args.seasons and period=="day":
                image = Image.open(ASSETS/"canvas"/f"sky_{period}.png").resize((212,520), Image.Resampling.LANCZOS)
            rgb = image.convert("RGB")
            palette_image = rgb.quantize(colors=176 if period == "night" else 256)
            if period == "night":
                # 気温の上にある月の階調を確保する。
                star_colors = rgb.crop((66, 0, 146, 56)).quantize(colors=80).getpalette()
                palette_image.putpalette(palette_image.getpalette()[:528] + star_colors[:240])
            indexed = rgb.quantize(palette=palette_image, dither=Image.Dither.FLOYDSTEINBERG)
            colors = bytes(indexed.getpalette()).ljust(768, b"\0")
            palette = b"".join(bytes((b, g, r, 255)) for r, g, b in zip(colors[::3], colors[1::3], colors[2::3]))
            payload = palette + indexed.tobytes()
            fmt = 10  # 実機表示済みの R2 と同じ LV_IMG_CF_INDEXED_8BIT
        elif lite:
            indexed = image.convert("RGB").quantize(colors=16)
            colors = bytes(indexed.getpalette()[:48]).ljust(48, b"\0")
            palette = b"".join(bytes((b, g, r, 255)) for r, g, b in zip(colors[::3], colors[1::3], colors[2::3]))
            pixels = indexed.tobytes()
            payload = palette + bytes((left << 4) | right for left, right in zip(pixels[::2], pixels[1::2]))
            fmt = 9  # LV_IMG_CF_INDEXED_4BIT
            indexed.convert("RGB").save(out / (name + ".png"))
        else:
            fmt = 5
            payload = image.tobytes("raw", "BGRA")
        header = fmt | (image.width << 10) | (image.height << 21)
        (app / name).write_bytes(struct.pack("<I", header) + payload)
        if period == "day":
            preview = image.convert("L")
        names.append(name)
    overlays = {"cloud": "partly"} if args.cloud else {}
    if args.weather:
        overlays = {name: name for name in ("partly", "overcast", "rain", "thunder", "snow", "fog")}
    for dest, asset in overlays.items():
        cloud = Image.open(ASSETS / "device" / f"wx_{asset}.png").convert("RGBA")
        if args.face_b:
            cloud = tiles[asset].quantize(colors=256).convert("RGBA")
        bounds = cloud.getbbox()
        assert bounds
        # 上端・左端の透明余白は描画位置に含める。
        cloud = cloud.crop((0, 0, bounds[2], bounds[3]))
        pixels = list(cloud.getdata())
        colors = list(dict.fromkeys(pixels))
        assert len(colors) <= 256
        indices = {color: i for i, color in enumerate(colors)}
        opacity = 0.56 if args.face_b and dest=="partly" else 1
        palette = b"".join(bytes((b, g, r, round(a*opacity))) for r, g, b, a in colors)
        header = 10 | (cloud.width << 10) | (cloud.height << 21)
        (app / f"{dest}.bin").write_bytes(struct.pack("<I", header) + palette.ljust(1024, b"\0")
                                        + bytes(indices[color] for color in pixels))
        names.append(f"{dest}.bin")
    if args.dashboard:
        from dashboard_assets import generate
        generated = generate(app, rings_only=args.face_b, ring_step=5 if args.lang=="auto" else 1)
        names.extend(generated)
        if args.face_b:
            names.extend(ui_files)
    if args.seasons:
        return  # 容量・AOD の検証は試作専用のビルダーで行う
    entry = f"{folder}/{script_name}"
    resources = [folder + "/" + name for name in names]
    base = (ROOT / "build/steps/indexed/band11steps-indexed.face").read_bytes()
    assert inspect(base, replace(FACES["steps"], face_id="836419259"))["sha256"] == BASE_SHA256
    face_id = "836419277" if args.solar_layout else ID
    if args.cloud:
        face_id = "836419278"
    if args.weather:
        face_id = "836419279"
    if args.dashboard:
        face_id = "836419281"
    if args.face_b:
        face_id = languages.IDS[args.lang][0]
    data = bytearray(base[:0x110])
    data[40:58] = face_id.encode().ljust(18, b"\0")
    data[104:164] = (b"Band11 Face B" if args.face_b else b"Band11 Sky").ljust(60, b"\0")
    files = [entry, *resources]
    element = 0x110 + 16 * len(files)
    struct.pack_into("<I", data, 0x108, element)
    struct.pack_into("<I", data, 0xd8, len(files))
    for field in range(0xe4, 0x100, 8):
        struct.pack_into("<I", data, field, element)
    data.extend(bytes(16 * len(files)))
    data.extend(base[0x120:0x130])
    for i, name in enumerate(files):
        payload = (out / name).read_bytes()
        encoded = name.encode()
        block = len(payload).to_bytes(3, "little") + bytes([len(encoded)]) + bytes(16) + encoded + payload
        struct.pack_into("<IIII", data, 0x110 + 16*i, (5 << 24) + i, 0, len(data), len(block))
        data.extend(block)
        data.extend(bytes(-len(data) % 4))
    for field in (0x20, 0xac):
        struct.pack_into("<I", data, field, len(data))
    if args.face_b:
        with Image.open(languages.preview_path(args.lang)) as thumbnail:
            data.extend(indexed_preview(thumbnail.convert("L")))
    elif args.solar_layout:
        preview_start, = struct.unpack_from("<I", base, 0x20)
        data.extend(base[preview_start:])
    else:
        data.extend(indexed_preview(preview))
    count, table = struct.unpack_from("<II", data, 0xd8)
    assert data[40:49] == face_id.encode() and count == len(files) and len(data) < 3500000
    for i, name in enumerate([entry, *resources]):
        kind, _, offset, length = struct.unpack_from("<IIII", data, table + 16*i)
        block = data[offset:offset+length]
        size = int.from_bytes(block[:3], "little")
        start = 20 + block[3]
        assert kind == (5 << 24) + i and block[20:start] == name.encode()
        assert size == len(block[start:]) and block[start:] == (out / name).read_bytes()
    filename = "band11-sky-lite.face" if lite else "band11-sky.face"
    if args.solar_layout:
        filename = "band11-solar-sky.face"
    if args.cloud:
        filename = "band11-solar-cloud.face"
    if args.weather:
        filename = "band11-solar-weather.face"
    if args.dashboard:
        filename = "band11-dashboard-vitality.face"
    if args.face_b:
        filename = languages.filename(args.lang)
    (out / filename).write_bytes(data)


if __name__ == "__main__":
    main()
