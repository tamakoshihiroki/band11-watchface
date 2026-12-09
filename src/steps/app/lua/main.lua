local lvgl = require("lvgl")
local dataman = require("dataman")

local function step_text(raw)
    if type(raw) ~= "number" or not (raw >= 0 and raw < 2147483647) then
        return "STEPS --\nRAW --"
    end
    return string.format("STEPS %d\nRAW %d", raw // 256, raw)
end

local root = lvgl.Object(nil, {
    w = 212, h = 520,
    bg_color = 0x000000, bg_opa = 255,
    border_width = 0, radius = 0, pad_all = 0,
})
local label = root:Label {
    text = step_text(nil),
    text_color = "#ffffff",
    align = lvgl.ALIGN.CENTER,
}

dataman.subscribe("healthStepCount", label, function(obj, raw)
    obj:set { text = step_text(raw) }
end)
