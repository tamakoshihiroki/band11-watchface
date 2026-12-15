local decode,state=dofile("src/logic/stand406.lua")
assert(decode(0,0)==0 and not decode(0,1))
assert(not decode(nil,0) and not decode(2147483647,0))
for _,n in ipairs({-256,1,257,25*256}) do assert(not decode(n,0)) end
for goal=1,24 do
    for count=0,24 do
        local label,total,lit=state(decode(count*256,0),decode(goal*256,1))
        assert(label==tostring(count) and total==goal and lit==math.min(count,goal))
    end
end
local label,n=state(nil,12)
assert(label=="--" and n==0)
label,n=state(6,nil)
assert(label=="6" and n==0)
