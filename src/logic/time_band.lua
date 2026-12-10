-- 引数はローカル時刻の午前0時からの経過分。欠損は nil。
local function valid_minute(value)
    return type(value) == "number" and value >= 0 and value < 1440 and value % 1 == 0
end

return function(now, sunrise, sunset)
    if not valid_minute(now) then return nil end
    if valid_minute(sunrise) and valid_minute(sunset) and sunrise < sunset then
        -- 夕方の区間が深夜0時をまたぐ場合も同じ90分として扱う。
        if (now - (sunset - 60)) % 1440 < 90 then return "evening" end
        if now >= sunrise and now < sunset then return "day" end
        return "night"
    end
    if now >= 360 and now < 1020 then return "day" end
    if now >= 1020 and now < 1110 then return "evening" end
    return "night"
end
