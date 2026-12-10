"""Band 11 の標準数字部品で予報値を比較する。Java 17 と Pillow が必要。"""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ROWS = (("BAT %", "084103"), ("NOW C", "203103"), ("TODAY LOW", "203203"),
        ("TMR LOW", "203303"), ("TMR HIGH", "183303"))
FACE_ID = "836419272"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool", type=Path, default=ROOT.parent / "patched/Mi8WfBinTool.java")
    args = parser.parse_args()
    dest = ROOT / "build/native-forecast"
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        work = Path(tmp)
        images = work / "images"
        images.mkdir()
        background = Image.new("RGBA", (212, 520), "black")
        draw = ImageDraw.Draw(background)
        elements = [dict(type="element", image="image_0001", x=0, y=0)]
        for row, (label, source) in enumerate(ROWS):
            y = 64 + row * 88
            draw.text((106, y), label, font=ImageFont.load_default(size=26), anchor="mm", fill="white")
            names = []
            for index, symbol in enumerate("0123456789" if label == "BAT %" else "0123456789-"):
                glyph = Image.new("RGBA", (28, 48))
                ImageDraw.Draw(glyph).text((14, 24), symbol, anchor="mm",
                                           font=ImageFont.load_default(size=42), fill="white")
                name = f"imagelist_{row:04d}_{index:04d}"
                glyph.save(images / (name + ".png"))
                names.append(name)
            elements.append(dict(type="widge_dignum", x=78, y=y+22, dataSrc=source,
                                 imageList=names, align=1, spacing=0, prop7Index=row,
                                 prop7Length=20, prop7Raw="000000110000E803000000030000000000000000"))
        background.save(images / "image_0001.png")
        background.resize((134, 328), Image.Resampling.LANCZOS).save(images / "preview.png")
        face = dict(name="Forecast", imageDir="images", elements=elements,
                    imageDefs=[1], imageListDefs=list(range(len(ROWS))))
        definition = dict(id=FACE_ID, name="Forecast Check", faces=[face],
                          previewImg="preview", faceStyleCount=1, forceIndex256=True)
        (work / "wfDef.json").write_text(json.dumps(definition))
        candidate = work / "native-forecast-control.face"
        java = ["java", str(args.tool.resolve())]
        subprocess.run([*java, "pack", work, candidate, "o66"], check=True)
        decoded = work / "decoded"
        subprocess.run([*java, "unpack", candidate, decoded, "o66"], check=True)
        actual = json.loads((decoded / "wfDef.json").read_text())
        parts = actual["faces"][0]["elements"]
        if actual["id"] != FACE_ID or len(parts) != len(elements):
            raise ValueError("文字盤 ID または部品数の不一致")
        for part, expected in zip(parts[1:], elements[1:]):
            for field in ("type", "x", "y", "dataSrc", "imageList"):
                if part.get(field) != expected[field]:
                    raise ValueError(f"{field}: {part.get(field)} != {expected[field]}")
        candidate.replace(dest / candidate.name)


if __name__ == "__main__":
    main()
