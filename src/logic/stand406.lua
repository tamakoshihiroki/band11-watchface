-- 1時間単位の達成回数を想定。未受信時に仮の目標や回数を表示しない。
local function decode(raw,minimum)
    if type(raw)=="number" and raw>=minimum*256 and raw<=24*256 and raw%256==0 then
        return raw//256
    end
end
local function state(count,target)
    if not count then return "--",0,0 end
    if not target then return tostring(count),0,0 end
    return tostring(count),target,math.min(count,target)
end
return decode,state
