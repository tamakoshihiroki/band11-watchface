local lvgl = require("lvgl")
local dataman = require("dataman")

local function format_value(raw, page)
    if type(raw) ~= "number" or not (raw >= (page.signed and -2147483648 or 0) and raw < 2147483647) then
        return "--", "--"
    end
    local value = page.format and page.format(raw) or tostring(raw // 256)
    return value, string.format("%d", raw)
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
local function font(size)
    for _, name in ipairs({ "MiSans-Demibold", "misansw_demibold", "MiSans-Regular" }) do
        local ok, result = pcall(lvgl.Font, name, size)
        if ok and result then return result end
    end
end

local large = font(48)
local medium = font(28)
local small = font(20)
local function line(y, face)
    local item = root:Label {
        text = "", x = 4, y = y, w = 204,
        text_align = (lvgl.TEXT_ALIGN and lvgl.TEXT_ALIGN.CENTER) or 2,
        text_color = "#ffffff", text_font = face,
    }
    item:clear_flag(lvgl.FLAG.CLICKABLE)
    return item
end
local heading = line(107, medium)
local value = line(152, large)
local raw_line = line(235, small)
local last_line = line(284, small)
local button = lvgl.Object(root, {
    x = 52, y = 362, w = 108, h = 54, bg_color = 0x303030, bg_opa = 255,
    border_width = 0, radius = 8, pad_all = 0,
})
button:clear_flag(lvgl.FLAG.SCROLLABLE)
button:add_flag(lvgl.FLAG.CLICKABLE)
local caption = button:Label {
    text = "NEXT", text_font = medium, text_color = "#ffffff", align = lvgl.ALIGN.CENTER,
}
caption:clear_flag(lvgl.FLAG.CLICKABLE)

local pages = {
    { name = "STEPS", key = "healthStepCount" },
    { name = "HEART", key = "healthHeartRate" },
    { name = "STRESS", key = "healthPressureIndex" },
    { name = "TARGET", key = "healthStepTarget" },
    { name = "PROGRESS", key = "healthStepProgress" },
}
local time_page = #pages + 1
local current = 1

local function redraw()
    local page = pages[current]
    local number, raw
    if page then
        number, raw = format_value(page.raw, page)
    else
        number = clock_text()
    end
    heading:set { text = page and page.name or "TIME" }
    value:set { text = number, text_font = #number > 6 and medium or large }
    raw_line:set { text = raw and ("RAW " .. raw) or "" }
    last_line:set { text = "LAST " .. ((page or pages[1]).last or "--:--") }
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
