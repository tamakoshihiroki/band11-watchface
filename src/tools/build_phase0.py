"""検証用文字盤の EasyFace プロジェクトを組み立て、コンパイル後に内容を照合する。"""
import argparse
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Face:
    source: Path
    face_id: str
    name: str
    title: str


FACES = {
    "phase0": Face(ROOT / "src/phase0", "836419257", "band11ok", "Band11 OK"),
    "steps": Face(ROOT / "src/steps", "836419258", "band11steps", "Band11 Steps"),
}


def prepare(folder, face=FACES["phase0"]):
    script = folder / "app/_lua" / face.name / (face.name + ".lua")
    script.parent.mkdir(parents=True)
    shutil.copyfile(face.source / "app/lua/main.lua", script)
    (folder / "images").mkdir()
    for dest in [folder, folder / "images"]:
        shutil.copyfile(face.source / "preview.png", dest / "preview.png")
    (folder / "output").mkdir()
    project = ET.Element("FaceProject", DeviceType="466")
    screen = ET.SubElement(project, "Screen", Title=face.title, Bitmap="preview.png")
    ET.SubElement(screen, "Widget", Shape="34", Name=f"app__lua%2F{face.name}%2F{face.name}.lua",
                  X="0", Y="0", Width="212", Height="520", Alpha="0", Visible_Src="0")
    path = folder / (face.name + ".fprj")
    ET.ElementTree(project).write(path, encoding="utf-16", xml_declaration=True)
    return path


def inspect(data, face=FACES["phase0"], *, source=None):
    if not 256 <= len(data) <= 3_500_000 or data[:4] != bytes.fromhex("5aa53412"):
        raise ValueError("Gen2 ヘッダーまたはサイズが不正")
    device, = struct.unpack_from("<I", data, 16)
    preview, = struct.unpack_from("<I", data, 32)
    if device != 0x800 or not 256 <= preview < len(data) or data[28] != 1:
        raise ValueError("機種フラグ、プレビュー位置、または画面数が想定外")
    if data[40:58] != face.face_id.encode().ljust(18, b"\0"):
        raise ValueError("文字盤 ID が不一致")
    if source is None:
        source = (face.source / "app/lua/main.lua").read_bytes()
    entries = []
    # 単一画面ヘッダーの各ブロックに対して、16バイトの部品レコードを照合。
    for block in range(10):
        count, table = struct.unpack_from("<II", data, 0xB0 + 8 * block)
        if count == 0:
            continue
        if block not in (0, 5) or count != 1:
            raise ValueError(f"最小版に含まれない部品表: {block}, 件数 {count}")
        if table < 256 or table + 16 * count > len(data):
            raise ValueError(f"部品表 {block} が範囲外")
        for index in range(count):
            kind, _, offset, size = struct.unpack_from("<IIII", data, table + 16 * index)
            if offset < 256 or size == 0 or offset + size > len(data):
                raise ValueError(f"部品 {block}/{index} が範囲外")
            entries.append(dict(block=block, kind=kind, offset=offset, size=size))
    apps = [e for e in entries if e["block"] == 5]
    if len(entries) != 2 or len(apps) != 1 or data.count(source) != 1:
        raise ValueError("Lua 部品数またはソースとの一致を確認できません")
    app = apps[0]
    element = entries[0]
    if element["size"] < 4 or struct.unpack_from("<I", data, element["offset"])[0] != app["kind"]:
        raise ValueError("画面部品が Lua 部品を参照していません")
    if source not in data[app["offset"]:app["offset"] + app["size"]]:
        raise ValueError("Lua ソースがアプリ部品の範囲外")
    return dict(face_id=face.face_id, size=len(data), sha256=hashlib.sha256(data).hexdigest(),
                preview_offset=preview, entries=entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=FACES, default="phase0")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--project", type=Path, help="空の出力先にプロジェクトを生成")
    mode.add_argument("--compiler", type=Path, help="EasyFace Gen2 4.23 の Compiler.exe")
    mode.add_argument("--verify", type=Path, help="生成済み .face を照合")
    args = parser.parse_args()
    face = FACES[args.variant]
    if args.verify:
        print(json.dumps(inspect(args.verify.read_bytes(), face), indent=2))
        return
    if args.project:
        args.project.mkdir(exist_ok=True, parents=True)
        if any(args.project.iterdir()):
            parser.error("プロジェクトの出力先には空のディレクトリを指定してください")
        print(prepare(args.project, face))
        return
    with TemporaryDirectory() as temp:
        folder = Path(temp)
        project = prepare(folder, face)
        result = folder / "output" / (face.name + ".face")
        subprocess.run([str(args.compiler.resolve()), "-b", str(project), str(result.parent),
                        result.name, "252661004"], check=True)
        data = bytearray(result.read_bytes())
        if len(data) < 256 or data[:4] != bytes.fromhex("5aa53412"):
            raise ValueError("コンパイラーの出力形式が想定外")
        data[40:58] = face.face_id.encode().ljust(18, b"\0")
        struct.pack_into("<I", data, 4, 1)
        report = inspect(data, face)
        dest = ROOT / "dist"
        dest.mkdir(exist_ok=True)
        (dest / result.name).write_bytes(data)
        (dest / "inspection.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(report)


if __name__ == "__main__":
    main()
