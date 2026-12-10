local cloud = lvgl.Image(root, {x = 0, y = 0})
cloud:clear_flag(lvgl.FLAG.CLICKABLE)
cloud:add_flag(lvgl.FLAG.HIDDEN)
cloud:set {src = SCRIPT_PATH .. "cloud.bin"}
dataman.subscribe("weatherCurrentWeather", root, function(_, raw)
    if raw == 256 then
        cloud:clear_flag(lvgl.FLAG.HIDDEN)
    else
        cloud:add_flag(lvgl.FLAG.HIDDEN)
    end
end)
