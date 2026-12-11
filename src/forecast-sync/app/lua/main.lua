local lvgl = require("lvgl")
local dataman = require("dataman")
local root = lvgl.Object(nil, {w=212, h=520, bg_color=0, bg_opa=255, border_width=0, pad_all=0})
root:clear_flag(lvgl.FLAG.CLICKABLE)
local function label(y, size, text)
    local props = {x=0, y=y, w=212, text=text, text_color=0xffffff, text_align=(lvgl.TEXT_ALIGN and lvgl.TEXT_ALIGN.CENTER) or 2}
    local ok, font = pcall(lvgl.Font, "MiSans-Demibold", size)
    if ok and font then props.text_font=font end
    local item=root:Label(props)
    item:clear_flag(lvgl.FLAG.CLICKABLE)
    return item
end
label(45,22,"FORECAST SYNC")
local function observe(y, name, key)
    label(y,20,name)
    local output=label(y+25,24,"--   #0")
    local count=0
    dataman.subscribe(key,root,function(_,raw)
        count=count+1
        local value="INVALID"
        if type(raw)=="number" and raw>=-90*256 and raw<=90*256 and raw%256==0 then
            value=tostring(raw//256).." C"
        end
        output:set {text=value.."   #"..count}
    end)
end
observe(83,"NOW","weatherCurrentTemperature")
observe(159,"TODAY LOW","weatherTodayTemperatureMin")
observe(235,"TODAY HIGH","weatherTodayTemperatureMax")
observe(311,"TMR LOW","weatherTomorrowTemperatureMin")
observe(387,"TMR HIGH","weatherTomorrowTemperatureMax")
