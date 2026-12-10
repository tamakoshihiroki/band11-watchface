local lvgl = require("lvgl")
local dataman = require("dataman")

local function format_value(name, raw)
    if type(raw) ~= "number" or not (raw >= 0 and raw < 2147483647) then
        return name .. " --\nRAW --"
    end
    return string.format("%s %d\nRAW %d", name, raw // 256, raw)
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
    text = format_value("STEPS", nil), text_color = "#ffffff", align = lvgl.ALIGN.CENTER,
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

local pages = {
    { name = "STEPS", key = "healthStepCount" },
    { name = "TARGET", key = "healthStepTarget" },
    { name = "PROGRESS", key = "healthStepProgress" },
}
local time_page = #pages + 1
local current = 1

local function redraw()
    if current == time_page then
        label:set { text = "TIME " .. clock_text() .. "\nLAST " .. (pages[1].last or "--:--") }
    else
        local page = pages[current]
        label:set { text = format_value(page.name, page.raw) .. "\nLAST " .. (page.last or "--:--") }
    end
end

button:onevent(lvgl.EVENT.SHORT_CLICKED, function()
    current = current % time_page + 1
    redraw()
end)
for index, page in ipairs(pages) do
    dataman.subscribe(page.key, root, function(_, raw)
        page.raw = raw
        page.last = clock_text()
        if index == current or (index == 1 and current == time_page) then redraw() end
    end)
end
dataman.subscribe("timeMinute", root, function()
    if current == time_page then redraw() end
end)
redraw()
