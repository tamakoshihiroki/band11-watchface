-- 212px幅。月日と曜日をまとめて中央に置く。日本語は411版の位置を保つ。
local function positions(lang,month,slash,day,weekday)
    local width=month+slash+2+day+4+weekday
    local x=lang=="ja" and 30 or (212-width+1)//2
    local divider=x+month
    local date=divider+slash+2
    return x+month/2,divider,date+day/2,date+day+4
end
return positions
