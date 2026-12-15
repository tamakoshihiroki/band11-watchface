"""通常面に朝の睡眠、タップ表示、スタンドのアイコンと目標バーを追加する。"""
from PIL import Image, ImageDraw, ImageFont
from build_faceb_aod import ROOT
from season_assets import save


def add_daily_stand(files, out, font_path=None):
    atlas=ROOT/'assets/faceb/daily'
    def glyph(name,txt,size,color):
        if font_path is None:
            return Image.open(atlas/(name+'.png')).convert('RGBA')
        font=ImageFont.truetype(str(font_path),size*4)
        font.set_variation_by_axes([600])
        assert all(bytes(font.getmask(c))!=bytes(font.getmask(chr(65535))) for c in txt),txt
        w=round(font.getlength(txt)/4)+1
        im=Image.new('RGBA',(4*w,116))
        ImageDraw.Draw(im).text((2*w,54),txt,font=font,anchor='mm',fill=color)
        img=im.resize((w,29),Image.Resampling.LANCZOS)
        img.save(atlas/(name+'.png'))
        return img
    prefix='_lua/band11steps/'
    main=prefix+'band11steps.lua'
    s=files[main].decode()
    labels={
     'slept':['睡眠 ','Sleep ','睡眠 ','睡眠 '],
     'unithour':['時間','h ','h ','小時'],
     'unitmin':['分','m','分','分'],
     'stroll':['散歩しませんか','Take a walk?','去散步吧','去散步吧'],
     'wxday':['今日 ','Today ','今天 ','今天 '],
     'remain':['あと','Left ','差','還差'],
     'unitsteps':['歩',' steps','步','步'],
     'achieved':['歩数目標達成','Goal met','已达成','已達成'],
     'nodata':['未取得','No data','无数据','無資料']}
    code=[]
    def tile(name,txt,size,color):
        img=glyph(name,txt,size,color)
        w=img.width
        path=out/(name+'.bin')
        save(path,img)
        assert prefix+path.name not in files
        files[prefix+path.name]=path.read_bytes()
        return w
    common={'span':'–','deg':'℃','uvindex':'UV ','x44':',','x45':'-'}
    common.update({'x'+str(ord(str(i))):str(i) for i in range(10)})
    for name,txt in common.items():
        code.append(f'widths.{name}={tile(name,txt,18,"#cfeaff")}')
    translated={}
    for i,lang in enumerate(['ja','en','zh-Hans','zh-Hant']):
        for j,(key,values) in enumerate(labels.items()):
            text=values[i]
            if text not in translated:
                name=f'qh{i}{j}'
                w=tile(name,text,20 if key=='stroll' else 17,'#a2ffda' if key=='stroll' else '#cfeaff')
                translated[text]=name,w
            name,w=translated[text]
            code.append(f'language_widths["{lang}"].{key}={w}; language_assets["{lang}"].{key}="{name}"')
    def change(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    change('local active_language','\n'.join(code)+'\nlocal active_language')
    change('capsule(105,135,1)','capsule(105,135,9)')
    change('    weather_hint(select_weather_hint(current_hour,current_band,v))','''    if selected.weather then
        show_parts(detail("weather",v),weather_hint)
    else
        weather_hint(select_weather_hint(current_hour,current_band,v))
    end''')
    change('capsule(439,150,5)','capsule(431,150,12)')
    change('local function metrics()',"""local minutes_asleep,detail,morning,evening=(function()
"""+(ROOT/'src/logic/daily405.lua').read_text()+"""
end)()
local selected={}
local function show_parts(items,draw)
    local parts={}
    for _,item in ipairs(items) do
        if type(item)=="number" or item:match("^[%d,]+$") then
            for _,digit in ipairs(chars("x",tostring(item))) do parts[#parts+1]=digit end
        else parts[#parts+1]=item end
    end
    if #parts>12 or parts_width(parts)>169 then parts={"nodata"} end
    draw(parts,"#8fd3ff")
end
local function metrics()""")
    change('    if current_hour and current_hour>=18','''    if selected.steps then show_parts(detail("steps",v),health_hint)
    elseif current_hour and current_hour>=18''')
    change('    elseif v.steps and v.target and v.target>v.steps','''    elseif current_hour and current_hour>=6 and current_hour<10 and v.slept then
        show_parts(morning(v,current_hour),health_hint)
    elseif v.steps and v.target and v.target>v.steps''')
    change('health_hint(suggestion,','health_hint(evening(v,current_hour,suggestion),')
    change('local fields={','''local function tap_area(kind,x,y,w,h)
    local obj=rect(x,y,w,h,0,"#000000",0)
    obj:clear_flag(lvgl.FLAG.SCROLLABLE)
    obj:add_flag(lvgl.FLAG.CLICKABLE)
    obj:onevent(lvgl.EVENT.SHORT_CLICKED,function()
        selected[kind]=not selected[kind]
        metrics()
    end)
end
tap_area("weather",12,43,188,58)
tap_area("steps",102,322,106,55)
local fields={
    {"weatherTodayTemperatureMin","low",-90,80},
''')
    change('        v[f[2]]=','        if f[2]=="sleep" then v.slept=minutes_asleep(raw) end\n        v[f[2]]=')
    change('dataman.subscribe("timeMinute", root, redraw)','dataman.subscribe("timeMinute", root, function() selected={} redraw() end)')
    S=5
    def icon():
        im=Image.new('RGBA',(40*S,34*S))
        d=ImageDraw.Draw(im)
        yellow='#ffca66'
        def stroke(points,w):
            d.line([(x*S,y*S) for x,y in points],fill=yellow,width=int(w*S),joint='curve')
            for x,y in [points[0],points[-1]]:
                r=w/2
                d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=yellow)
        def head(x,y,r=3.3):
            d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=yellow)
        def arrow(x,y,h):
            stroke([(x,y),(x,y+h)],2.6)
            stroke([(x-4,y+4),(x,y),(x+4,y+4)],2.5)
        stroke([(3,11),(3,24),(15,24)],2.6)
        stroke([(4,24),(4,30)],2.6)
        head(12.5,7.7,3.3)
        stroke([(11,14),(10,19)],5)
        stroke([(10,19),(20,19),(20,30),(23,30)],3.3)
        stroke([(11,13),(16,15),(21,15)],2.5)
        arrow(31,6,21)
        return im.resize((40,34),Image.Resampling.LANCZOS)

    def unit(label):
        path=atlas/('stja.png' if label=='回' else 'stzh.png')
        if font_path is None:
            return Image.open(path).convert('RGBA')
        im=Image.new('RGBA',(24*S,34*S))
        font=ImageFont.truetype(str(font_path),18*S)
        font.set_variation_by_axes([600])
        b=font.getbbox(label)
        ImageDraw.Draw(im).text((2*S,18*S-(b[1]+b[3])/2),label,font=font,anchor='la',fill='white')
        result=im.resize((24,34),Image.Resampling.LANCZOS)
        result.save(path)
        return result

    for key,tile in [('standup',icon()),('stja',unit('回')),('stzh',unit('次'))]:
        path=out/(key+'.bin')
        save(path,tile)
        files[prefix+path.name]=path.read_bytes()

    def replace_block(start,end,new):
        nonlocal s
        assert s.count(start)==s.count(end)==1
        a=s.index(start)
        s=s[:a]+new+s[s.index(end,a):]

    replace_block('picture()("iheart"', 'picture()("ibat"', '''local decode_stand,stand_state=(function()
'''+(ROOT/'src/logic/stand406.lua').read_text()+'''
end)()
picture()("standup",103,376)
local stand_text,stand_unit=row(2),picture()
local bars={}
local prior_total,prior_lit
local function draw_stand(count,target)
    local label,total,lit=stand_state(count,target)
    local digits=chars("b",label)
    local english=active_language=="en"
    stand_text(digits,english and 166 or 169-parts_width(digits)/2,381,0)
    if english then stand_unit()
    else stand_unit(active_language=="ja" and "stja" or "stzh",171,376) end
    if prior_total==total and prior_lit==lit then return end
    for i=1,math.max(total,#bars) do
        if i<=total then
            local gap=total>15 and 1 or 2
            local x=((i-1)*(89+gap)+total//2)//total
            local right=(i*(89+gap)+total//2)//total-gap
            if not bars[i] then bars[i]=rect(105+x,412,right-x,6,1,"#ffca66",75) end
            bars[i]:set{x=105+x,w=right-x,bg_opa=i<=lit and 255 or 75}
            bars[i]:clear_flag(lvgl.FLAG.HIDDEN)
        else bars[i]:add_flag(lvgl.FLAG.HIDDEN) end
    end
    prior_total,prior_lit=total,lit
end
''')
    replace_block('    local heart=chars','    local stepw=', '    draw_stand(v.stand,v.stand_target)\n')
    s=s.replace('{"healthHeartRate","hr",1,255},','')
    s=s.replace('local function calendar(t,band)', '''local function observe_stand(key,field,minimum)
    dataman.subscribe(key,root,function(_,raw)
        v[field]=decode_stand(raw,minimum)
        draw_stand(v.stand,v.stand_target)
    end)
end
observe_stand("healthStandCount","stand",0)
observe_stand("healthStandTarget","stand_target",1)
local function calendar(t,band)''')
    assert 'healthHeartRate' not in s and 'healthStandCount' in s
    files[main]=s.encode()
