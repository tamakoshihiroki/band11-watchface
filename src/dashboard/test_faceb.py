"""梱包済みの案Bを展開し、原画と同じ入力で描画する。"""
import sys
import struct
import subprocess
import tempfile
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw

root = Path(__file__).resolve().parents[2]
out = root / "build/face-b"
package = Path(sys.argv[1]) if len(sys.argv)>1 else out / "band11-face-b-rain.face"
out = package.resolve().parent
data = package.read_bytes()
sim = next((root/"build").glob("watchsim-*/build/cmake/sim_server"))
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    count, table = struct.unpack_from("<II",data,0xd8)
    for i in range(count):
        _,_,offset,size = struct.unpack_from("<IIII",data,table+16*i)
        block = data[offset:offset+size]
        header = 20+block[3]
        name = Path(block[20:header].decode()).name
        if name in ("day.bin", "evening.bin", "night.bin"):
            assert struct.unpack_from("<I", block, header)[0] == 10 | (212 << 10) | (520 << 21)
            assert len(block) - header == 4 + 1024 + 212*520
        if name.endswith(".lua"):
            (folder/"main.lua").write_bytes(b"utf8=nil\n"+block[header:])
        else:
            (folder/name).write_bytes(block[header:])
    script = folder/"date.lua"
    script.write_text('os.date=function() return {year=2026,month=11,day=15,wday=1,hour=10,min=9} end')
    commands = [f"DOFILE {script}","INJECT_INT timeMinute 9"]
    for k,v in [("weatherCurrentWeather",0),("weatherCurrentTemperature",18),("weatherCurrentUVIndex",7),
                ("healthSleepDuration",5),("healthStandCount",6),("healthStandTarget",12),("healthPressureIndex",28),
                ("healthStepCount",6842),("healthStepTarget",8000),("healthMiscSevenDaysVitalityValue",18),
                ("systemStatusBattery",78)]:
        commands.append(f"INJECT_INT {k} {v}")
    commands += ["TICK 80","FRAME"]
    tests = [("healthPressureIndex",80,(0,431,212,466)),("healthPressureIndex",28,(0,431,212,466)),("healthMiscSevenDaysVitalityValue",120,(6,324,102,420)),
             ("weatherCurrentTemperature",-3,(0,46,212,103)),("systemStatusBattery",15,(82,481,127,505)),
             ("systemStatusBattery",100,(82,481,127,505)),("systemStatusBattery",0,(82,481,127,505)),
             ("weatherCurrentWeather",3,(0,46,212,103)),("healthStepCount",0,(134,330,208,362))]
    if (folder/"standup.bin").exists():
        tests.extend([("healthStandCount",12,(103,376,199,418)),
                      ("healthStandTarget",16,(105,412,194,418)),
                      ("healthStandCount",0,(103,376,199,418))])
    for k,v,_ in tests: commands.extend([f"INJECT_INT {k} {v}","TICK 80","FRAME"])
    script2=folder/"evening.lua"
    script2.write_text('os.date=function() return {year=2026,month=12,day=10,wday=5,hour=16,min=23} end')
    commands.append(f"DOFILE {script2}")
    for k,v in [("weatherCurrentSunRiseHour",6),("weatherCurrentSunRiseMinute",39),
                ("weatherCurrentSunSetHour",16),("weatherCurrentSunSetMinute",28),
                ("weatherCurrentWeather",1),("weatherCurrentTemperature",8),("healthPressureIndex",28),
                ("healthStandCount",10),("healthMiscSevenDaysVitalityValue",25),("systemStatusBattery",92),
                ("healthSleepDuration",7),("healthStepCount",4400),("timeMinute",23)]:
        commands.append(f"INJECT_INT {k} {v}")
    commands+=["TICK 80","FRAME"]
    commands.extend(["INJECT_INT weatherCurrentWeather 0","TICK 80","FRAME"])
    examples = [("evening-overcast",2),("evening-rain",3),("evening-thunder",4),
                ("evening-snow",6),("evening-fog",18)]
    for _, code in examples:
        commands.extend([f"INJECT_INT weatherCurrentWeather {code}","TICK 80","FRAME"])
    run=subprocess.run([sim,folder,tmp+"/","0"],input=("\n".join(commands+["QUIT"])+"\n").encode(),capture_output=True,check=True)
    frames=[Image.frombytes("RGBA",(212,520),part[:440960]).convert("RGB") for part in run.stdout.split(b"FRAME 440960\n")[1:]]
    assert len(frames)==len(tests)+3+len(examples),run.stderr[-2000:]
    mask=Image.new("L",(212,520));ImageDraw.Draw(mask).rounded_rectangle((0,0,211,519),106,fill=255)
    Image.composite(frames[1],Image.new("RGB",mask.size,"#141414"),mask).save(out/"stress-normal.png")
    for (name,_), frame in zip(examples, frames[-len(examples):]):
        Image.composite(frame,Image.new("RGB",mask.size,"#141414"),mask).save(out/(name+".png"))
    frames = frames[:-len(examples)]
    Image.composite(frames[0],Image.new("RGB",mask.size,"#141414"),mask).save(out/"watchsim.png")
    Image.composite(frames[-1],Image.new("RGB",mask.size,"#141414"),mask).save(out/"evening-clear.png")
    Image.composite(frames[-2],Image.new("RGB",mask.size,"#141414"),mask).save(out/"evening-cloud.png")
    for i,(key,_,box) in enumerate(tests):
        if key == "systemStatusBattery":
            changed=ImageChops.difference(frames[i],frames[i+1]).getbbox()
            assert changed and changed[0]>=82 and changed[1]>=481 and changed[2]<=127 and changed[3]<=505,changed
        assert ImageChops.difference(frames[i].crop(box),frames[i+1].crop(box)).getbbox(),(key,run.stderr[-1400:])
    print("案Bの描画・更新 OK",len(data))
    if (folder/"leftprefix.bin").exists():
        # Compare the health hint area only, independently of progress bar updates.
        commands = [f"DOFILE {script}", "INJECT_INT timeMinute 9", "INJECT_INT healthSleepDuration 7",
                    "INJECT_INT healthPressureIndex 28", "INJECT_INT healthStepTarget 7000"]
        for steps in (6499,6500,6620,6999,7000):
            commands.extend([f"INJECT_INT healthStepCount {steps}", "TICK 80", "FRAME"])
        result = subprocess.run([sim,folder,tmp+"/","0"],input=("\n".join(commands+["QUIT"])+"\n").encode(),
                                capture_output=True,check=True)
        crops = [Image.frombytes("RGBA",(212,520),part[:440960]).crop((0,431,212,466)).tobytes()
                 for part in result.stdout.split(b"FRAME 440960\n")[1:]]
        assert len(crops)==5 and crops[0]==crops[4] and len(set(crops))==4
        print("残り501・500・380・1・0歩の表示切替 OK")
