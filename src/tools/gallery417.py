"""417版の配布ファイルを展開し、WatchSimで各言語のREADME用サンプルを出力。"""
import subprocess, tempfile, datetime
from pathlib import Path
from PIL import Image, ImageDraw
from build_faceb_aod import lua_files, ROOT

sim=next((ROOT/'build').glob('watchsim-*/build/cmake/sim_server'))
cases=[
 ('spring',4,8,8,10,0,17,1820,38,5,5,30,18,10),
 ('crescent',4,21,19,18,0,14,7830,67,23,5,20,18,20),
 ('quarter',7,21,20,35,0,23,13665,73,28,4,40,18,55),
 ('full',10,26,21,38,0,12,8124,64,31,5,54,16,54),
 ('waning',12,3,5,28,0,3,125,57,0,6,35,16,28),
 ('storm',7,18,12,24,4,24,8500,45,5,4,40,18,55),
 ('fog',12,10,7,15,18,6,312,36,2,6,39,16,28),
 ('rain',12,10,8,25,3,11,1280,46,8,6,39,16,28),
 ('snow',12,10,7,42,6,1,312,74,2,6,39,16,28),
 ('dusk',12,10,16,22,0,14,7215,76,30,6,39,16,28),
 ('wisteria',5,10,13,32,2,21,4830,55,21,4,43,18,37),
 ('hydrangea',6,12,8,25,3,19,1280,46,8,4,25,19,0),
 ('maple',11,13,16,8,1,14,6620,68,22,6,15,16,36)]
def render(files,case,locale='ja_JP',taps=(),overrides=None):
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
        for k,v in dict(weatherCurrentSunRiseHour=rh,weatherCurrentSunRiseMinute=rm,weatherCurrentSunSetHour=sh,weatherCurrentSunSetMinute=sm,weatherCurrentWeather=w,weatherCurrentTemperature=temp,weatherCurrentUVIndex=2 if h<17 else 0,weatherCurrentChanceOfRain=80 if w==3 else 0,healthMiscTodayVitalityValue=12,healthStandCount=min(12,max(0,h-6)),healthStandTarget=12,weatherTodayTemperatureMin=6,weatherTodayTemperatureMax=19,healthPressureIndex=68 if w==4 else 28,healthStepCount=steps,healthStepTarget=7000,healthExerciseDuration=active,healthExerciseTarget=30,healthMiscSevenDaysVitalityValue=score,systemStatusBattery=78,timeMinute=m).items():
            if overrides: v=overrides.get(k,v)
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


def gallery():
    samples = {c[0]:c for c in cases}
    for name,h,m in [('sunset55',17,15),('sunset10',18,0),('afterglow',18,20)]:
        samples[name]=(name,4,8,h,m,0,16,5300,65,19,5,30,18,10)
    for name in ('walk','taps','vitality','stand'):
        samples[name]=(name,12,15,15,12,0,18,2450,68,18,6,15,16,40)
    for name,steps,score in [('walked',7250,68),('all',8320,112)]:
        samples[name]=(name,12,15,19,12,0,12,steps,score,18,6,15,16,40)
    for m in range(1,13):
        h=[10,9,14,8,11,13,9,12,14,15,10,16][m-1]
        temp=[7,10,15,17,22,23,24,31,25,21,16,9][m-1]
        name=f'm{m:02}'
        samples[name]=(name,m,8,h,12,0,temp,1820 if m%2 else 8500,45,5,6,15,17,0)
    assert len(samples)==34
    return samples


taps_by_case={'taps':('weather','steps'),'stand':('stand',),'vitality':('vitality',),'walked':('steps',)}
locales={'zh-CN':'zh_CN','zh-TW':'zh_TW','en':'en_US','':'ja_JP'}


if __name__=='__main__':
    raw=(ROOT/'build/aod417/band11-health-sky.face').read_bytes()
    assert raw[40:49]==b'836419417'
    files=lua_files(raw)
    for language,locale in locales.items():
        out=ROOT/'docs/band11-gallery/836419417'/language
        out.mkdir(parents=True,exist_ok=True)
        for name,case in gallery().items():
            render(files,case,locale,taps_by_case.get(name,())).save(out/(name+'.png'))
        print(locale, len(gallery()),flush=True)
