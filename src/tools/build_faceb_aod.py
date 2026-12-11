"""案Bの通常面と、標準時刻部品のみの常時表示面を梱包し、再展開して検証する。"""
import argparse
import faceb_languages as languages
import json
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ("081102", "101102")


def lua_files(data):
    count, table = struct.unpack_from("<II", data, 0xd8)
    files = {}
    for i in range(count):
        kind, _, pos, size = struct.unpack_from("<IIII", data, table+16*i)
        block = data[pos:pos+size]
        start = 20+block[3]
        name = block[20:start].decode()
        assert kind == (5 << 24)+i and name.startswith("_lua/band11steps/")
        assert Path(name).parent.as_posix() == "_lua/band11steps" and name not in files
        assert len(block)-start == int.from_bytes(block[:3], "little")
        files[name] = block[start:]
    return files


def build(work, lang, normal_control=False, paired_name=False, static_aod=False):
    out = languages.output_dir(lang)
    face_id = languages.IDS[lang][1]
    packer = ROOT.parent/"patched/Mi8WfBinTool.java"
    if lang == "auto":
        face_id = "836419307" if normal_control else "836419306"
        if paired_name:
            face_id = "836419308"
        if static_aod:
            face_id = "836419309"
        local_packer = work/packer.name
        shutil.copyfile(packer, local_packer)
        subprocess.run(["patch", str(local_packer), str(ROOT/"src/tools/band11_aod_header.patch")], check=True)
        packer = local_packer
    java = ["java", str(packer)]
    files = lua_files((out/languages.filename(lang)).read_bytes())
    normal = work/"images"
    (normal/"_lua/band11steps").mkdir(parents=True)
    for name, payload in files.items():
        (normal/name).write_bytes(payload)
    Image.open(languages.preview_path(lang)).convert("L").save(normal/"preview.png")
    entry, *resources = files
    main = dict(name="Face B", imageDir="images", elements=[
        dict(type="type_element_lua", x=0, y=0, jsFileName=entry, jsImgList=resources)])
    if normal_control:
        definition = dict(id=face_id, name="Band11 Face B", faces=[main],
                          faceStyleCount=1, previewImg="preview", forceIndex256=True)
        (work/"wfDef.json").write_text(json.dumps(definition))
        candidate = work/"candidate.face"
        subprocess.run([*java,"pack",work,candidate,"o66"],check=True)
        data = candidate.read_bytes()
        assert struct.unpack_from("<HH", data, 0x1c) == (1,1)
        assert data[40:49].decode() == face_id and lua_files(data) == files
        candidate.replace(out/"band11-face-b-auto-pack-control.face")
        return
    directory = work/"images_aod"
    directory.mkdir()
    colon = Image.new("RGB",(12,64))
    draw = ImageDraw.Draw(colon)
    for y in (23,40):
        draw.ellipse((3,y,8,y+5),fill="#cccccc")
    colon.save(directory/"image_0000.png")
    elements = [dict(type="element",image="image_0000",x=100,y=228)]
    if not static_aod:
        font = ImageFont.truetype(str(ROOT/"assets/type/outfit/Outfit.ttf"), 55)
        font.set_variation_by_axes([450])
        digits = []
        for i in range(10):
            name = f"imagelist_0000_{i:04d}"
            image = Image.new("RGB", (36,64))
            ImageDraw.Draw(image).text((18,51),str(i),font=font,anchor="ms",fill="#cccccc")
            image.save(directory/(name+".png"))
            digits.append(name)
        for idx,(key,x) in enumerate(zip(SOURCES,(64,148))):
            elements.append(dict(type="widge_dignum",x=x,y=228,dataSrc=key,align=2,
                                 spacing=0,showZero=True,showCount=2,imageList=digits,
                                 prop7Index=idx,prop7Length=20,
                                 prop7Raw=key+"160000E803000000030000000000000000"))
    aod = dict(name=main["name"] if paired_name or static_aod else "AOD", imageDir="images_aod", elements=elements)
    definition = dict(id=face_id,name="Band11 Face B AOD",faces=[main,aod],
                      faceStyleCount=1,previewImg="preview",forceIndex256=True)
    (work/"wfDef.json").write_text(json.dumps(definition))
    candidate = work/"candidate.face"
    subprocess.run([*java,"pack",work,candidate,"o66"],check=True)
    data = candidate.read_bytes()
    assert len(data)<3500000 and lua_files(data)==files
    if lang == "auto":
        assert struct.unpack_from("<I", data, 0xb4)[0] == 0xa8 + 2 * 0xb0
        for header in (0xa8, 0x158):
            assert struct.unpack_from("<I", data, header)[0] == 0x80000000
            for field in (0x58, 0x60):
                count, offset = struct.unpack_from("<II", data, header + field)
                assert count == 0 and 0 < offset < len(data)
    decoded = work/"decoded"
    (decoded/"images/_lua/band11steps").mkdir(parents=True)
    subprocess.run([*java,"unpack",candidate,decoded,"o66"],check=True)
    actual = json.loads((decoded/"wfDef.json").read_text())
    assert actual["id"]==face_id and len(actual["faces"])==2 and actual["faceStyleCount"]==1
    assert actual["faces"][0]["elements"][0]["jsFileName"]==entry
    assert actual["faces"][1]["imageDir"]=="images_aod"
    restored = actual["faces"][1]["elements"]
    assert len(restored)==len(elements)
    for part, expected in zip(restored,elements):
        for field in ("type","x","y","dataSrc","align","showZero","showCount","imageList","image"):
            if field in expected:
                assert part[field]==expected[field], (field,part,expected)
    if static_aod:
        assert [struct.unpack_from("<I", data, 0x158 + off)[0] for off in (8,24,32,64)] == [1,1,0,0]
        with Image.open(decoded/"images_aod/image_0000.png") as image:
            assert image.size == colon.size and image.convert("RGB").getbbox() == colon.getbbox()
        candidate.replace(out/"band11-face-b-auto-aod-colon.face")
        return
    # 再展開した部品から時刻を組み立て、繰り上がりと先頭ゼロも確認する。
    for hour, minute in [(23,59),(0,0),(9,7),(16,23)]:
        frame = Image.new("RGB",(212,520))
        for part in restored:
            x,y = part["x"],part["y"]
            if part["type"]=="element":
                names=[part["image"]]
            else:
                value = hour if part["dataSrc"]==SOURCES[0] else minute
                names = [part["imageList"][int(c)] for c in f"{value:02}"]
                x -= 36
            for name in names:
                image = Image.open(decoded/"images_aod"/(name+".png")).convert("RGB")
                assert image.getbbox()
                frame.paste(image,(x,y))
                x += image.width
        if (hour,minute)==(16,23):
            frame.save(out/"aod-clock.png")
    name = "band11-face-b-auto-aod-r2.face" if lang == "auto" else languages.filename(lang, aod=True)
    if paired_name:
        assert data[0x110:0x150] == data[0x1c0:0x200]
        name = "band11-face-b-auto-aod-paired.face"
    candidate.replace(out/name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=languages.IDS, default="ja")
    variants = parser.add_mutually_exclusive_group()
    variants.add_argument("--static-aod", action="store_true", help="AOD面には固定のコロンだけを配置")
    variants.add_argument("--paired-name", action="store_true", help="通常面とAOD面のスタイル名を揃える")
    variants.add_argument("--normal-control", action="store_true", help="AOD版と同じ梱包器で通常面だけを生成")
    args = parser.parse_args()
    lang = args.lang
    if (args.normal_control or args.paired_name or args.static_aod) and lang != "auto":
        parser.error("検証版には --lang auto が必要です")
    with tempfile.TemporaryDirectory(dir=languages.output_dir(lang)) as tmp:
        build(Path(tmp),lang,args.normal_control,args.paired_name,args.static_aod)
