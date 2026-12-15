"""季節の部品を天候別に生成し、描画時に適切な色と位置を選ぶ。"""
import struct
from PIL import Image

PREFIX="_lua/band11steps/"
TONES={"day":(1,1,0), "night":(.8,.88,0), "evening":(.90,1,0),
       "partly":(.94,1,0), "overcast":(.92,.76,0), "rain":(.87,1.13,0), "snow":(1,.78,.18)}
SELECT='''
local function seasonal_art(month, weather, layer, band)
    local tone
    if weather==0 then tone=band
    elseif layer=="partly" then tone=band=="evening" and "evening" or "partly"
    elseif layer=="overcast" or layer=="rain" or layer=="snow" then tone=layer end
    if not tone then return nil,0,0 end
    local pos=season_offsets[month]
    return "fl"..tone..month,pos[1],pos[2]
end
'''

def palette(src,gain,saturation,white):
    result=bytearray(src)
    for i in range(0,1024,4):
        blue,green,red=src[i:i+3]
        grey=.3*red+.59*green+.11*blue
        for j in range(i,i+3):
            val=(grey+(src[j]-grey)*saturation)*gain
            result[j]=max(0,min(255,round(val*(1-white)+white*255)))
    return result

def adapt(files, yuzu):
    offsets=[]
    for month in range(1,13):
        data=files.pop(f'{PREFIX}leaf{month}.bin')
        if month == 12:
            # 右寄せの柚子は余白を含めて配置し、輪郭の半透明部分を保つ。
            data=yuzu
            header,pixels=data[:4],data[1028:]
            offsets.append('{108,267}')
        else:
            assert struct.unpack_from('<I',data)[0]==10|(212<<10)|(58<<21)
            indices=Image.frombytes('L',(212,58),data[1028:])
            l,t,r,b=indices.point(list(data[7:1028:4])).getbbox()
            l-=l%4
            r=(r+3)//4*4
            pixels=indices.crop((l,t,r,b)).tobytes()
            offsets.append('{%d,%d}'%(l,264+t))
            header=struct.pack('<I',10|((r-l)<<10)|((b-t)<<21))
        for tone,settings in TONES.items():
            files[f'{PREFIX}fl{tone}{month}.bin']=header+palette(data[4:1028],*settings)+pixels
    key=PREFIX+'band11steps.lua'
    lua=files[key].decode()
    old='leaves(weather_raw==0 and ("leaf"..season) or nil,0,264)'
    assert lua.count(old)==1 and lua.count('local leaves = picture()')==1
    lua=lua.replace('local leaves = picture()', 'local leaves = picture()\nlocal season_offsets={'+','.join(offsets)+'}\n'+SELECT)
    files[key]=lua.replace(old,'leaves(seasonal_art(season,weather_raw,previous,band))').encode()
