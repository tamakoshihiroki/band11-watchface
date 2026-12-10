local lvgl = require("lvgl")
local dataman = require("dataman")
local root = lvgl.Object(nil, {
    w = 212, h = 520, bg_color = 0, bg_opa = 255, pad_all = 0, border_width = 0, radius = 0,
})
root:clear_flag(lvgl.FLAG.CLICKABLE)
local sky = lvgl.Image(root, {x = 0, y = 0})
sky:clear_flag(lvgl.FLAG.CLICKABLE)
local style = {x = 0, y = 185, w = 212, text = "", text_color = "#ffffff",
    text_align = (lvgl.TEXT_ALIGN and lvgl.TEXT_ALIGN.CENTER) or 2}
local function label(y, size)
    style.y = y
    local ok, font = pcall(lvgl.Font, "MiSans-Demibold", size)
    if ok then style.text_font = font end
    local item = root:Label(style)
    item:clear_flag(lvgl.FLAG.CLICKABLE)
    return item
end
local clock = label(185, 48)
local caption = label(253, 26)
local rise, setting = {}, {}
local last_band
local function minutes(t)
    if t.Hour and t.Minute then return t.Hour * 60 + t.Minute end
end
local function redraw()
    local t = os.date("*t")
    local band = time_band(t.hour * 60 + t.min, minutes(rise), minutes(setting))
    clock:set {text = string.format("%02d:%02d", t.hour, t.min)}
    if band ~= last_band then
        sky:set {src = SCRIPT_PATH .. band .. ".bin"}
        caption:set {text = string.upper(band)}
        last_band = band
    end
end
local function observe(prefix, target, key, limit)
    dataman.subscribe(prefix .. key, root, function(_, raw)
        local valid = type(raw) == "number" and raw >= 0 and raw <= limit * 256 and raw % 256 == 0
        target[key] = valid and raw // 256 or nil
        redraw()
    end)
end
for prefix, target in pairs({weatherCurrentSunRise = rise, weatherCurrentSunSet = setting}) do
    observe(prefix, target, "Hour", 23)
    observe(prefix, target, "Minute", 59)
end
dataman.subscribe("timeMinute", root, redraw)
redraw()
