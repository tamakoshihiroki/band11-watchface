    {
        name = "SLEEP", key = "healthSleepDuration",
        format = function(raw)
            -- 実機2例に基づく暫定換算。総分を丸めてから時・分に分ける。
            local minutes = (raw * 60.0 + 128) // 256
            return string.format("%dh %02dm", minutes // 60, minutes % 60)
        end,
    },
    { name = "SLEEP B", key = "healthSleepDurationMinute" },
