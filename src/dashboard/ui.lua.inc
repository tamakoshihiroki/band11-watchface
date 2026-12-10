local function label(x,y,w,size,text)
    local props = {x=x,y=y,w=w,text=text or "--",text_color="#ffffff",text_align=2}
    local ok, font = pcall(lvgl.Font,"MiSans-Demibold",size)
    if ok and font then props.text_font=font end
    local obj=root:Label(props)
    obj:clear_flag(lvgl.FLAG.CLICKABLE)
    return obj
end
local function image(x,y,name)
    local obj=lvgl.Image(root,{x=x,y=y})
    obj:clear_flag(lvgl.FLAG.CLICKABLE)
    if name then obj:set {src=SCRIPT_PATH..name..".bin"} end
    return obj
end
local function bar(x,y,w,h,color)
    local obj=lvgl.Object(root,{x=x,y=y,w=w,h=h,radius=2,border_width=0,pad_all=0,bg_opa=255,bg_color=color})
    obj:clear_flag(lvgl.FLAG.CLICKABLE)
    return obj
end
local wx=image(126,44)
wx:add_flag(lvgl.FLAG.HIDDEN)
local temp=label(22,40,108,56)
local date=label(47,128,67,20)
local weekday=image(115,128)
local clock=label(0,151,212,80)
local function metric(x,y,key)
    image(x,y,"title_"..key)
    return label(x,y+22,104,25)
end
local heart=metric(2,247,"heart")
local stress=metric(106,247,"stress")
local steps=metric(106,305,"steps")
bar(116,360,84,5,"#344854")
local step_fill=bar(116,360,84,5,"#8fd3ff")
local ring=image(14,300,"ring0")
local vital=label(20,324,84,25)
image(10,349,"title_vital")
local last_ring=0
local battery=metric(106,375,"battery")
bar(116,432,84,5,"#344854")
local battery_fill=bar(116,432,84,5,"#9ef0a9")
local function fill(obj,n)
    if n and n>0 then
        obj:set {w=math.max(1,math.floor(84*math.min(n,1)))}
        obj:clear_flag(lvgl.FLAG.HIDDEN)
    else obj:add_flag(lvgl.FLAG.HIDDEN) end
end
local v={}
local hint=image(36,449)
local uv_hint=image(36,103,"hint_uv")
hint:add_flag(lvgl.FLAG.HIDDEN)
uv_hint:add_flag(lvgl.FLAG.HIDDEN)
local current_hour,current_band,last_hint
local function hints()
    local key
    if current_hour and (current_hour>=22 or current_hour<5) then key="bed"
    elseif v.stress and v.stress>=60 then key="relax"
    elseif v.sleep and v.sleep<6 then key="sleep" end
    if key~=last_hint then
        if key then hint:set {src=SCRIPT_PATH.."hint_"..key..".bin"}; hint:clear_flag(lvgl.FLAG.HIDDEN)
        else hint:add_flag(lvgl.FLAG.HIDDEN) end
        last_hint=key
    end
    if current_band=="day" and v.uv and v.uv>=6 then uv_hint:clear_flag(lvgl.FLAG.HIDDEN)
    else uv_hint:add_flag(lvgl.FLAG.HIDDEN) end
end
local function value(key)
    return v[key] and tostring(v[key]) or "--"
end
local function metrics()
    hints()
    heart:set {text=value("hr")}
    stress:set {text=value("stress")}
    steps:set {text=value("steps")}
    vital:set {text=value("week")}
    local level=math.min(v.week or 0,100)
    if level~=last_ring then
        ring:set {src=SCRIPT_PATH.."ring"..level..".bin"}
        last_ring=level
    end
    battery:set {text=value("battery").."%"}
    fill(battery_fill,v.battery and v.battery/100)
    temp:set {text=value("temp").."°"}
    fill(step_fill,v.steps and v.target and v.target>0 and v.steps/v.target)
end
local fields={
    {"weatherCurrentTemperature","temp",-90,80},{"healthHeartRate","hr",1,255},
    {"healthPressureIndex","stress",0,100},{"healthStepCount","steps",0,999999},
    {"healthStepTarget","target",1,999999},
    {"healthMiscSevenDaysVitalityValue","week",0,99999},
    {"healthSleepDuration","sleep",0,24},{"weatherCurrentUVIndex","uv",0,30},
    {"systemStatusBattery","battery",0,100},
}
for _,f in ipairs(fields) do
    dataman.subscribe(f[1],root,function(_,raw)
        local n=type(raw)=="number" and raw<2147483647 and raw//256
        v[f[2]]=n and n>=f[3] and n<=f[4] and n or nil
        metrics()
    end)
end
metrics()
local last_day,last_icon
local function calendar(t,band)
    current_hour,current_band=t.hour,band
    hints()
    date:set {text=string.format("%d/%d",t.month,t.day)}
    if last_day~=t.wday then
        weekday:set {src=SCRIPT_PATH.."wd"..t.wday..".bin"}
        last_day=t.wday
    end
    local icon=previous or (weather_raw==0 and (band=="night" and "moon" or "clear"))
    if icon~=last_icon then
        if icon then wx:set {src=SCRIPT_PATH.."wx_"..icon..".bin"}; wx:clear_flag(lvgl.FLAG.HIDDEN)
        else wx:add_flag(lvgl.FLAG.HIDDEN) end
        last_icon=icon
    end
end
