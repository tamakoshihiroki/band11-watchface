local overlay = lvgl.Image(root, {x = 0, y = 0})
overlay:clear_flag(lvgl.FLAG.CLICKABLE)
overlay:add_flag(lvgl.FLAG.HIDDEN)
local previous
dataman.subscribe("weatherCurrentWeather", root, function(_, raw)
    local layer = weather_layer(raw)
    if previous == layer then return end
    if layer then
        overlay:set {src = SCRIPT_PATH .. layer .. ".bin"}
        overlay:clear_flag(lvgl.FLAG.HIDDEN)
    else
        overlay:add_flag(lvgl.FLAG.HIDDEN)
    end
    previous = layer
end)
local tint = lvgl.Object(root, {x = 0, y = 0, w = 212, h = 520,
    border_width = 0, radius = 0, pad_all = 0, bg_opa = 0})
tint:clear_flag(lvgl.FLAG.CLICKABLE)
local function update_tint(band)
    if band == "evening" then tint:set {bg_color = "#73372d", bg_opa = 51}
    elseif band == "night" then tint:set {bg_color = "#050d23", bg_opa = 128}
    else tint:set {bg_opa = 0} end
end
