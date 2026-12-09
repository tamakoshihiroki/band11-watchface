-- リポジトリのルートから lua5.4 src/steps/test.lua で実行する。
local label = {}
function label:set(properties)
    self.text = properties.text
end
local root = {}
function root:Label(properties)
    label:set(properties)
    return label
end

local receive
package.loaded.lvgl = { Object = function() return root end, ALIGN = { CENTER = 0 } }
package.loaded.dataman = { subscribe = function(key, obj, callback)
    assert(key == "healthStepCount" and obj == label and receive == nil)
    receive = callback
end }

dofile("src/steps/app/lua/main.lua")
assert(label.text == "STEPS --\nRAW --")
local function check(raw, expected)
    receive(label, raw)
    assert(label.text == expected, label.text)
end
check(0, "STEPS 0\nRAW 0")
check(316032, "STEPS 1234\nRAW 316032")
check(2147483647, "STEPS --\nRAW --")
check(0/0, "STEPS --\nRAW --")
check(316288, "STEPS 1235\nRAW 316288")
