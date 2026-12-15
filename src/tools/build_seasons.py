"""python3 src/tools/build_seasons.py <miband11-watchface-maker>  季節版の生成と表示確認"""
import sys,subprocess,tempfile,datetime
from pathlib import Path
from PIL import Image,ImageDraw
from build_faceb_aod import lua_files,ROOT
from faceb_native_aod import records
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/"watchface-tool"))
from watchface_tool import build,facebin

from weather_seasons import adapt
from daily_stand import add_daily_stand
face_id='836419406'
out=ROOT/'build/seasons'
subprocess.run([sys.executable,ROOT/'src/tools/build_sky.py','--seasons'],check=True)
sim=next((ROOT/'build').glob('watchsim-*/build/cmake/sim_server'))
files={p.relative_to(out).as_posix():p.read_bytes() for p in (out/'_lua/band11steps').iterdir() if p.suffix in ('.lua','.bin')}
cases=[
 ('spring',4,8,8,10,0,17,1820,38,5,5,30,18,10),
 ('summer',7,18,12,24,0,24,8500,45,5,4,40,18,55),
 ('autumn',11,3,15,24,0,19,6620,52,21,6,5,16,45),
 ('winter',1,20,16,20,0,6,13665,92,31,6,48,16,55),
 ('crescent',4,21,19,18,0,14,7830,67,23,5,20,18,20),
 ('quarter',7,21,20,35,0,23,13665,73,28,4,40,18,55),
 ('full',10,26,21,38,0,12,8124,64,31,5,54,16,54),
 ('waning',12,3,5,28,0,3,125,57,0,6,35,16,28),
 ('storm',7,18,12,24,4,24,8500,45,5,4,40,18,55),
 ('cloud',4,8,8,10,1,17,1820,38,5,5,30,18,10),
 ('cloud-dusk',11,3,16,24,1,16,6620,52,21,6,5,16,45),
 ('cloud-night',12,12,18,19,1,13,13665,57,23,6,40,16,28),
 ('overcast',12,10,13,42,2,12,4630,70,15,6,39,16,28),
 ('fog',12,10,7,15,18,6,312,36,2,6,39,16,28),
 ('rain',12,10,8,25,3,11,1280,46,8,6,39,16,28),
 ('snow',12,10,7,42,6,1,312,74,2,6,39,16,28),
 ('dusk',12,10,16,22,0,14,7215,76,30,6,39,16,28),
 ('wisteria',5,10,13,32,2,21,4830,55,21,4,43,18,37),
 ('hydrangea',6,12,8,25,3,19,1280,46,8,4,25,19,0),
 ('maple',11,13,16,8,1,14,6620,68,22,6,15,16,36)]
def render(files,case,locale='ja_JP',taps=()):
    name,month,day,h,m,w,temp,steps,score,active,rh,rm,sh,sm=case
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for key,data in files.items():
            # WatchSimの比較用コピーにのみ、短いタップを再現する関数を公開。
            if taps and key.endswith('.lua'):
                data=data.replace(b'obj:onevent(lvgl.EVENT.SHORT_CLICKED,function()',b'local function activate()').replace(
                    b'    end)\nend\ntap_area',b'    end\n    obj:onevent(lvgl.EVENT.SHORT_CLICKED,activate)\n    _G[kind.."_trigger"]=activate\nend\ntap_area')
            (folder/('main.lua'  if key.endswith('.lua') else Path(key).name)).write_bytes(data)
        script=folder/'date.lua'
        wd=datetime.date(2026,month,day).isoweekday()%7+1
        script.write_text('os.setlocale=function() return "%s" end\nos.date=function() return {year=2026,month=%d,day=%d,wday=%d,hour=%d,min=%d} end'%(locale,month,day,wd,h,m))
        cmds=[f'DOFILE {script}']
        for k,v in dict(weatherCurrentSunRiseHour=rh,weatherCurrentSunRiseMinute=rm,weatherCurrentSunSetHour=sh,weatherCurrentSunSetMinute=sm,weatherCurrentWeather=w,weatherCurrentTemperature=temp,weatherCurrentUVIndex=2 if h<17 else 0,weatherCurrentChanceOfRain=80 if w==3 else 0,healthStandCount=min(12,max(0,h-6)),healthStandTarget=12,weatherTodayTemperatureMin=6,weatherTodayTemperatureMax=19,healthPressureIndex=68 if w==4 else 28,healthStepCount=steps,healthStepTarget=7000,healthExerciseDuration=active,healthExerciseTarget=30,healthMiscSevenDaysVitalityValue=score,systemStatusBattery=78,timeMinute=m).items():
            cmds.append(f'INJECT_INT {k} {v}')
        cmds.append('INJECT healthSleepDuration '+('1280' if name=='full' else '1873'))
        if taps:
            button=folder/'button.lua'
            button.write_text(' '.join(k+'_trigger()' for k in taps))
            cmds.extend(['TICK 80',f'DOFILE {button}'])
        run=subprocess.run([sim,folder,tmp+'/','0'],input=('\n'.join(cmds+['TICK 80','FRAME','QUIT'])+'\n').encode(),capture_output=True,check=True)
        head,sep,body=run.stdout.partition(b'FRAME 440960\n')
        assert sep and b'error' not in head.lower(),(head[:400],run.stderr[:400])
        frame=Image.frombytes('RGBA',(212,520),body[:440960]).convert('RGB')
        mask=Image.new('L',frame.size)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,211,519),106,fill=255)
        frame.putalpha(mask)
        return frame

aod=records(facebin,files)
from season_assets import save
with Image.open(ROOT/'assets/faceb/months/yuzu.png') as yuzu:
    assert yuzu.size == (104,52)
    save(out/'yuzu.bin',yuzu)
adapt(files,(out/'yuzu.bin').read_bytes())
add_daily_stand(files,out)
render(files,cases[0]).save(out/'preview.png')
entries=sorted(files.items())
idx,=[i for i,(key,_) in enumerate(entries) if key.endswith('.lua')]
data=facebin.pack_face(entries,build.preview_bgra(out/'preview.png'),'Sky Stand 406',face_id,aod,has_aod=True,sentinel_idx=idx)
decoded=facebin.unpack_face(data)
assert decoded['has_aod'] and decoded['recs']==aod and decoded['files']==entries and decoded['face_id']==face_id
assert len(data)<=4180675 and lua_files(data)==files
print(len(data),len(files))
files=lua_files(data)
for case in cases:
    render(files,case).save(out/(case[0]+'.png'))
afternoon=('walk',12,15,15,12,0,18,2450,68,18,6,15,16,40)
render(files,afternoon).save(out/'walk.png')
render(files,afternoon,taps=('weather','steps')).save(out/'taps.png')
for m in range(1,13):
    h = [10,9,14,8,11,13,9,12,14,15,10,16][m-1]
    temp = [7,10,15,17,22,23,24,31,25,21,16,9][m-1]
    case=(f'm{m}',m,8,h,12,0,temp,1820 if m%2 else 8500,45,5,6,15,17,0)
    render(files,case).save(out/f'm{m:02}.png')
    render(files,(f'n{m}',m,8+m,20,12,*case[5:])).save(out/f'n{m:02}.png')
for lang in ['en_US','zh_CN','zh_TW']:
    render(files,cases[1],lang).save(out/(lang+'.png'))
(out/'band11-health-sky.face').write_bytes(data)
