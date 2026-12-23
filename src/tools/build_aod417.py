"""416の通常画面を残し、言語非依存のAODに差し替える。
python3 src/tools/build_aod417.py /path/to/maker build/hints416/band11-health-sky.face
"""
from pathlib import Path
import struct
import sys
from PIL import Image
from build_faceb_aod import ROOT, lua_files
from faceb_native_aod import records


def preview(recs, hour=8, minute=25, month=12, day=10, weather=3, temp=11, weekday=4):
    """再展開したAODの配置と画像から表示例を組み立てる。"""
    values = dict(zip(('0811','1011','1012','1812','3031','2031','2012'),
                      (hour, minute, month, day, weather, temp, weekday)))
    data = {(r['tag'], r['idx']): r['payload'] for r in recs}
    canvas = Image.new('RGBA', (212, 520), 'black')
    for r in recs:
        if r['tag'] != 0:
            continue
        idx, kind, x, y, _, _ = struct.unpack('<HHHHII', r['payload'])
        blob = data[kind, idx]
        if kind == 0x200:
            _, w, h, size = struct.unpack_from('<IHHI', blob)
            assert size == w*h*4
            canvas.alpha_composite(Image.frombytes('RGBA',(w,h),blob[12:],'raw','BGRA'),(x,y))
            continue
        assert kind == 0x700
        value = values[blob[:2].hex()]
        index, tag, flags = struct.unpack_from('<HHI', blob, 8)
        array = data[tag, index]
        fmt, count, _, w, h, length = struct.unpack_from('<BBHHHI', array)
        stride = 1024 + w*h
        assert fmt == 16 and length == count*stride == len(array)-12
        if blob[3] == 0x20:
            if flags == 0x200:
                starts = struct.unpack_from('<'+'I'*count,blob,16)
                value = max(i for i, start in enumerate(starts) if value >= start)
            indices = [value]
        else:
            assert blob[3] in (0x10,0x16)
            text = str(value).zfill(blob[2]) if blob[3] == 0x16 else str(value)
            indices = [10 if c == '-' else int(c) for c in text]
            x -= w if blob[3] == 0x16 else len(text)*w
        for i in indices:
            assert 0 <= i < count and 0 <= x <= 212-w and 0 <= y <= 520-h
            start = 12 + i*stride
            palette = array[start:start+1024]
            pixels = array[start+1024:start+stride]
            alpha = Image.frombytes('L',(w,h),pixels).point(list(palette[3::4]))
            tile = Image.new('RGBA',(w,h),tuple(palette[:3]))
            tile.putalpha(alpha)
            canvas.alpha_composite(tile,(x,y))
            x += w
    return canvas.convert('RGB')


def build(maker, source):
    sys.path.insert(0, str(maker/'watchface-tool'))
    from watchface_tool import facebin
    raw = source.read_bytes()
    base = facebin.unpack_face(raw)
    files = lua_files(raw)
    assert base['face_id'] == '836419416' and base['recs'] == records(facebin, files)
    recs = records(facebin, files, language_free=True)
    assert {r['payload'][:2].hex() for r in recs if r['tag']==facebin.TAG_WIDGET} == {
        '0811','1011','1012','1812','3031','2031'}
    entries = sorted(files.items())
    idx, = [i for i,(key,_) in enumerate(entries) if key.endswith('.lua')]
    data = facebin.pack_face(entries,base['preview_bgra'],'Sky AOD 417','836419417',recs,
                             has_aod=True,sentinel_idx=idx)
    check = facebin.unpack_face(data)
    assert check['face_id']=='836419417' and check['has_aod'] and check['recs']==recs
    assert lua_files(data)==files and check['preview_bgra']==base['preview_bgra']
    out = ROOT/'build/aod417'
    out.mkdir(parents=True,exist_ok=True)
    for name, params in [('before',{}),('aod',{}),('snow',dict(weather=6,temp=-12,hour=23,minute=59)),
                         ('clear',dict(weather=0,temp=7,hour=10,minute=8,month=4,day=8))]:
        preview(base['recs'] if name=='before' else check['recs'], **params).save(out/(name+'.png'))
    (out/'band11-health-sky.face').write_bytes(data)
    print(len(files),len(data))


if __name__ == '__main__':
    build(Path(sys.argv[1]), Path(sys.argv[2]))
