-- Luaプロセスが公開しているロケールを読み取る。設定への書き込みは行わない。
local function language_tag(value)
    if type(value) ~= "string" then return nil end
    local tag=value:lower():match("^[^%.@]+")
    if not tag then return nil end
    tag=tag:gsub("_","-")
    local language=tag:match("^([a-z]+)")
    if language=="ja" or language=="en" then return language end
    if language=="zh" then
        if tag:find("-hant") then return "zh-Hant" end
        if tag:find("-hans") then return "zh-Hans" end
        if tag:find("-tw") or tag:find("-hk") or tag:find("-mo") then return "zh-Hant" end
        return "zh-Hans"
    end
end

local active_language
local function refresh_language()
    local lang
    if type(os.setlocale)=="function" then
        local ok, value=pcall(os.setlocale,nil,"time")
        if ok then lang=language_tag(value) end
    end
    if not lang and type(os.getenv)=="function" then
        for _,key in ipairs({"LC_ALL","LC_TIME","LANG"}) do
            local ok,value=pcall(os.getenv,key)
            lang=ok and language_tag(value)
            if lang then break end
        end
    end
    lang=lang or active_language or "ja"
    if lang~=active_language then
        active_language=lang
        for name,width in pairs(language_widths[lang]) do widths[name]=width end
    end
end
local function translated_asset(name)
    return language_assets[active_language][name] or name
end
refresh_language()
