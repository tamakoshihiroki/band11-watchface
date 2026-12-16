"""407版の日本語の上下のひとことを散歩の提案と同じ20pxにする。
python3 src/tools/build_hint408.py /path/to/maker band11-health-sky.face NotoSansJP.ttf
"""
import sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from build_faceb_aod import ROOT,lua_files
from season_assets import save
sys.path.insert(0,str(Path(sys.argv[1])/'watchface-tool'))
from watchface_tool import facebin
out=ROOT/'build/hint408'
out.mkdir(parents=True,exist_ok=True)
raw=Path(sys.argv[2]).read_bytes()
orig=facebin.unpack_face(raw)
assert orig['face_id']=='836419407'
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
for key,text,color in [
    ('relax','深呼吸しよう','#ffb46e'),('sleep','早めに寝よう','#c9adff'),
    ('bed','寝る準備','#c9adff'),('cold','今朝は冷える','#b9d4ff'),
    ('rainhint','傘を持って','#8fd3ff'),('hot','今日は暑くなる','#ffb46e'),
    ('uv','日焼け止めを','#ffc46e'),('wxday','今日 ','#cfeaff'),('nodata','未取得','#cfeaff')]:
    name='hint20'+key
    glyph(name,text,color)
    assert widths[name]<=169
    code.append(f'language_widths["ja"].{key}={widths[name]}; language_assets["ja"].{key}="{name}"')
# 気温・UVの共通素材は他言語でも使うため、日本語用のキーを分ける。
for key,text in [('big45','-'),('bigspan','–'),('bigdeg','℃'),('biguvindex','UV ')]:
    glyph(key,text,'#cfeaff')
    code.append(f'widths.{key}={widths[key]}')
maximum=widths['hint20wxday']+2*(widths['big45']+2*13)+widths['bigspan']+widths['bigdeg']
print('最低・最高気温の最大幅',maximum)
assert maximum<=169
def change(old,new):
    global s
    assert s.count(old)==1
    s=s.replace(old,new)
change('draw==health_hint and active_language=="ja"','active_language=="ja"')
change('else parts[#parts+1]=item end','''elseif active_language=="ja" and (item=="span" or item=="deg" or item=="uvindex") then
            parts[#parts+1]="big"..item
        else parts[#parts+1]=item end''')
# 手動・自動の残り歩数は同じ部品で表示する。
change('        local parts={"leftprefix"}','''        if active_language=="ja" then
            show_parts(detail("steps",v),health_hint)
            return
        end
        local parts={"leftprefix"}''')
assert s.count('local active_language')==1
s=s.replace('local active_language','\n'.join(code)+'\nlocal active_language')
files[main]=s.encode()
(out/'main.lua').write_text(s)
entries=sorted(files.items())
idx=next(i for i,(k,_) in enumerate(entries) if k==main)
data=facebin.pack_face(entries,orig['preview_bgra'],'Sky Hint 408','836419408',orig['recs'],has_aod=True,sentinel_idx=idx)
dec=facebin.unpack_face(data)
assert dec['recs']==orig['recs'] and dec['has_aod'] and dec['files']==entries and lua_files(data)==files and dec['face_id']=='836419408'
(out/'band11-hint-408.face').write_bytes(data)
print(len(data))
