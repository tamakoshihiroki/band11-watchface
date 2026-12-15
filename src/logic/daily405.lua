-- 睡眠時間は時間単位の8.8固定小数。欠測と未集計のゼロは表示しない。
local function minutes_asleep(raw)
    if type(raw)=="number" and raw>0 and raw<=6144 then
        local m=(raw*60+128)//256
        if m>0 then return m end
    end
end

local function detail(kind,v)
    if kind=="weather" then
        if v.low and v.high and v.low<=v.high then
            return {"wxday",v.low,"span",v.high,"deg"}
        elseif v.uv then return {"uvindex",v.uv} end
    elseif kind=="steps" and v.target and v.steps then
        local left=v.target-v.steps
        if left<=0 then return {"achieved"} end
        -- 歩数目標の上限は999,999歩。
        local count=left<1000 and tostring(left) or string.format("%d,%03d",left//1000,left%1000)
        return {"remain",count,"unitsteps"}
    end
    return {"nodata"}
end

local function morning(v,h)
    if h and h>=6 and h<10 and v.slept then
        return {"slept",v.slept//60,"unithour",string.format("%02d",v.slept%60),"unitmin"}
    end
end

local function evening(v,h,proposal)
    if proposal=="walk" and h>=15 and h<19 and v.steps*2<v.target then
        return "stroll"
    end
    return proposal
end
return minutes_asleep,detail,morning,evening
