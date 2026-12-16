local award=dofile("src/logic/awards410.lua")
local state={}
local v={steps=6999,target=7000,stand=9,stand_target=10,week=99}
local function check(h,m,result,selection,d)
    local actual=award(state,{year=2026,month=12,day=d or 16,hour=h,min=m},v,selection or {})
    assert(actual==result,tostring(actual).." / "..tostring(result))
end
check(12,0,nil)
v.steps=7000
check(12,1,"winsteps")
check(12,30,"winsteps")
check(12,31,nil)
check(12,32,"winsteps",{steps=true})
v.stand=10
check(13,0,"winboth")
v.week=100
check(13,1,"winall")
check(13,2,"winstand",{stand=true})
check(13,3,"winvitality",{vitality=true})
check(13,31,nil)
check(18,0,"winall")
check(22,0,nil)
check(0,1,nil,nil,17)
state={}
check(10,0,nil)
v.steps=0
v.stand=0
v.week=99
check(10,1,nil)
v.stand=10
check(10,2,"winstand")
v.week=100
check(10,3,"winvitality")
v.week=nil
v.stand_target=nil
check(10,4,nil)
v.steps=5000
check(10,5,nil)
v.target=4000
check(10,6,nil)
check(18,0,"winsteps")
