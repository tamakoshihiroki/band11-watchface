-- docs/03 §2.2。未受信・未定義・晴れは追加の画像を表示しない。
return function(raw)
    if type(raw) ~= "number" or raw % 256 ~= 0 then return nil end
    local code = raw // 256
    if code == 1 then return "partly" end
    if code == 2 then return "overcast" end
    if code == 3 or (code >= 7 and code <= 12) or code == 19 or (code >= 21 and code <= 25) then return "rain" end
    if code == 4 or code == 5 then return "thunder" end
    if code == 6 or (code >= 13 and code <= 17) or (code >= 26 and code <= 28) then return "snow" end
    if code == 18 or code == 20 or (code >= 29 and code <= 58) then return "fog" end
end
