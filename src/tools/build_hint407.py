"""406の日本語の睡眠・残り歩数を散歩の提案と同じ20pxにする。

実行例（第2引数は配布版836419406、第3引数は可変フォント）:
python3 src/tools/build_hint407.py /path/to/maker band11-health-sky.face NotoSansJP.ttf
"""
import sys
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from build_faceb_aod import ROOT,lua_files
from season_assets import save
sys.path.insert(0,str(Path(sys.argv[1])/'watchface-tool'))
from watchface_tool import facebin
out=ROOT/'build/hint407'
out.mkdir(parents=True,exist_ok=True)
raw=Path(sys.argv[2]).read_bytes()
orig=facebin.unpack_face(raw)
assert orig['face_id']=='836419406'
files=lua_files(raw)
prefix='_lua/band11steps/'
main=prefix+'band11steps.lua'
s=files[main].decode()
font=ImageFont.truetype(sys.argv[3],80)
font.set_variation_by_axes([600])
widths={}
def glyph(name,text):
    w=round(font.getlength(text)/4)+1
    im=Image.new('RGBA',(4*w,116))
    ImageDraw.Draw(im).text((2*w,54),text,font=font,anchor='mm',fill='#cfeaff')
    path=out/(name+'.bin')
    save(path,im.resize((w,29),Image.Resampling.LANCZOS))
    assert prefix+path.name not in files
    files[prefix+path.name]=path.read_bytes()
    widths[name]=w
code=[]
for c in '0123456789,':
    name='big'+str(ord(c))
    glyph(name,c)
    code.append(f'widths.{name}={widths[name]}')
for key,text in {'slept':'睡眠 ','unithour':'時間','unitmin':'分','remain':'あと','unitsteps':'歩','achieved':'歩数目標達成'}.items():
    name='big'+key
    glyph(name,text)
    code.append(f'language_widths["ja"].{key}={widths[name]}; language_assets["ja"].{key}="{name}"')
def measure(*parts):
    return sum(widths['big'+str(ord(c))] for item in parts if item.isascii() for c in item)+sum(round(font.getlength(item)/4)+1 for item in parts if not item.isascii())
for parts in [('あと','4,550','歩'),('睡眠 ','7','時間','19','分'),('睡眠 ','12','時間','59','分'),('あと','999,999','歩')]:
    print(''.join(parts),measure(*parts))
assert max(measure('睡眠 ',str(i//60),'時間',f'{i%60:02d}','分') for i in range(1,1441))<=169
assert widths['bigremain']+widths['bigunitsteps']+6*max(widths['big'+str(i)] for i in range(48,58))+widths['big44']<=169
assert s.count('local active_language')==s.count('chars("x",tostring(item))')==1
s=s.replace('local active_language','\n'.join(code)+'\nlocal active_language')
s=s.replace('chars("x",tostring(item))','chars((draw==health_hint and active_language=="ja") and "big" or "x",tostring(item))')
files[main]=s.encode()
(out/'main.lua').write_text(s)
entries=sorted(files.items())
idx=next(i for i,(k,_) in enumerate(entries) if k==main)
data=facebin.pack_face(entries,orig['preview_bgra'],'Sky Hint 407','836419407',orig['recs'],has_aod=True,sentinel_idx=idx)
dec=facebin.unpack_face(data)
assert dec['recs']==orig['recs'] and dec['has_aod'] and dec['files']==entries and lua_files(data)==files and dec['face_id']=='836419407'
(out/'band11-hint-407.face').write_bytes(data)
print(len(data))
