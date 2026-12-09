local lvgl = require("lvgl")

local root = lvgl.Object(nil, {
    w = 212,
    h = 520,
    bg_color = 0x000000,
    bg_opa = 255,
    border_width = 0,
    radius = 0,
    pad_all = 0,
})

root:Label {
    text = "OK",
    text_color = "#ffffff",
    align = lvgl.ALIGN.CENTER,
}
