local function picture()
    local obj=lvgl.Image(root,{x=0,y=0})
    obj:clear_flag(lvgl.FLAG.CLICKABLE)
    obj:add_flag(lvgl.FLAG.HIDDEN)
    local last
    return function(name,x,y)
        if name then
            if last~=name then obj:set {src=SCRIPT_PATH..name..".bin"} end
            obj:set {x=x,y=y}
            obj:clear_flag(lvgl.FLAG.HIDDEN)
        else obj:add_flag(lvgl.FLAG.HIDDEN) end
        last=name
    end
end
local function rect(x,y,w,h,r,color,opa)
    local obj=lvgl.Object(root,{x=x,y=y,w=w,h=h,radius=r,border_width=0,pad_all=0,bg_color=color,bg_opa=opa})
    obj:clear_flag(lvgl.FLAG.CLICKABLE)
    return obj
end
local function chars(prefix,str)
    local result={}
    for i=1,#str do result[i]=prefix..string.byte(str,i) end
    return result
end
-- パーツの幅と原画の字間から横位置を算出。各画像は一度だけ生成する。
local function row(maximum)
    local slots={}
    for i=1,maximum do slots[i]=picture() end
    return function(parts,center,y,spacing)
        local width=0
        for _,key in ipairs(parts) do width=width+widths[key] end
        width=width+spacing*(#parts-1)
        local x=math.floor(center-width/2+0.5)
        for i,slot in ipairs(slots) do
            local key=parts[i]
            slot(key,x,y)
            if key then x=x+widths[key]+spacing end
        end
        return width
    end
end
picture()("scrim",0,0)
local water=rect(0,520,212,1,0,"#216949",255)
local weather_icon,weather_name=picture(),picture()
local temperature=row(5)
local time_text,date_text=row(5),row(5)
local weekday=picture()
local ring=picture()
local score_text=row(5)
local stress_dot=rect(61,275,8,8,5,"#aaaaaa",255)
local stress_word=picture()
picture()("iheart",112,324)
local heart_text=row(3)
local unit=picture()
picture()("ifoot",115,368)
picture()("steps",137,357)
rect(115,389,76,6,3,"#8fd3ff",51)
local progress=rect(115,389,1,6,3,"#8fd3ff",255)
local bat_icon=picture()
local bat_text=row(4)
local function capsule(y,opa)
    local bg=rect(0,y,1,35,17,"#000000",opa)
    local dot=rect(0,y+13,8,8,4,"#ffffff",255)
    local text=picture()
    return function(name,color)
        if not name then
            bg:add_flag(lvgl.FLAG.HIDDEN); dot:add_flag(lvgl.FLAG.HIDDEN); text()
            return
        end
        local w=widths[name]+35
        local x=(212-w)//2
        bg:set {x=x,w=w}; dot:set {x=x+9,bg_color=color}
        bg:clear_flag(lvgl.FLAG.HIDDEN); dot:clear_flag(lvgl.FLAG.HIDDEN)
        text(name,x+23,y+3)
    end
end
local weather_hint,health_hint=capsule(105,135),capsule(407,150)
local v={}
local current_hour,current_band
local function metrics()
    local icon=({partly="Cloud",overcast="Cloud",rain="Rain",snow="Snow",thunder="Thunder",fog="Haze"})[previous]
    local name=previous or (weather_raw==0 and "clear" or "unknown")
    if name=="clear" then icon=current_band=="night" and "Moon" or "Sun" end
    local digits=chars("t",tostring(v.temp or "--"))
    -- 数字列は ASCII。負号と度記号は生成済み画像のキーを直接使う。
    if v.temp and v.temp<0 then digits[1]="t8722" end
    digits[#digits+1]="t176"
    local tw=1-#digits
    for _,key in ipairs(digits) do tw=tw+widths[key] end
    local wxwidth=widths["w"..name]
    local compact=tw+wxwidth+(icon and 46 or 0)+6>200
    if compact then
        tw=1-#digits
        for i,key in ipairs(digits) do
            digits[i]="u"..string.sub(key,2)
            tw=tw+widths[digits[i]]
        end
    end
    local left=(212-(icon and 46 or 0)-tw-6-wxwidth)//2
    weather_icon(icon and "i"..icon,left,54)
    local tx=left+(icon and 46 or 0)
    temperature(digits,tx+tw/2,compact and 54 or 44,-1)
    weather_name("w"..name,tx+tw+6,58)
    ring("ring"..math.min(100,v.week or 0),14,300)
    local score=tostring(v.week or "--")
    local prefix=({"s","s","m","n","q"})[#score]
    local height=({s=62,m=46,n=36,q=30})[prefix]
    score_text(chars(prefix,score),62,348-height//2,0)
    local s=v.stress
    local cat=not s and 0 or s<40 and 1 or s<60 and 2 or s<80 and 3 or 4
    stress_dot:set {bg_color=({"#aaaaaa","#c9adff","#ffe07a","#ffb46e","#ff9a9a"})[cat+1]}
    local sx=(212-widths["str"..cat]-14)//2
    stress_dot:set {x=sx}; stress_word("str"..cat,sx+14,265)
    local heart=chars("h",tostring(v.hr or "--"))
    local hw=0
    for _,key in ipairs(heart) do hw=hw+widths[key] end
    heart_text(heart,131+hw/2,314,0); unit("bpm",math.min(212-widths.bpm,133+hw),hw>48 and 345 or 328)
    local stepw=v.steps and math.min(76,math.floor(76*v.steps/(v.target or 8000)+0.5)) or 0
    if stepw>0 then progress:set {w=stepw}; progress:clear_flag(lvgl.FLAG.HIDDEN)
    else progress:add_flag(lvgl.FLAG.HIDDEN) end
    local b=v.battery or 0
    local level=b>50 and 0 or b>20 and 1 or 2
    local fill=({"#216949","#77601e","#843a36"})[level+1]
    local height=math.floor(96*b/100+0.5)
    water:set {y=520-height,h=math.max(height,1),bg_color=fill,bg_opa=height>0 and 255 or 0}
    local parts=chars("b"..level,tostring(v.battery or "--").."%")
    local bw=0
    for _,key in ipairs(parts) do bw=bw+widths[key] end
    local icon="ibat"..level
    local left=(212-widths[icon]-5-bw)//2
    bat_icon(icon,left,460)
    bat_text(parts,left+widths[icon]+5+bw/2,453,0)
    if v.rain and v.rain>=50 then weather_hint("rainhint","#8fd3ff")
    elseif v.low and v.low<=5 then weather_hint("cold","#b9d4ff")
    elseif current_band=="day" and v.uv and v.uv>=6 then weather_hint("uv","#ffc46e")
    else weather_hint() end
    if current_hour and (current_hour>=22 or current_hour<5) then health_hint("bed","#c9adff")
    elseif s and s>=60 then health_hint("relax","#ffb46e")
    elseif v.sleep and v.sleep<6 then health_hint("sleep","#c9adff")
    else health_hint() end
end
local fields={
    {"weatherCurrentTemperature","temp",-90,80},{"healthHeartRate","hr",1,255},
    {"healthPressureIndex","stress",0,100},{"healthStepCount","steps",0,999999},
    {"healthStepTarget","target",1,999999},{"healthMiscSevenDaysVitalityValue","week",0,99999},
    {"healthSleepDuration","sleep",0,24},{"weatherCurrentUVIndex","uv",0,30},
    {"weatherCurrentChanceOfRain","rain",0,100},{"weatherTomorrowTemperatureMin","low",-90,80},
    {"systemStatusBattery","battery",0,100}}
for _,f in ipairs(fields) do
    dataman.subscribe(f[1],root,function(_,raw)
        local n=type(raw)=="number" and raw<2147483647 and raw//256
        v[f[2]]=n and n>=f[3] and n<=f[4] and n or nil
        metrics()
    end)
end
local function calendar(t,band)
    current_hour,current_band=t.hour,band
    local clock=chars("c",string.format("%02d:%02d",t.hour,t.min))
    local width=0
    for _,key in ipairs(clock) do width=width+widths[key] end
    time_text(clock,106,176,math.min(-4,(208-width)//4))
    local date=chars("d",t.month.."/"..t.day)
    local dw=0
    for _,key in ipairs(date) do dw=dw+widths[key] end
    local day="wd"..t.wday
    local x=(212-dw-4-widths[day])//2
    date_text(date,x+dw/2,143,0); weekday(day,x+dw+4,143)
    metrics()
end
