"""412版の晴天のみ、明るい日中の空と日没の空に切り替える。
python3 src/tools/build_sky413.py /path/to/maker build/date412/band11-date-412.face
"""
import sys, struct
from pathlib import Path
import numpy as np
from PIL import Image
from build_faceb_aod import ROOT, lua_files


def sky(evening):
    y,x=np.indices((520,212),dtype=float)
    rng=np.random.default_rng(413)
    def noise(w,h):
        img=Image.fromarray(rng.normal(size=(h,w)).astype('float32'))
        return np.asarray(img.resize((212,520),Image.Resampling.BICUBIC))
    def ramp(t,stops):
        ys,colors=zip(*stops)
        palette=np.array([list(bytes.fromhex(s)) for s in colors])
        return np.stack([np.interp(t,ys,c) for c in palette.T],axis=2)
    def haze(a):
        return np.clip(a,0,1)[:,:,None]
    if evening:
        # 夕映えは時刻の下に集め、数字の下は落ち着いた色にする。
        t=y+4*np.sin(x/68)+2*noise(3,7)
        img=ramp(t,[(0,'153763'),(90,'305b99'),(165,'5074aa'),(236,'686797'),
                    (260,'8a759d'),(272,'ecbdc5'),(280,'ffdfbf'),(294,'ffa45e'),
                    (307,'ff783d'),(319,'cb4c44'),(335,'733b57'),(370,'412f52'),
                    (435,'221f40'),(520,'10132d')])
        # 細い巻雲と地平線の遠い霞
        mist=noise(4,52)+.49*noise(11,135)+.29*noise(32,290)
        cloud=haze((mist-.44)*.65)*haze(np.exp(-((y-279)/42)**2))
        img+=cloud*np.array([36,17,3])
        img+=haze(np.exp(-((x-110)/68)**2-((y-298)/22)**2))*[26,35,17]
        for i,(base,amp,col) in enumerate([(309,10,[143,66,84]),(317,8,[91,49,78]),(325,7,[63,42,70])]):
            ridge=base-amp*(np.abs(x-110)/110)**1.6+noise(8,1)*2+noise(31,1)*.9+noise(100,1)*.52
            alpha=haze((y-ridge)/2+.5)*haze((370-y)/50)*.72
            img=img*(1-alpha)+alpha*col
    else:
        img=ramp(y,[(0,'087adc'),(92,'1993ed'),(151,'2298ed'),(229,'1182de'),
                    (286,'35a6f1'),(330,'278cd9'),(418,'1358b2'),(519,'083780')])
        img+=haze(np.exp(-((x-182)/116)**2-((y-156)/190)**2))*[23,14,2]
        img+=haze((noise(5,24)+.45*noise(12,67)-.5)*.37)*[11,8,3]
    img+=rng.normal(0,.85,(520,212,1))
    rgb=Image.fromarray(np.uint8(np.clip(img,0,255)))
    tile=rgb.quantize(colors=256)
    pal=bytes(tile.getpalette()).ljust(768,b'\0')
    return struct.pack('<I',10|(212<<10)|(520<<21))+b''.join(bytes([b,g,r,255]) for r,g,b in zip(pal[::3],pal[1::3],pal[2::3]))+tile.tobytes()


def build(maker,source):
    sys.path.insert(0,str(maker/'watchface-tool'))
    from watchface_tool import facebin
    raw=source.read_bytes()
    base=facebin.unpack_face(raw)
    assert base['face_id']=='836419412'
    files=lua_files(raw)
    prefix='_lua/band11steps/'
    main=prefix+'band11steps.lua'
    s=files[main].decode()
    def change(a,b):
        nonlocal s
        assert s.count(a)==1
        s=s.replace(a,b)
    for name in ('day','evening'):
        data=sky(name=='evening')
        assert len(data)==len(files[prefix+name+'.bin'])
        files[prefix+'clear'+name+'.bin']=data
    change('picture()("scrim",0,0)','local scrim=picture()')
    change('    body(object,x,y)','''    local skyname=band
    if weather_raw==0 and band~="night" then skyname="clear"..band end
    if skyname=="clearevening" and object=="sol" then
        -- 日没前の60分間、季節の景色の間に日が沈む。
        local p=math.max(0,math.min(1,1-left/60))
        x,y=math.floor(49+15*p),math.floor(237+19*p)
    end
    body(object,x,y)''')
    change('    if band ~= last_band then\n        sky:set {src = SCRIPT_PATH .. band .. ".bin"}\n        update_tint(band)\n        last_band = band','''    if skyname ~= last_band then
        sky:set {src = SCRIPT_PATH .. skyname .. ".bin"}
        if skyname=="clearevening" then
            scrim()
            update_tint("day")
        else
            scrim("scrim",0,0)
            update_tint(band)
        end
        last_band = skyname''')
    files[main]=s.encode()
    entries=sorted(files.items())
    data=facebin.pack_face(entries,base['preview_bgra'],'Sky Light 413','836419413',base['recs'],has_aod=True,sentinel_idx=sorted(files).index(main))
    check=facebin.unpack_face(data)
    assert check['has_aod'] and check['face_id']=='836419413' and check['recs']==base['recs'] and lua_files(data)==files
    out=ROOT/'build/sky413'
    out.mkdir(parents=True,exist_ok=True)
    (out/'band11-sky-413.face').write_bytes(data)
    print(len(data))

if __name__=='__main__':
    build(Path(sys.argv[1]),Path(sys.argv[2]))
