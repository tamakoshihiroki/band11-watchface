local lvgl = require("lvgl")
local dataman = require("dataman")

local function format_steps(raw)
    if type(raw) ~= "number" or not (raw >= 0 and raw < 2147483647) then
        return "STEPS --\nRAW --"
    end
    return string.format("STEPS %d\nRAW %d", raw // 256, raw)
end

local function clock_text()
    local t = os.date("*t", os.time())
    return string.format("%02d:%02d", t.hour, t.min)
end

local root = lvgl.Object(nil, {
    w = 212, h = 520, bg_color = 0x000000, bg_opa = 255,
    border_width = 0, radius = 0, pad_all = 0,
})
root:clear_flag(lvgl.FLAG.CLICKABLE)
local label = root:Label {
    text = format_steps(nil), text_color = "#ffffff", align = lvgl.ALIGN.CENTER,
}
label:clear_flag(lvgl.FLAG.CLICKABLE)
local button = lvgl.Object(root, {
    x = 52, y = 362, w = 108, h = 54, bg_color = 0x303030, bg_opa = 255,
    border_width = 0, radius = 8, pad_all = 0,
})
button:clear_flag(lvgl.FLAG.SCROLLABLE)
button:add_flag(lvgl.FLAG.CLICKABLE)
local caption = button:Label {
    text = "NEXT", text_color = "#ffffff", align = lvgl.ALIGN.CENTER,
}
caption:clear_flag(lvgl.FLAG.CLICKABLE)

local show_time = false
local steps = format_steps(nil)
local last_received = "--:--"

local function redraw()
    local text = steps
    if show_time then
        text = "TIME " .. clock_text() .. "\nLAST " .. last_received
    end
    label:set { text = text }
end

button:onevent(lvgl.EVENT.SHORT_CLICKED, function()
    show_time = not show_time
    redraw()
end)
dataman.subscribe("healthStepCount", root, function(_, raw)
    steps = format_steps(raw)
    last_received = clock_text()
    redraw()
end)
-- 分が変わったときだけ表示時刻を更新する。歩数の受信時刻は保持する。
dataman.subscribe("timeMinute", root, function()
    if show_time then redraw() end
end)
