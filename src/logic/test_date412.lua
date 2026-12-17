local positions=dofile("src/logic/date412.lua")
local m,s,d,w=positions("ja",30,10,30,78)
assert(m==45 and s==60 and d==87 and w==106)
for lang,widths in pairs({en={44,52,44,56,45,33,41},["zh-Hans"]={52},["zh-Hant"]={52}}) do
    for _,width in ipairs(widths) do
        local month,slash,day,weekday=positions(lang,30,10,30,width)
        assert(math.abs((month-15)-(212-weekday-width))<=1)
        assert(month+15==slash and slash+12==day-15 and day+19==weekday)
    end
end
