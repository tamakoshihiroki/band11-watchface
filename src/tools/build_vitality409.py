"""408版の活力リングをタップして当日の獲得分を表示する。
python3 src/tools/build_vitality409.py /path/to/maker band11-health-sky.face NotoSansJP.ttf
"""
import sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from build_faceb_aod import ROOT,lua_files
from season_assets import save
sys.path.insert(0,str(Path(sys.argv[1])/'watchface-tool'))
from watchface_tool import facebin
out=ROOT/'build/vitality409'
out.mkdir(parents=True,exist_ok=True)
raw=Path(sys.argv[2]).read_bytes()
orig=facebin.unpack_face(raw)
assert orig['face_id']=='836419408'
files=lua_files(raw)
prefix='_lua/band11steps/'
main=prefix+'band11steps.lua'
s=files[main].decode()
font=ImageFont.truetype(sys.argv[3],80)
font.set_variation_by_axes([600])
widths={}
def glyph(name,text,color):
    w=round(font.getlength(text)/4)+1
    im=Image.new('RGBA',(4*w,116))
    ImageDraw.Draw(im).text((2*w,54),text,font=font,anchor='mm',fill=color)
    path=out/(name+'.bin')
    save(path,im.resize((w,29),Image.Resampling.LANCZOS))
    assert prefix+path.name not in files
    files[prefix+path.name]=path.read_bytes()
    widths[name]=w
code=[]
for name,text in [('vitja','今日の活力 +'),('viten','Today +'),('vitzh','今日活力 +')]:
    assert all(bytes(font.getmask(c))!=bytes(font.getmask(chr(65535))) for c in text)
    glyph(name,text,'#cfeaff')
    code.append(f'widths.{name}={widths[name]}')
    print(text,widths[name])
assert widths['vitja']+3*13<=169 and max(widths['viten'],widths['vitzh'])+5*11<=169

def change(old,new):
    global s
    assert s.count(old)==1
    s=s.replace(old,new)

change('local fields={','''local fields={
    {"healthMiscTodayVitalityValue","todayVitality",0,99999},''')
change('    if selected.steps then show_parts(detail("steps",v),health_hint)','''    if selected.vitality then
        local points=v.todayVitality
        if points==nil then
            show_parts({"nodata"},health_hint)
        else
            local label=active_language=="ja" and (points<1000 and "vitja" or "wxday")
                or (active_language=="en" and "viten" or "vitzh")
            show_parts({label,points},health_hint)
        end
    elseif selected.steps then show_parts(detail("steps",v),health_hint)''')
change('        selected[kind]=not selected[kind]','''        selected[kind]=not selected[kind]
        if kind=="vitality" then selected.steps=false
        elseif kind=="steps" then selected.vitality=false end''')
change('tap_area("steps",102,322,106,55)','''tap_area("steps",102,322,106,55)
tap_area("vitality",6,324,96,96)''')
assert s.count('local active_language')==1
s=s.replace('local active_language','\n'.join(code)+'\nlocal active_language')
files[main]=s.encode()
(out/'main.lua').write_text(s)
entries=sorted(files.items())
idx=next(i for i,(k,_) in enumerate(entries) if k==main)
data=facebin.pack_face(entries,orig['preview_bgra'],'Sky Vitality 409','836419409',orig['recs'],has_aod=True,sentinel_idx=idx)
dec=facebin.unpack_face(data)
assert dec['recs']==orig['recs'] and dec['has_aod'] and dec['files']==entries and lua_files(data)==files and dec['face_id']=='836419409'
(out/'band11-vitality-409.face').write_bytes(data)
print(len(data))
