-- 同日・同じ目標で未達から達成へ変わった時刻だけを記憶する。
-- 初回受信、日付変更、目標の引き下げは新たな達成として扱わない。
local function advance(old, day, minute, value, goal)
    if not value or not goal or goal<=0 then return nil end
    local met=value>=goal
    local start
    if met and old and old.day==day and old.goal==goal and minute>=old.minute then
        if not old.met then start=minute
        elseif old.start and minute-old.start<30 then start=old.start end
    end
    return {day=day,minute=minute,goal=goal,met=met,start=start}
end

local function award(state,t,v,selection)
    local day=t.year*10000+t.month*100+t.day
    local now=t.hour*60+t.min
    state.steps=advance(state.steps,day,now,v.steps,v.target)
    state.stand=advance(state.stand,day,now,v.stand,v.stand_target)
    state.vitality=advance(state.vitality,day,now,v.week,100)
    local a,b,c=state.steps,state.stand,state.vitality
    local steps,stand,vitality=a and a.met,b and b.met,c and c.met
    if selection.steps then return steps and "winsteps" or nil end
    if selection.stand then return stand and "winstand" or nil end
    if selection.vitality then return vitality and "winvitality" or nil end
    local summary=t.hour>=18 and t.hour<22
    local freshSteps=a and a.start
    local freshStand=b and b.start
    local freshVitality=c and c.start
    if steps and stand and vitality and (summary or freshSteps or freshStand or freshVitality) then return "winall" end
    if freshVitality and freshVitality>=math.max(freshSteps or -1,freshStand or -1) then return "winvitality" end
    if steps and stand and (summary or freshSteps or freshStand) then return "winboth" end
    if freshSteps or (summary and steps) then return "winsteps" end
    if freshStand or (summary and stand) then return "winstand" end
    if summary and vitality then return "winvitality" end
end
return award
