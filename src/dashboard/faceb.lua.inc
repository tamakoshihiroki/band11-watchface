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
local function parts_width(parts)
    local width=0
    for _,key in ipairs(parts) do width=width+widths[key] end
    return width
end
-- パーツの幅と原画の字間から横位置を算出。各画像は一度だけ生成する。
local function row(maximum)
    local slots={}
    for i=1,maximum do slots[i]=picture() end
    return function(parts,center,y,spacing)
        local width=parts_width(parts)+spacing*(#parts-1)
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
local weather_icon,weather_name=picture(),picture()
local temperature=row(5)
local celsius=picture()
local hour_text,minute_text=row(2),row(2)
picture()("c58",95,185)
local month_text,day_text=row(2),row(2)
picture()("d47",60,150)
local weekday=picture()
local ring=picture()
local score_text=row(5)
picture()("ifoot",103,333)
local steps_text=row(7)
rect(105,367,89,6,3,"#8fd3ff",51)
local progress=rect(105,367,1,6,3,"#8fd3ff",255)
picture()("iheart",107,390)
local heart_text=row(3)
local unit=picture()
picture()("ibat",78,479)
local bat_text=row(3)
local function capsule(y,opa,slots)
    local bg=rect(0,y,1,35,17,"#000000",opa)
    local dot=rect(0,y+13,8,8,4,"#ffffff",255)
    local text=row(slots)
    return function(name,color)
        if not name then
            bg:add_flag(lvgl.FLAG.HIDDEN); dot:add_flag(lvgl.FLAG.HIDDEN); text({},0,y,0)
            return
        end
        local parts=type(name)=="table" and name or {name}
        local w=35
        for _,key in ipairs(parts) do w=w+widths[key] end
        local x=(212-w)//2
        bg:set {x=x,w=w}; dot:set {x=x+9,bg_color=color}
        bg:clear_flag(lvgl.FLAG.HIDDEN); dot:clear_flag(lvgl.FLAG.HIDDEN)
        text(parts,x+23+(w-35)/2,y+3,0)
    end
end
local weather_hint,health_hint=capsule(105,135,1),capsule(439,150,5)
local v={}
local current_hour,current_band
local function metrics()
    local icon=({overcast="Cloud",rain="Rain",snow="Snow",thunder="Thunder",fog="Haze"})[previous]
    local name=previous or (weather_raw==0 and "clear" or "unknown")
    if name=="partly" then icon=current_band=="night" and "CloudMoon" or "CloudSun" end
    if name=="clear" then icon=current_band=="night" and "Moon" or "Sun" end
    if widths["w"..name]<=73 then
        local digits=chars("tempdigit",tostring(v.temp or "--"))
        weather_icon(icon and "small"..icon,13,57)
        temperature(digits,111-27*#digits/2,48,0)
        celsius("celsius",114,52)
        weather_name("w"..name,math.min(146,200-widths["w"..name]),58)
    else
        local digits=chars("t",tostring(v.temp or "--"))
        -- 数字列は ASCII。負号と度記号は生成済み画像のキーを直接使う。
        if v.temp and v.temp<0 then digits[1]="t8722" end
        local unitw=3+widths.celsius
        local tw=1-#digits
        for _,key in ipairs(digits) do tw=tw+widths[key] end
        local wxwidth=widths["w"..name]
        local compact=tw+unitw+wxwidth+(icon and 46 or 0)+6>200
        if compact then
            tw=1-#digits
            for i,key in ipairs(digits) do
                digits[i]="u"..string.sub(key,2)
                tw=tw+widths[digits[i]]
            end
        end
        local left=(212-(icon and 46 or 0)-tw-unitw-6-wxwidth)//2
        weather_icon(icon and "i"..icon,left,54)
        local tx=left+(icon and 46 or 0)
        temperature(digits,tx+tw/2,compact and 54 or 44,-1)
        celsius("celsius",tx+tw+3,compact and 57 or 50)
        weather_name("w"..name,tx+tw+unitw+6,58)
    end
    ring("ring"..math.min(100,v.week or 0),6,324)
    local score=tostring(v.week or "--")
    local prefix=({"s","s","m","n","q"})[#score]
    local height=({s=62,m=46,n=36,q=30})[prefix]
    score_text(chars(prefix,score),54,372-height//2,0)
    local s=v.stress
    local steps=tostring(v.steps or "--")
    if #steps>3 then steps=steps:sub(1,-4)..","..steps:sub(-3) end
    local parts=chars("step",steps)
    if parts_width(parts)>72 then
        parts=chars(#steps==7 and "smallstep" or "narrowstep",steps)
    end
    steps_text(parts,134+parts_width(parts)/2,330,0)
    local heart=chars("b",tostring(v.hr or "--"))
    local hw=0
    for _,key in ipairs(heart) do hw=hw+widths[key] end
    heart_text(heart,129+hw/2,382,0); unit("bpm",131+hw,385)
    local stepw=v.steps and math.min(89,math.floor(89*v.steps/(v.target or 8000)+0.5)) or 0
    if stepw>0 then progress:set {w=stepw}; progress:clear_flag(lvgl.FLAG.HIDDEN)
    else progress:add_flag(lvgl.FLAG.HIDDEN) end
    bat_text(chars("b",tostring(v.battery or "--")),103.5,480,0)
    weather_hint(select_weather_hint(current_hour,current_band,v))
    if current_hour and current_hour>=18 and v.sleep and v.sleep<6 then health_hint("sleep","#c9adff")
    elseif current_hour and (current_hour>=22 or current_hour<5) then health_hint("bed","#c9adff")
    elseif s and s>=60 then health_hint("relax","#ffb46e")
    elseif v.steps and v.target and v.target>v.steps and v.target-v.steps<=500 then
        local parts={"leftprefix"}
        for _,digit in ipairs(chars("left",tostring(v.target-v.steps))) do
            parts[#parts+1]=digit
        end
        parts[#parts+1]="leftunit"
        health_hint(parts,"#8fd3ff")
    else health_hint() end
end
local fields={
    {"weatherCurrentTemperature","temp",-90,80},{"healthHeartRate","hr",1,255},
    {"healthPressureIndex","stress",0,100},{"healthStepCount","steps",0,999999},
    {"healthStepTarget","target",1,999999},{"healthMiscSevenDaysVitalityValue","week",0,99999},
    {"healthSleepDuration","sleep",0,24},{"weatherCurrentUVIndex","uv",0,30},
    {"weatherCurrentChanceOfRain","rain",0,100},{"weatherTodayTemperatureMax","high",-90,80},
    {"systemStatusBattery","battery",0,100}}
for _,f in ipairs(fields) do
    dataman.subscribe(f[1],root,function(_,raw)
        local n=type(raw)=="number" and raw<2147483647 and raw//256
        v[f[2]]=n and n>=f[3] and n<=f[4] and n or nil
        metrics()
    end)
end
local function calendar(t,band)
    -- 夜空と雷雨は素材自体が暗いので、夜間の追加の暗幕だけを外す。
    if band=="night" and (not previous or previous=="thunder") then
        tint:add_flag(lvgl.FLAG.HIDDEN)
    else
        tint:clear_flag(lvgl.FLAG.HIDDEN)
    end
    current_hour,current_band=t.hour,band
    local function clock_pair(draw,value,x)
        local parts=chars("c",string.format("%02d",value))
        local spacing=math.min(-4,97-widths[parts[1]]-widths[parts[2]])
        draw(parts,x+48.5,185,spacing)
    end
    clock_pair(hour_text,t.hour,0)
    clock_pair(minute_text,t.min,115)
    month_text(chars("d",string.format("%02d",t.month)),45,150,0)
    day_text(chars("d",string.format("%02d",t.day)),87,150,0)
    weekday("wd"..t.wday,106,150)
    metrics()
end
