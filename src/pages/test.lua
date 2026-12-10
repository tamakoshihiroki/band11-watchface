local display, button, tap
local callbacks = {}
local labels = {}
local methods = {}
local function object()
    return setmetatable({}, { __index = methods })
end
function methods:add_flag(flag) self[flag] = true end
function methods:clear_flag(flag) self[flag] = false end
function methods:Label(props)
    local child = object()
    child.text = props.text
    labels[#labels + 1] = child
    if not display then display = child end
    return child
end
function methods:set(props) self.text = props.text end
function methods:onevent(event, fn)
    assert(self == button and event == "SHORT_CLICKED")
    tap = fn
end
package.loaded.lvgl = {
    Font = function(_, size) return size end,
    FLAG = { CLICKABLE = "click", SCROLLABLE = "scroll" },
    ALIGN = { CENTER = "center" }, EVENT = { SHORT_CLICKED = "SHORT_CLICKED" },
    Object = function(parent)
        local obj = object()
        if parent then
            assert(parent.click == false)
            button = obj
        end
        return obj
    end,
}
package.loaded.dataman = { subscribe = function(key, _, fn) callbacks[key] = fn end }
local minute = 10
os.date = function() return { hour = 21, min = minute } end
if arg[1] == "solar" then
    os.date = function() return "12:35" end
    dofile("build/steps/solar/main.lua")
    assert(labels[2].text == "--:--" and labels[6].text == "LAST --:--")
    callbacks.weatherCurrentSunRiseMinute(nil, 0)
    assert(labels[2].text == "--:00")
    callbacks.weatherCurrentSunRiseHour(nil, 6 * 256)
    callbacks.weatherCurrentSunSetHour(nil, 16 * 256)
    callbacks.weatherCurrentSunSetMinute(nil, 27 * 256)
    assert(labels[2].text == "06:00" and labels[5].text == "16:27")
    callbacks.weatherCurrentSunRiseHour(nil, 2147483647)
    callbacks.weatherCurrentSunSetMinute(nil, 60 * 256)
    assert(labels[2].text == "--:00" and labels[5].text == "16:--")
    assert(labels[3].text == "LAST 12:35")
    return
end
if arg[1] == "forecast-compare" then
    dofile("build/steps/forecast-compare/main.lua")
    for _, sample in ipairs({
        {"NOW C", "weatherCurrentTemperature", 9},
        {"TODAY LOW C", "weatherTodayTemperatureMin", -2},
        {"TMR LOW C", "weatherTomorrowTemperatureMin", 8},
        {"TMR LOW F", "weatherTomorrowTemperatureMinFahrenheit", 46},
        {"TMR HIGH C", "weatherTomorrowTemperatureMax", 12},
    }) do
        tap()
        assert(labels[1].text == sample[1] and labels[4].text == "LAST --:--")
        callbacks[sample[2]](nil, sample[3] * 256)
        assert(labels[2].text == tostring(sample[3]) and labels[4].text == "LAST 21:10")
    end
    return
end
if arg[1] == "sleep-time" or arg[1] == "forecast" then
    dofile("build/steps/" .. arg[1] .. "/main.lua")
    if arg[1] == "forecast" then
        for _, sample in ipairs({
            {"RAIN %", "weatherCurrentChanceOfRain", 50},
            {"TMR LOW", "weatherTomorrowTemperatureMin", -3},
            {"UV", "weatherCurrentUVIndex", 0},
        }) do
            tap()
            assert(labels[1].text == sample[1] and labels[2].text == "--")
            callbacks[sample[2]](nil, 2147483647)
            assert(labels[2].text == "--" and labels[4].text == "LAST 21:10")
            callbacks[sample[2]](nil, sample[3] * 256)
            assert(labels[2].text == tostring(sample[3]))
            assert(labels[3].text == "RAW " .. (sample[3] * 256))
        end
    end
    tap()
    assert(labels[1].text == "SLEEP" and labels[2].text == "--")
    for _, case in ipairs({{1801, "7h 02m"}, {1873, "7h 19m"}, {2047, "8h 00m"}, {0, "0h 00m"}}) do
        callbacks.healthSleepDuration(nil, case[1])
        assert(labels[2].text == case[2] and labels[3].text == "RAW " .. case[1])
    end
    callbacks.healthSleepDuration(nil, 2147483647)
    assert(labels[2].text == "--")
    tap()
    assert(labels[1].text == "SLEEP B" and labels[4].text == "LAST --:--")
    return
end
if arg[1] == "weather" then
    dofile("build/steps/weather/main.lua")
    tap()
    assert(labels[1].text == "WEATHER" and labels[4].text == "LAST --:--")
    callbacks.weatherCurrentWeather(nil, 3 * 256)
    assert(labels[2].text == "3" and labels[3].text == "RAW 768")
    tap()
    assert(labels[1].text == "TEMP" and labels[2].text == "--")
    for _, degree in ipairs({-5, 0, 12}) do
        callbacks.weatherCurrentTemperature(nil, degree * 256)
        assert(labels[2].text == tostring(degree))
        assert(labels[3].text == "RAW " .. tostring(degree * 256))
    end
    callbacks.weatherCurrentTemperature(nil, 2147483647)
    assert(labels[2].text == "--" and labels[4].text == "LAST 21:10")
    return
end
local has_exercise = arg[1] == "exercise" or arg[1] == "sleep"
if arg[1] == "vitality" or has_exercise then
    dofile("build/steps/" .. arg[1] .. "/main.lua")
    if arg[1] == "sleep" then
        tap()
        assert(labels[1].text == "SLEEP A" and labels[4].text == "LAST --:--")
        callbacks.healthSleepDuration(nil, 0)
        assert(labels[2].text == "0" and labels[4].text == "LAST 21:10")
        callbacks.healthSleepDurationMinute(nil, 37 * 256)
        assert(labels[2].text == "0")
        tap()
        assert(labels[1].text == "SLEEP B" and labels[3].text == "RAW 9472")
        callbacks.healthSleepDurationMinute(nil, 2147483647)
        assert(labels[2].text == "--" and labels[4].text == "LAST 21:10")
        callbacks.healthSleepDurationMinute(nil, 38 * 256)
        assert(labels[2].text == "38")
    end
    if has_exercise then
        tap()
        assert(labels[1].text == "EXERCISE" and labels[4].text == "LAST --:--")
        callbacks.healthExerciseDuration(nil, 0)
        assert(labels[2].text == "0")
        callbacks.healthExerciseDuration(nil, 12 * 256)
        callbacks.healthExerciseTarget(nil, 30 * 256)
        assert(labels[2].text == "12" and labels[3].text == "RAW 3072")
        tap()
        assert(labels[1].text == "EX GOAL" and labels[2].text == "30")
        tap()
        callbacks.healthExerciseProgress(nil, 2147483647)
        assert(labels[1].text == "EX RATE" and labels[2].text == "--" and labels[4].text == "LAST 21:10")
        callbacks.healthExerciseProgress(nil, 40 * 256)
        assert(labels[2].text == "40" and labels[3].text == "RAW 10240")
    end
    tap()
    assert(labels[1].text == "VITAL TODAY" and labels[4].text == "LAST --:--")
    callbacks.healthMiscTodayVitalityValue(nil, 0)
    assert(labels[2].text == "0" and labels[3].text == "RAW 0")
    tap()
    assert(labels[1].text == "VITAL 7D" and labels[2].text == "--")
    minute = 11
    callbacks.healthMiscSevenDaysVitalityValue(nil, 2147483647)
    assert(labels[2].text == "--" and labels[4].text == "LAST 21:11")
    callbacks.healthMiscSevenDaysVitalityValue(nil, 103 * 256)
    assert(labels[2].text == "103" and labels[3].text == "RAW 26368")
    callbacks.healthMiscTodayVitalityValue(nil, 4 * 256)
    assert(labels[2].text == "103")
    local remaining = {"HEART", "STRESS", "TARGET", "PROGRESS", "TIME", "STEPS"}
    if arg[1] == "sleep" then
        table.insert(remaining, "SLEEP A")
        table.insert(remaining, "SLEEP B")
    end
    if has_exercise then
        for _, name in ipairs({"EXERCISE", "EX GOAL", "EX RATE"}) do table.insert(remaining, name) end
    end
    table.insert(remaining, "VITAL TODAY")
    for _, name in ipairs(remaining) do
        tap()
        assert(labels[1].text == name)
    end
    assert(labels[2].text == "4" and labels[3].text == "RAW 1024")
    return
end
if arg[1] == "health" then
    dofile("src/health/app/lua/main.lua")
    assert(labels[1].text == "STEPS" and button.click and not display.click)
    tap()
    assert(labels[1].text == "HEART" and labels[2].text == "--")
    callbacks.healthHeartRate(nil, 73 * 256)
    assert(labels[2].text == "73" and labels[3].text == "RAW 18688")
    tap()
    assert(labels[1].text == "STRESS" and labels[4].text == "LAST --:--")
    callbacks.healthPressureIndex(nil, 0)
    assert(labels[2].text == "0" and labels[4].text == "LAST 21:10")
    callbacks.healthPressureIndex(nil, 2147483647)
    assert(labels[2].text == "--" and labels[3].text == "RAW --")
    callbacks.healthPressureIndex(nil, 38 * 256)
    assert(labels[2].text == "38")
    for _, name in ipairs({"TARGET", "PROGRESS", "TIME", "STEPS"}) do
        tap()
        assert(labels[1].text == name)
    end
    return
end
if arg[1] == "goals" then
    dofile("src/goals/app/lua/main.lua")
    assert(display.text == "STEPS --\nRAW --\nLAST --:--")
    callbacks.healthStepCount(nil, 919296)
    callbacks.healthStepTarget(nil, 8000 * 256)
    tap()
    assert(display.text == "TARGET 8000\nRAW 2048000\nLAST 21:10")
    tap()
    assert(display.text == "PROGRESS --\nRAW --\nLAST --:--")
    minute = 11
    callbacks.healthStepProgress(nil, 0)
    assert(display.text == "PROGRESS 0\nRAW 0\nLAST 21:11")
    for _, invalid in ipairs({2147483647, 0/0}) do
        callbacks.healthStepProgress(nil, invalid)
        assert(display.text == "PROGRESS --\nRAW --\nLAST 21:11")
    end
    callbacks.healthStepProgress(nil, 11520)
    assert(display.text == "PROGRESS 45\nRAW 11520\nLAST 21:11")
    tap()
    assert(display.text == "TIME 21:11\nLAST 21:10")
    tap()
    assert(display.text == "STEPS 3591\nRAW 919296\nLAST 21:10")
    return
end
dofile("src/pages/app/lua/main.lua")
assert(display.text == "STEPS --\nRAW --" and button.click and display.click == false)
tap()
assert(display.text == "TIME 21:10\nLAST --:--")
callbacks.healthStepCount(nil, 0)
assert(display.text == "TIME 21:10\nLAST 21:10")
minute = 11
callbacks.timeMinute()
assert(display.text == "TIME 21:11\nLAST 21:10")
tap()
assert(display.text == "STEPS 0\nRAW 0")
callbacks.healthStepCount(nil, 2147483647)
assert(display.text == "STEPS --\nRAW --")
callbacks.healthStepCount(nil, 919296)
assert(display.text == "STEPS 3591\nRAW 919296")
tap()
assert(display.text == "TIME 21:11\nLAST 21:11")
