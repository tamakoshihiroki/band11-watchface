"""パッケージを展開して各表示が受信値に反応するか検査する。"""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import struct
from PIL import Image, ImageChops

root = Path(__file__).resolve().parents[2]
out = root / 'build/dashboard'
data = (out / 'band11-dashboard-vitality.face').read_bytes()
cases = [
    ('weatherCurrentWeather', 1, (126,44,186,96)),
    ('weatherCurrentTemperature', 9, (22,40,125,110)),
    ('healthHeartRate',70,(2,269,106,301)), ('healthPressureIndex',36,(106,269,209,301)),
    ('healthStepCount',3608,(106,327,209,358)), ('healthStepTarget',7000,(116,360,200,365)),
    ('healthMiscSevenDaysVitalityValue',0,(22,315,102,348)),
    ('healthMiscSevenDaysVitalityValue',18,(60,300,110,347)),
    ('healthMiscSevenDaysVitalityValue',100,(14,347,110,396)),
    ('healthMiscSevenDaysVitalityValue',120,(22,315,102,348)),
    ('systemStatusBattery',93,(106,397,209,439)),
    ('weatherCurrentUVIndex',7,(36,103,176,127)),
    ('healthPressureIndex',60,(36,449,176,473)),
    ('weatherCurrentTemperature',-3,(22,40,125,110)),
]
with TemporaryDirectory() as temp:
    folder = Path(temp)
    count, table = struct.unpack_from('<II', data, 0xd8)
    for i in range(count):
        _,_,start,size = struct.unpack_from('<IIII',data,table+16*i)
        block = data[start:start+size]
        end = 20+block[3]
        name = Path(block[20:end].decode()).name
        (folder / ('main.lua' if name.endswith('.lua') else name)).write_bytes(block[end:])
    clock = folder / 'test-time.lua'
    clock.write_text('os.date=function() return {year=2026,month=12,day=10,wday=5,hour=15,min=2} end')
    commands = [f'DOFILE {clock}', 'INJECT_INT timeMinute 2','TICK 50','FRAME']
    for key,value,_ in cases:
        commands.extend([f'INJECT_INT {key} {value}', 'TICK 50','FRAME'])
    commands.extend(['TICK 50','FRAME','QUIT'])
    sim = next((root/'build').glob('watchsim-*/build/cmake/sim_server'))
    r = subprocess.run([sim,folder,temp+'/', '0'],input=('\n'.join(commands)+'\n').encode(),capture_output=True,check=True)
    frames = [Image.frombytes('RGBA',(212,520),f[:440960]).convert('RGB') for f in r.stdout.split(b'FRAME 440960\n')[1:]]
    assert len(frames)==len(cases)+2, r.stderr[-1000:]
    for i,(key,_,box) in enumerate(cases):
        assert ImageChops.difference(frames[i].crop(box),frames[i+1].crop(box)).getbbox(), key
    assert frames[9].crop((14,375,110,396)).tobytes()==frames[10].crop((14,375,110,396)).tobytes()
    frames[8].save(out/'preview.png')
    print('個別更新・負の気温・未受信からの復帰 OK',len(data))
