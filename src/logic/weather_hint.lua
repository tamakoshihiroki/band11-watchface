return function(hour, band, values)
    if values.rain and values.rain >= 50 then return "rainhint", "#8fd3ff" end
    if hour and hour >= 6 and hour < 10 then
        if values.high and values.high >= 30 then return "hot", "#ffb46e" end
        if values.temp and values.temp <= 5 then return "cold", "#b9d4ff" end
    end
    if band == "day" and values.uv and values.uv >= 6 then return "uv", "#ffc46e" end
end
