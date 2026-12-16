"""409版に目標達成メッセージとスタンドタップを追加する。
python3 src/tools/build_awards410.py /path/to/maker band11-vitality-409.face NotoSansJP.ttf
"""
import sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from build_faceb_aod import ROOT,lua_files
from season_assets import save
sys.path.insert(0,str(Path(sys.argv[1])/'watchface-tool'))
from watchface_tool import facebin
out=ROOT/'build/awards410'
out.mkdir(parents=True,exist_ok=True)
raw=Path(sys.argv[2]).read_bytes()
orig=facebin.unpack_face(raw)
assert orig['face_id']=='836419409'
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
import math
gold='#ffcf58'
labels={
    'winsteps':('よく歩きました','Great walk!','步数达成','步數達成'),
    'winstand':('スタンド達成！','Stand goal met!','站立达成','站立達成'),
    'winvitality':('活力100達成！','Vitality 100!','活力100达成','活力100達成'),
    'winboth':('今日もいい調子','Great day!','今天真棒','今天真棒'),
    'winall':('すべて達成！','All goals met!','全部达成','全部達成'),
    'timesunit':('回','','次','次'),
}
for i,lang in enumerate(['ja','en','zh-Hans','zh-Hant']):
    for key,values in labels.items():
        text=values[i]
        if not text: continue
        assert all(bytes(font.getmask(c))!=bytes(font.getmask(chr(65535))) for c in text),text
        name='aw'+str(i)+key
        glyph(name,text,gold if key.startswith('win') else '#cfeaff')
        assert widths[name]<=169,(text,widths[name])
        code.append(f'language_widths["{lang}"].{key}={widths[name]}; language_assets["{lang}"].{key}="{name}"')
star=Image.new('RGBA',(64,64))
points=[]
for j in range(10):
    angle=j*math.pi/5
    radius=32 if j%2==0 else 15
    points.append((32+math.sin(angle)*radius,34-math.cos(angle)*radius))
ImageDraw.Draw(star).polygon(points,fill=gold)
save(out/'goldstar.bin',star.resize((16,16),Image.Resampling.LANCZOS))
files[prefix+'goldstar.bin']=(out/'goldstar.bin').read_bytes()

def change(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)

change('    return function(name,color)','''    local star=y==431 and picture()
    return function(name,color,won)
        if star and not won then star() end''')
change('        bg:clear_flag(lvgl.FLAG.HIDDEN); dot:clear_flag(lvgl.FLAG.HIDDEN)','''        bg:clear_flag(lvgl.FLAG.HIDDEN)
        if won then
            dot:add_flag(lvgl.FLAG.HIDDEN)
            star("goldstar",x+4,y+9)
        else dot:clear_flag(lvgl.FLAG.HIDDEN) end''')
change('local selected={}', 'local award=(function()\n'+(ROOT/'src/logic/awards410.lua').read_text()+'\nend)()\nlocal history={}\nlocal selected={}')
change('    if selected.vitality then','''    local win=award(history,os.date("*t"),v,selected)
    if selected.vitality then''')
change('            show_parts({label,points},health_hint)','''            if win then
                local parts={label}
                for _,digit in ipairs(chars(active_language=="ja" and "big" or "x",tostring(points))) do
                    parts[#parts+1]=digit
                end
                health_hint(parts,"#ffcf58",true)
            else show_parts({label,points},health_hint) end''')
change('    elseif selected.steps then show_parts(detail("steps",v),health_hint)','''    elseif win and (selected.steps or selected.stand) then health_hint(win,"#ffcf58",true)
    elseif selected.stand then
        if not v.stand_target or not v.stand then show_parts({"nodata"},health_hint)
        else
            local left={"remain",v.stand_target-v.stand}
            if active_language~="en" then left[3]="timesunit" end
            show_parts(left,health_hint)
        end
    elseif selected.steps then show_parts(detail("steps",v),health_hint)''')
change('    elseif current_hour and current_hour>=6 and current_hour<10 and v.slept then','''    elseif win then health_hint(win,"#ffcf58",true)
    elseif current_hour and current_hour>=6 and current_hour<10 and v.slept then''')
change('''        if kind=="vitality" then selected.steps=false
        elseif kind=="steps" then selected.vitality=false end''','''        if kind~="weather" then
            for _,other in ipairs({"vitality","steps","stand"}) do
                if other~=kind then selected[other]=false end
            end
        end''')
change('tap_area("vitality",6,324,96,96)','''tap_area("vitality",6,324,96,96)
tap_area("stand",102,377,106,49)''')
change('        draw_stand(v.stand,v.stand_target)','        metrics()')
assert s.count('local active_language')==1
s=s.replace('local active_language','\n'.join(code)+'\nlocal active_language')
files[main]=s.encode()
(out/'main.lua').write_text(s)
entries=sorted(files.items())
idx=next(i for i,(k,_) in enumerate(entries) if k==main)
data=facebin.pack_face(entries,orig['preview_bgra'],'Sky Awards 410','836419410',orig['recs'],has_aod=True,sentinel_idx=idx)
dec=facebin.unpack_face(data)
assert dec['recs']==orig['recs'] and dec['has_aod'] and dec['files']==entries and lua_files(data)==files and dec['face_id']=='836419410'
(out/'band11-awards-410.face').write_bytes(data)
print(len(data))
