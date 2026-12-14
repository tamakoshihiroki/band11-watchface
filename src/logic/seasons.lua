-- 北半球。月は現地日付の正午を基準とした平均朔望月による概算。
local function scene(t, rise, setting, band, raw)
    local y,m,d = t.year,t.month,t.day
    local season = m
    local now = t.hour*60+t.min
    local light = rise and setting and rise < setting and now>=rise and now<setting
    local remaining = light and setting-now or nil
    if raw~=0 then return season,nil,nil,nil,remaining end
    if band=="night" then
        if m<=2 then y,m=y-1,m+12 end
        local jd = (1461*(y+4716))//4 + (306001*(m+1))//10000 + d + 2-y//100+y//400-1524
        -- 2000-01-06 18:14 UTC の新月からの経過
        local phase = math.floor(((jd-2451550.26)%29.53059)*30/29.53059+0.5)%30
        return season,"luna"..phase,78,1,nil
    end
    if light then
        local p=(now-rise)/(setting-rise)
        return season,"sol",math.floor(13+90*p),math.floor(-20+15*(2*p-1)^2),remaining
    end
    return season
end

-- 表示のための目安。値が欠けたときや、日没が近いときは提案しない。
local function walk(v, raw, remaining, hour)
    if not hour or hour<8 or not remaining or remaining<30 or (raw~=0 and raw~=256)
        or not v.temp or v.temp<12 or v.temp>25 or not v.uv or v.uv>=6
        or (v.rain and v.rain>=50) or (v.sleep and v.sleep<6)
        or not v.steps or not v.target then return end
    if v.target-v.steps>500 then return "walk" end
    if v.steps>=v.target and v.active and v.goal and v.active*2<v.goal
        and v.week and v.week<100 then return "brisk" end
end
return scene,walk
