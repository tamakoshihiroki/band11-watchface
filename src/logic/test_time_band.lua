local time_band = dofile("src/logic/time_band.lua")
local function check_boundaries(sunrise, sunset, samples)
    for _, sample in ipairs(samples) do
        assert(time_band(sample[1], sunrise, sunset) == sample[2], tostring(sample[1]))
    end
end
check_boundaries(399, 988, {
    {398, "night"}, {399, "day"}, {927, "day"}, {928, "evening"},
    {988, "evening"}, {1017, "evening"}, {1018, "night"},
})
check_boundaries(nil, 988, {
    {359, "night"}, {360, "day"}, {1019, "day"}, {1020, "evening"},
    {1109, "evening"}, {1110, "night"},
})
assert(time_band(360, 399, nil) == "day")
assert(time_band(360, 988, 399) == "day")
assert(time_band(0, 360, 1430) == "evening")
assert(time_band(20, 360, 1430) == "night")
assert(time_band(nil, 399, 988) == nil)
