local lvgl = require("lvgl")
local dataman = require("dataman")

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
local function part(raw, maximum)
    if type(raw) == "number" and raw >= 0 and raw <= maximum * 256 and raw % 256 == 0 then
        return string.format("%02d", raw // 256)
    end
    return "--"
end

local function observe(title, prefix, y)
    line(y, medium):set { text = title }
    local value = line(y + 37, large)
    local status = line(y + 100, small)
    local hour, minute = "--", "--"
    value:set { text = "--:--" }
    status:set { text = "LAST --:--" }
    local function redraw()
        value:set { text = hour .. ":" .. minute }
        status:set { text = "LAST " .. os.date("%H:%M") }
    end
    dataman.subscribe(prefix .. "Hour", root, function(_, raw)
        hour = part(raw, 23)
        redraw()
    end)
    dataman.subscribe(prefix .. "Minute", root, function(_, raw)
        minute = part(raw, 59)
        redraw()
    end)
end

observe("SUNRISE", "weatherCurrentSunRise", 90)
observe("SUNSET", "weatherCurrentSunSet", 276)
