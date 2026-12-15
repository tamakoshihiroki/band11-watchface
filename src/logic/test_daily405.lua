local duration,detail,morning,evening=dofile("src/logic/daily405.lua")
assert(duration(1801)==422 and duration(1873)==439)
for _,n in ipairs({0,-1,6145,2147483647}) do assert(not duration(n)) end
assert(not duration(nil))
local v={slept=422,steps=3499,target=7000}
assert(not morning(v,5) and morning(v,6)[4]=="02" and morning(v,9)[2]==7 and not morning(v,10))
assert(evening(v,15,"walk")=="stroll" and evening(v,18,"walk")=="stroll")
assert(not evening(v,16,nil) and evening(v,14,"walk")=="walk" and evening(v,19,"walk")=="walk")
v.steps=3500
assert(evening(v,16,"walk")=="walk" and detail("steps",v)[2]=="3,500")
v.steps=7000
assert(detail("steps",v)[1]=="achieved")
assert(detail("weather",{uv=0})[2]==0)
assert(detail("weather",{low=-3,high=12})[2]==-3)
assert(detail("weather",{low=19,high=8})[1]=="nodata")
for _,k in ipairs({"weather","steps"}) do assert(detail(k,{})[1]=="nodata") end
for n,label in pairs({[1]="1",[999]="999",[1000]="1,000",[1005]="1,005",[4550]="4,550",[10000]="10,000",[999999]="999,999"}) do
    assert(detail("steps",{steps=0,target=n})[2]==label)
end
