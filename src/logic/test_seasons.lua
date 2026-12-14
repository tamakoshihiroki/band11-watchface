local scene,walk=dofile("src/logic/seasons.lua")
local t={year=2000,month=1,day=6,hour=22,min=0}
local s,m=scene(t,360,1080,"night",0)
assert(s==1 and m=="luna0")
t.day=21
assert(select(2,scene(t,360,1080,"night",0))=="luna15")
for month=1,12 do
    t.month=month
    local x0=0
    for h=6,17 do
        t.hour=h
        local q,sun,x,y,left=scene(t,360,1080,"day",0)
        assert(q==month and sun=="sol" and x>x0 and y>=-20 and y<=-5 and left==1080-h*60)
        x0=x
    end
end
assert(not select(2,scene(t,nil,nil,"day",0)))
assert(not select(2,scene(t,360,1080,"day",256)))
local v={temp=18,uv=2,target=7000,steps=6499,active=5,goal=30,week=45}
assert(walk(v,0,30,12)=="walk")
v.steps=6500
assert(not walk(v,0,30,12))
v.steps=8500
assert(walk(v,256,30,12)=="brisk")
for _,k in ipairs({"active","goal","week","uv","temp","target","steps"}) do
    local x=v[k]; v[k]=nil; assert(not walk(v,0,30,12)); v[k]=x
end
for _,w in ipairs({2,3,4,5,6,18,99}) do assert(not walk(v,w*256,60,12)) end
assert(not walk(v,0,29,12) and not walk(v,0,nil,12))
for k,x in pairs({uv=6,temp=26,rain=50,sleep=5,active=15,week=100}) do
    local old=v[k]; v[k]=x; assert(not walk(v,0,60,12)); v[k]=old
end
